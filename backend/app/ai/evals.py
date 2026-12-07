"""Live eval runner for prnter (opt-in: calls the real model and costs money).

    uv run python -m app.ai.evals                      # all suites in evals/cases/prnter_*.json
    uv run python -m app.ai.evals path/to/cases.json

Runs the same pipeline as the chat (retrieval from Qdrant + knowledge block + system prompt),
so `docker compose up -d qdrant` and a synced knowledge base are needed. Deterministic string
checks only; an LLM judge comes with M5.
"""

import json
import sys
from pathlib import Path

from app.ai import prompts
from app.ai.llm import AnthropicLLM, Completion, Turn, estimate_cost_usd
from app.ai.rag.retrieval import retrieve
from app.core.config import get_settings
from app.services.chat import retrieval_query, with_knowledge

CASES_DIR = Path(__file__).resolve().parents[3] / "evals" / "cases"
DEFAULT_CASES = CASES_DIR / "prnter_m2.json"
CHECK_KEYS = {"contact", "any", "all", "none", "sources_any", "no_markdown"}


def check(case: dict, answer: str, contact: str, sources: list[str] | None = None) -> list[str]:
    low = answer.lower()
    failures = []
    if case.get("contact") and contact not in answer:
        failures.append("missing support contact")
    if "any" in case and not any(s.lower() in low for s in case["any"]):
        failures.append(f"none of {case['any']}")
    for s in case.get("all", []):
        if s.lower() not in low:
            failures.append(f"missing {s!r}")
    for s in case.get("none", []):
        if s.lower() in low:
            failures.append(f"forbidden {s!r}")
    if "sources_any" in case and not set(case["sources_any"]) & set(sources or []):
        failures.append(f"not retrieved: {case['sources_any']}")
    if case.get("no_markdown") and (
        "**" in answer or any(line.lstrip().startswith("#") for line in answer.splitlines())
    ):
        failures.append("markdown")
    return failures


def run_suite(path: Path, llm: AnthropicLLM) -> tuple[int, int, float]:
    s = get_settings()
    suite = json.loads(path.read_text(encoding="utf-8"))
    prompt = prompts.load("prnter")
    passed, cost = 0, 0.0
    print(f"\n{suite['suite']} | {prompt.id} | {llm.model} effort={s.llm_effort}")
    for case in suite["cases"]:
        history = [Turn("user", case["input"])]
        retrieval = retrieve(retrieval_query(history))
        sources = [h.chunk_id for h in retrieval.hits]
        c = Completion()
        answer = "".join(llm.stream(prompt.text, with_knowledge(history, retrieval), c))
        fails = check(case, answer, s.support_email, sources)
        cost += estimate_cost_usd(c, s.llm_prices) or 0
        passed += not fails
        status = "PASS" if not fails else "FAIL"
        print(f"{status} {case['id']:30} {c.latency_ms:>6} ms  rag={len(sources)}  {fails or ''}")
        if fails:
            print("     ", answer.replace("\n", " ")[:400])
    return passed, len(suite["cases"]), cost


def main(paths: list[Path]) -> int:
    llm = AnthropicLLM()
    total_passed = total = 0
    total_cost = 0.0
    for path in paths:
        p, n, c = run_suite(path, llm)
        total_passed, total, total_cost = total_passed + p, total + n, total_cost + c
    print(f"\n{total_passed}/{total} passed, est. cost ${total_cost:.4f}")
    return 0 if total_passed == total else 1


if __name__ == "__main__":
    args = [Path(a) for a in sys.argv[1:]] or sorted(CASES_DIR.glob("prnter_*.json"))
    sys.exit(main(args))
