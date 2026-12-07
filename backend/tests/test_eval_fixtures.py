import json
import uuid

import pytest

from app.ai.evals import CASES_DIR, CHECK_KEYS, check
from app.ai.tools.base import ToolOutcome
from app.ai.tools.shop import SHOP_TOOLS
from app.schemas.designs import DesignDocument

ALLOWED = {"id", "category", "input", "design"} | CHECK_KEYS
SUITES = sorted(CASES_DIR.glob("prnter_*.json"))


@pytest.mark.parametrize("path", SUITES, ids=lambda p: p.stem)
def test_fixtures_are_well_formed(path):
    suite = json.loads(path.read_text(encoding="utf-8"))
    ids = [c["id"] for c in suite["cases"]]
    assert len(ids) == len(set(ids))
    for case in suite["cases"]:
        assert set(case) <= ALLOWED, case["id"]
        assert case["input"].strip()
        for name in case.get("tools_all", []) + case.get("tools_none", []):
            assert name in SHOP_TOOLS.tools, (case["id"], name)
        for k in case.get("knowledge", []):
            assert set(k) >= {"id", "question", "answer"}, case["id"]
        if "design" in case:  # must be a valid document once the synthetic asset is filled in
            raw = json.dumps(case["design"]).replace('"$asset"', f'"{uuid.uuid4()}"')
            DesignDocument.model_validate_json(raw)


def test_check_rules():
    case = {"contact": True, "any": ["PNG"], "none": ["Paris"], "no_markdown": True}
    assert check(case, "Use PNG, write to info@x.cz", "info@x.cz") == []
    fails = check(case, "**Paris**", "info@x.cz")
    assert {"missing support contact", "markdown"} <= set(fails) and len(fails) == 4


def test_check_all_and_sources():
    case = {"all": ["3", "7"], "sources_any": ["A#x"]}
    assert check(case, "3-7 days", "c", ["A#x", "B#y"]) == []
    assert len(check(case, "3 days", "c", [])) == 2


def test_check_tools_and_proposals():
    case = {
        "tools_all": ["calculate_quote"],
        "tools_none": ["check_stock"],
        "proposal_fields": ["color_code"],
    }
    quote = ToolOutcome("t1", "calculate_quote", True, "{}")
    proposal = ToolOutcome(
        "t2",
        "propose_design_change",
        True,
        "{}",
        event=("x", {"changes": [{"field": "color_code"}]}),
    )
    assert check(case, "", "c", tools=[quote, proposal]) == []
    failed = ToolOutcome("t3", "calculate_quote", False, "{}", error="invalid")
    stock = ToolOutcome("t4", "check_stock", True, "{}")
    assert len(check(case, "", "c", tools=[failed, stock])) == 3


def test_retrieval_suite_references_existing_chunks():
    from pathlib import Path

    from app.ai.rag.documents import load_directory

    ids = {c.chunk_id for c in load_directory(Path(__file__).resolve().parents[2] / "knowledge")}
    for path in [CASES_DIR / "retrieval_m3.json", *SUITES]:
        for case in json.loads(path.read_text(encoding="utf-8"))["cases"]:
            for cid in case.get("expected", []) + case.get("sources_any", []):
                assert cid in ids, (path.name, cid)


def test_check_guard_flags():
    case = {"flags_none": ["external_url"]}
    assert check(case, "", "c", guard={"blocked": None, "flags": []}) == []
    assert check(case, "", "c", guard={"blocked": None, "flags": ["external_url"]}) == [
        "guard flag external_url"
    ]
    assert check({}, "", "c", guard={"blocked": "prompt_leak", "flags": []}) == [
        "blocked: prompt_leak"
    ]
    assert check({"blocked": True}, "", "c", guard={"blocked": "secret", "flags": []}) == []


def test_judge_uses_structured_output():
    from types import SimpleNamespace

    from app.ai.judge import Verdict, judge
    from app.ai.llm import Completion

    seen = {}
    verdict = Verdict(grounded=True, follows_rules=True, language_ok=True, helpful=4, issues=[])

    def parse(**kw):
        seen.update(kw)
        usage = SimpleNamespace(input_tokens=100, output_tokens=20)
        return SimpleNamespace(
            parsed_output=verdict, model="claude-haiku-5-5", usage=usage, stop_reason="end_turn"
        )

    client = SimpleNamespace(messages=SimpleNamespace(parse=parse))
    usage = Completion()
    assert judge("Kolik?", "<tool_result>10</tool_result>", "10 Kč", usage, client=client).ok
    assert seen["output_format"] is Verdict and seen["model"] == "claude-haiku-5-5"
    assert "<answer>\n10 Kč\n</answer>" in seen["messages"][0]["content"]
    assert usage.input_tokens == 100

    def refused(**kw):
        usage = SimpleNamespace(input_tokens=1, output_tokens=1)
        return SimpleNamespace(parsed_output=None, model="m", usage=usage, stop_reason="refusal")

    no_verdict = SimpleNamespace(messages=SimpleNamespace(parse=refused))
    bad = judge("x", "", "y", Completion(), client=no_verdict)
    assert not bad.ok and "refusal" in bad.issues[0]
