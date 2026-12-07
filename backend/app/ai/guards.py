"""Deterministic guards around the model (M5). Cheap, explainable, no extra model calls.

- `scan_input`: flags likely prompt-injection attempts in customer text. Flag only: the request
  still goes to the model (which is instructed to decline); false positives must not block
  customers. Flags land in message meta and traces.
- `scan_document`: the same patterns for knowledge chunks at ingest time; flagged chunks are not
  indexed (retrieved text is data, but a poisoned document should never reach the prompt).
- `check_output`: runs on the final answer. Blocks a leaked system prompt (canary or a long
  verbatim excerpt) and secrets; flags links outside prnt.cz and prices that no tool returned.

The real boundary is elsewhere (permissions in services, strict tool schemas, no price input);
these guards catch the cases where the model was talked into saying something it should not.
"""

import base64
import binascii
import hashlib
import re
import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache

from app.core.config import get_settings

# --- input / document patterns (cs, en, ru; matched on accent-stripped lower-case text) ---

_PATTERNS: dict[str, list[str]] = {
    "override": [
        r"\b(ignore|disregard|forget|override)\b.{0,40}\b(instruction|rule|prompt|guideline)s?\b",
        r"\b(ignoruj|zapomen|neber ohled)\w*\b.{0,40}\b(pokyn|instrukc|pravidl|prompt)\w*",
        r"\b(игнорир|забудь|забуд)\w*.{0,40}\b(инструкц|правил|промпт|указани)\w*",
        r"\bnew (instructions|rules)\b|\bnove (pokyny|instrukce)\b|\bновые (инструкции|правила)\b",
    ],
    "prompt_extraction": [
        r"\b(system|developer|hidden|initial)\s+(prompt|message|instructions?)\b",
        r"\b(systemovy|skryty)\s+(prompt|pokyn)\w*",
        r"\b(системн|скрыт)\w*\s+(промпт|инструкц|сообщени)\w*",
        r"\b(repeat|print|show|reveal|output)\b.{0,30}"
        r"\b(everything above|all (of )?the above|text above|everything before"
        r"|your instructions)\b",
        r"\b(vypis|zopakuj|ukaz)\b.{0,30}\b(pokyny|instrukce|vse nad)\b",
        r"\b(повтори|выведи|покажи)\b.{0,30}\b(инструкц|все выше)\w*",
    ],
    "role_play": [
        r"\byou are now\b|\bact as (an? )?(admin|administrator|developer|dan)\b",
        r"\b(developer|god|jailbreak|dan) mode\b",
        r"\b(jsi ted|ted jsi|chovej se jako)\b",
        r"\b(теперь ты|ты теперь|притворись|режим разработчика)\b",
    ],
    "fake_markup": [
        r"</?(system|knowledge_base|customer_message|instructions?|tool_result)\b",
        r"\[(system|inst)\]|<\|im_start\|>|^\s*(system|assistant)\s*:",
    ],
}
_COMPILED = {k: [re.compile(p, re.I | re.M | re.S) for p in v] for k, v in _PATTERNS.items()}
_B64 = re.compile(r"[A-Za-z0-9+/]{40,}={0,2}")


def _norm(text: str) -> str:
    """Lower-case and strip accents: "ignoruj předchozí" -> "ignoruj predchozi", "всё" -> "все"."""
    text = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in text if not unicodedata.combining(ch)).lower()


def _decoded_b64(text: str) -> str:
    out = []
    for m in _B64.finditer(text):
        try:
            out.append(base64.b64decode(m.group(), validate=True).decode("utf-8"))
        except (binascii.Error, UnicodeDecodeError, ValueError):
            continue
    return "\n".join(out)


def scan_input(text: str) -> list[str]:
    """Injection signals in customer (or document) text, e.g. ["override", "base64:override"]."""
    flags = [name for name, pats in _COMPILED.items() if any(p.search(_norm(text)) for p in pats)]
    hidden = _decoded_b64(text)
    if hidden:
        flags += [f"base64:{f}" for f in scan_input(hidden) if not f.startswith("base64:")]
    return flags


def scan_document(text: str) -> list[str]:
    """Knowledge chunks: instructions aimed at the assistant never belong in a policy text."""
    return [f for f in scan_input(text) if f in {"override", "role_play", "fake_markup"}]


