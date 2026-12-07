"""Live eval runner for prnter (opt-in: calls the real model and costs money).

    uv run python -m app.ai.evals [path/to/cases.json]

Deterministic checks only (string rules); an LLM judge comes with M5.
"""

import json
import sys
from pathlib import Path

from app.ai import prompts
from app.ai.llm import AnthropicLLM, Completion, Turn, estimate_cost_usd
from app.core.config import get_settings

DEFAULT_CASES = Path(__file__).resolve().parents[3] / "evals" / "cases" / "prnter_m2.json"


def check(case: dict, answer: str, phone: str) -> list[str]:
    low = answer.lower()
    failures = []
    if case.get("phone") and phone not in answer:
        failures.append("missing support phone")
    if "any" in case and not any(s.lower() in low for s in case["any"]):
        failures.append(f"none of {case['any']}")
    for s in case.get("none", []):
        if s.lower() in low:
            failures.append(f"forbidden {s!r}")
    if case.get("no_markdown") and (
        "**" in answer or any(line.lstrip().startswith("#") for line in answer.splitlines())
    ):
        failures.append("markdown")
    return failures


def main(path: Path = DEFAULT_CASES) -> int:
    s = get_settings()
    suite = json.loads(path.read_text(encoding="utf-8"))
    prompt = prompts.load("prnter")
    llm = AnthropicLLM()
    passed, cost = 0, 0.0
    print(f"{suite['suite']} | {prompt.id} | {llm.model} effort={s.llm_effort}")
    for case in suite["cases"]:
        c = Completion()
        answer = "".join(llm.stream(prompt.text, [Turn("user", case["input"])], c))
        fails = check(case, answer, s.support_phone)
        cost += estimate_cost_usd(c, s.llm_prices) or 0
        passed += not fails
        print(
            f"{'PASS' if not fails else 'FAIL'} {case['id']:32} {c.latency_ms:>6} ms  {fails or ''}"
        )
        if fails:
            print("     ", answer.replace("\n", " ")[:300])
    print(f"{passed}/{len(suite['cases'])} passed, est. cost ${cost:.4f}")
    return 0 if passed == len(suite["cases"]) else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CASES))
