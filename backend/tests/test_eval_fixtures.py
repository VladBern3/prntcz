import json

from app.ai.evals import DEFAULT_CASES, check

ALLOWED = {"id", "category", "input", "phone", "any", "none", "no_markdown"}


def test_fixtures_are_well_formed():
    suite = json.loads(DEFAULT_CASES.read_text(encoding="utf-8"))
    ids = [c["id"] for c in suite["cases"]]
    assert len(ids) == len(set(ids))
    for case in suite["cases"]:
        assert set(case) <= ALLOWED, case["id"]
        assert case["input"].strip()


def test_check_rules():
    case = {"phone": True, "any": ["PNG"], "none": ["Paris"], "no_markdown": True}
    assert check(case, "Use PNG, call +420 1", "+420 1") == []
    fails = check(case, "**Paris**", "+420 1")
    assert {"missing support phone", "markdown"} <= set(fails) and len(fails) == 4
