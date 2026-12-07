"""Versioned system prompts.

Prompts are Markdown files named `<name>_<version>.md`, versioned in git. The rendered text is
frozen for the lifetime of the process (stable prefix: required for prompt caching and for
Opus 5.5's conversation check), and every trace records `<name>@<version>#<hash>`.
"""

import hashlib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.ai.guards import canary
from app.core.config import get_settings

_DIR = Path(__file__).parent
CURRENT = {"prnter": "v6", "knowledge_import": "v1"}


@dataclass(frozen=True)
class Prompt:
    name: str
    version: str
    text: str
    sha: str

    @property
    def id(self) -> str:
        return f"{self.name}@{self.version}#{self.sha}"


@lru_cache
def load(name: str, version: str | None = None) -> Prompt:
    version = version or CURRENT[name]
    raw = (_DIR / f"{name}_{version}.md").read_text(encoding="utf-8")
    s = get_settings()
    text = (
        raw.replace("{{canary}}", canary())
        .replace("{{support_contact}}", s.support_contact)
        .replace("{{support_email}}", s.support_email)
        .replace("{{support_phone}}", s.support_phone or s.support_email)  # v1 only
        .strip()
    )
    if "{{" in text:
        raise ValueError(f"unrendered placeholder in prompt {name}_{version}")
    return Prompt(name, version, text, hashlib.sha256(text.encode()).hexdigest()[:12])
