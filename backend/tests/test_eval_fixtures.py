import json

import pytest

from app.ai.evals import CASES_DIR, CHECK_KEYS, check

ALLOWED = {"id", "category", "input"} | CHECK_KEYS
SUITES = sorted(CASES_DIR.glob("prnter_*.json"))


@pytest.mark.parametrize("path", SUITES, ids=lambda p: p.stem)
def test_fixtures_are_well_formed(path):
    suite = json.loads(path.read_text(encoding="utf-8"))
    ids = [c["id"] for c in suite["cases"]]
    assert len(ids) == len(set(ids))
    for case in suite["cases"]:
        assert set(case) <= ALLOWED, case["id"]
        assert case["input"].strip()


def test_check_rules():
    case = {"contact": True, "any": ["PNG"], "none": ["Paris"], "no_markdown": True}
    assert check(case, "Use PNG, write to info@x.cz", "info@x.cz") == []
    fails = check(case, "**Paris**", "info@x.cz")
    assert {"missing support contact", "markdown"} <= set(fails) and len(fails) == 4


def test_check_all_and_sources():
    case = {"all": ["3", "7"], "sources_any": ["A#x"]}
    assert check(case, "3-7 days", "c", ["A#x", "B#y"]) == []
    assert len(check(case, "3 days", "c", [])) == 2


def test_retrieval_suite_references_existing_chunks():
    from pathlib import Path

    from app.ai.rag.documents import load_directory

    ids = {c.chunk_id for c in load_directory(Path(__file__).resolve().parents[2] / "knowledge")}
    for path in [CASES_DIR / "retrieval_m3.json", *SUITES]:
        for case in json.loads(path.read_text(encoding="utf-8"))["cases"]:
            for cid in case.get("expected", []) + case.get("sources_any", []):
                assert cid in ids, (path.name, cid)
