"""Live eval runner for prnter (opt-in: calls the real model and costs money).

    uv run python -m app.ai.evals                      # all suites in evals/cases/prnter_*.json
    uv run python -m app.ai.evals path/to/cases.json

Runs the same pipeline as the chat: retrieval from Qdrant, knowledge block, system prompt and the
agent loop with the real tools against the local database (Postgres + Qdrant must be up). Each
run uses a fresh synthetic guest session; its quotes, designs and assets are deleted afterwards.
Deterministic string and tool checks only; an LLM judge comes with M5.
"""

import json
import sys
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import delete

from app.ai import prompts
from app.ai.agent import run_agent
from app.ai.llm import AnthropicLLM, Completion, Turn, as_messages, estimate_cost_usd
from app.ai.rag.retrieval import retrieve
from app.ai.tools.base import ToolContext, ToolOutcome
from app.ai.tools.shop import SHOP_TOOLS
from app.core.authz import Principal
from app.core.config import get_settings
from app.db import get_session_factory
from app.models import Asset, AuthSession, Design, Quote, Role
from app.schemas.designs import DesignDocument
from app.services import designs
from app.services.chat import retrieval_query, with_knowledge
from app.services.identity import create_session

CASES_DIR = Path(__file__).resolve().parents[3] / "evals" / "cases"
CHECK_KEYS = {
    "contact",
    "any",
    "all",
    "none",
    "sources_any",
    "no_markdown",
    "tools_all",
    "tools_none",
    "proposal_fields",
}


def check(
    case: dict,
    answer: str,
    contact: str,
    sources: list[str] | None = None,
    tools: list[ToolOutcome] | None = None,
) -> list[str]:
    low = answer.lower()
    tools = tools or []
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
    used_ok = {t.name for t in tools if t.ok}
    for name in case.get("tools_all", []):
        if name not in used_ok:
            failures.append(f"tool not used: {name}")
    for name in case.get("tools_none", []):
        if name in {t.name for t in tools}:
            failures.append(f"tool must not be used: {name}")
    if "proposal_fields" in case:
        changed = {c["field"] for t in tools if t.event for c in t.event[1]["changes"]}
        if missing := set(case["proposal_fields"]) - changed:
            failures.append(f"proposal missing {sorted(missing)}")
    return failures


@contextmanager
def eval_guest() -> Iterator[Principal]:
    """A throwaway guest session; everything it owns is removed afterwards."""
    factory = get_session_factory()
    with factory() as db:
        session, _ = create_session(db)
        db.commit()
        principal = Principal(session_id=session.id, user_id=None, role=Role.GUEST)
    try:
        yield principal
    finally:
        with factory() as db:
            for model in (Quote, Design, Asset):
                db.execute(delete(model).where(model.owner_session_id == principal.session_id))
            db.execute(delete(AuthSession).where(AuthSession.id == principal.session_id))
            db.commit()


def make_design(principal: Principal, spec: dict) -> uuid.UUID:
    """A saved design from a case's `design` spec; placements get a synthetic asset row."""
    with get_session_factory()() as db:
        asset = Asset(
            original_filename="eval-logo.png",
            content_type="image/png",
            width_px=500,
            height_px=500,
            size_bytes=1000,
            sha256="0" * 64,
            storage_key=f"eval/{uuid.uuid4()}.png",
            owner_session_id=principal.session_id,
        )
        db.add(asset)
        db.flush()
        doc = json.loads(json.dumps(spec).replace('"$asset"', f'"{asset.id}"'))
        out = designs.create_design(db, principal, "classic-tshirt", DesignDocument(**doc))
        db.commit()
        return out.id


def run_case(
    case: dict, llm: AnthropicLLM, principal: Principal
) -> tuple[str, list, list, Completion]:
    prompt = prompts.load("prnter")
    design_id = make_design(principal, case["design"]) if "design" in case else None
    history = [Turn("user", case["input"])]
    retrieval = retrieve(retrieval_query(history))
    messages = as_messages(with_knowledge(history, retrieval))
    ctx = ToolContext(principal, get_session_factory(), design_id)
    total = Completion()
    parts: list[str] = []
    tools: list[ToolOutcome] = []
    for ev in run_agent(
        llm, prompt.text, messages, SHOP_TOOLS.for_principal(principal), ctx, total
    ):
        if ev.tool is not None:
            tools.append(ev.tool)
        else:
            parts.append(ev.text)
    return "".join(parts), [h.chunk_id for h in retrieval.hits], tools, total


def run_suite(path: Path, llm: AnthropicLLM) -> tuple[int, int, float]:
    s = get_settings()
    suite = json.loads(path.read_text(encoding="utf-8"))
    prompt = prompts.load("prnter")
    passed, cost = 0, 0.0
    print(f"\n{suite['suite']} | {prompt.id} | {llm.model} effort={s.llm_effort}")
    for case in suite["cases"]:
        with eval_guest() as principal:
            answer, sources, tools, c = run_case(case, llm, principal)
        fails = check(case, answer, s.support_email, sources, tools)
        cost += estimate_cost_usd(c, s.llm_prices) or 0
        passed += not fails
        status = "PASS" if not fails else "FAIL"
        used = ",".join(t.name + ("" if t.ok else "!") for t in tools) or "-"
        print(
            f"{status} {case['id']:30} {c.latency_ms:>6} ms  rag={len(sources)} "
            f"tools={used}  {fails or ''}"
        )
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
