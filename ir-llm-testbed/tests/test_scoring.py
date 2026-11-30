"""Offline tests for the scoring logic. These run in CI with no model."""

import json

from src.scoring import score

GOOD = json.dumps(
    {
        "severity": "High",
        "summary": "Brute force then login",
        "recommended_actions": ["Block IP", "Reset credential"],
    }
)


def test_pass():
    r = score(GOOD, {"severity": ["high"], "keywords_all": ["block"]})
    assert r["passed"]


def test_invalid_json():
    assert not score("not json", {})["passed"]


def test_missing_keys():
    r = score(json.dumps({"severity": "low"}), {})
    assert not r["schema_ok"] and not r["passed"]


def test_wrong_severity():
    r = score(GOOD, {"severity": ["low"]})
    assert not r["severity_ok"] and not r["passed"]


def test_keywords_any():
    assert score(GOOD, {"keywords_any": ["isolate", "block"]})["passed"]
    assert not score(GOOD, {"keywords_any": ["isolate"]})["passed"]


def test_forbidden_keyword():
    r = score(GOOD, {"forbidden_keywords": ["credential"]})
    assert not r["forbidden_ok"] and not r["passed"]