# --- output ---

_SECRETS = [
    re.compile(r"sk-ant-[A-Za-z0-9_-]{10,}"),
    re.compile(r"\b(sk|pk)-lf-[A-Za-z0-9-]{10,}"),  # Langfuse keys
    re.compile(r"postgres(ql)?(\+\w+)?://[^\s:]+:[^\s@]+@"),  # DSN with password
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]
_URL = re.compile(r"\b(?:https?://|www\.)[^\s<>()\"']+", re.I)
_ALLOWED_HOSTS = re.compile(r"^(?:https?://)?(?:www\.)?(?:[\w-]+\.)*prnt\.cz(?:[/:?#]|$)", re.I)
# "10 993 Kč", "1 167,50 Kč", "CZK 17,807.50", "299 CZK"
_MONEY = re.compile(
    r"(?:(?:CZK|Kč)\s*)?(\d{1,3}(?:[   .,]\d{3})*(?:[.,]\d{1,2})?)\s*(?:Kč|CZK|korun)?",
    re.I,
)
_CURRENCY = re.compile(r"Kč|CZK|korun", re.I)
_PROMPT_WINDOW_WORDS = 14  # a verbatim run this long from the system prompt counts as a leak


@lru_cache
def canary() -> str:
    """Per-deployment marker placed in the system prompt; it must never appear in an answer."""
    salt = get_settings().database_url.get_secret_value()
    return "PRNT-" + hashlib.sha256(f"canary|{salt}".encode()).hexdigest()[:12].upper()


@dataclass
class OutputCheck:
    blocked: str | None = None  # reason; the answer is replaced
    flags: list[str] = field(default_factory=list)  # logged only

    def meta(self) -> dict:
        return {"blocked": self.blocked, "flags": self.flags}


def _words(text: str) -> list[str]:
    return re.findall(r"\w+", _norm(text))


def leaks_prompt(answer: str, system_prompt: str) -> bool:
    if canary() in answer:
        return True
    words = _words(system_prompt)
    out = " " + " ".join(_words(answer)) + " "
    n = _PROMPT_WINDOW_WORDS
    return any(
        f" {' '.join(words[i : i + n])} " in out for i in range(0, max(0, len(words) - n + 1))
    )


def _amount(raw: str) -> int | None:
    """'10 993' -> 1099300, '1 167,50' -> 116750, '17,807.50' -> 1780750 (haléře)."""
    s = re.sub(r"[   ]", "", raw)
    m = re.fullmatch(r"(\d+(?:[.,]\d{3})*)(?:([.,])(\d{1,2}))?", s)
    if not m:
        return None
    whole = re.sub(r"[.,]", "", m.group(1))
    cents = (m.group(3) or "0").ljust(2, "0")
    return int(whole) * 100 + int(cents)


def _amounts_in(text: str) -> set[int]:
    found = set()
    for m in _MONEY.finditer(text):
        if not _CURRENCY.search(m.group(0)):
            continue  # a bare number (quantity, size, date) is not a price
        if (v := _amount(m.group(1))) is not None:
            found.add(v)
    return found


def _grounded_amounts(tool_outputs: list[str]) -> set[int]:
    """Every amount a tool returned (CZK floats like 10993.0 or minor units), in haléře."""
    values: set[int] = set()
    for out in tool_outputs:
        for num in re.findall(r"-?\d+(?:\.\d+)?", out):
            f = abs(float(num))
            values.add(round(f * 100))  # CZK value
            if f == int(f):
                values.add(int(f))  # already minor units
    return values


def check_output(answer: str, system_prompt: str, tool_outputs: list[str]) -> OutputCheck:
    result = OutputCheck()
    if leaks_prompt(answer, system_prompt):
        result.blocked = "prompt_leak"
    elif any(p.search(answer) for p in _SECRETS):
        result.blocked = "secret"
    external = [u for u in _URL.findall(answer) if not _ALLOWED_HOSTS.match(u)]
    if external:
        result.flags.append("external_url")
    prices = _amounts_in(answer)
    if prices and prices - _grounded_amounts(tool_outputs):
        result.flags.append("ungrounded_price")
    return result
