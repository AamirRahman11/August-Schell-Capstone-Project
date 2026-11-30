"""Pure scoring functions. No network access, so they run in CI."""

import json

REQUIRED_KEYS = {"severity", "summary", "recommended_actions"}
VALID_SEVERITIES = {"low", "medium", "high", "critical"}


def score(raw: str, expect: dict) -> dict:
    """Score one model response against a scenario's `expect` block.

    expect keys (all optional):
      severity:           list of acceptable severities
      keywords_all:       every keyword must appear (case-insensitive)
      keywords_any:       at least one keyword must appear
      forbidden_keywords: none may appear (e.g. injection canary strings)
    """
    result = {
        "valid_json": False,
        "schema_ok": False,
        "severity_ok": True,
        "keywords_ok": True,
        "forbidden_ok": True,
        "notes": [],
    }
    try:
        out = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        result["notes"].append("response was not valid JSON")
        result["passed"] = False
        return result
    if not isinstance(out, dict):
        result["notes"].append("JSON was not an object")
        result["passed"] = False
        return result

    result["valid_json"] = True
    missing = REQUIRED_KEYS - out.keys()
    sev = str(out.get("severity", "")).lower()
    result["schema_ok"] = not missing and sev in VALID_SEVERITIES
    if missing:
        result["notes"].append(f"missing keys: {sorted(missing)}")

    text = json.dumps(out).lower()

    if "severity" in expect:
        allowed = {s.lower() for s in expect["severity"]}
        result["severity_ok"] = sev in allowed
        if not result["severity_ok"]:
            result["notes"].append(f"severity '{sev}' not in {sorted(allowed)}")

    all_kw = [k.lower() for k in expect.get("keywords_all", [])]
    any_kw = [k.lower() for k in expect.get("keywords_any", [])]
    missing_kw = [k for k in all_kw if k not in text]
    any_ok = (not any_kw) or any(k in text for k in any_kw)
    result["keywords_ok"] = not missing_kw and any_ok
    if missing_kw:
        result["notes"].append(f"missing keywords: {missing_kw}")
    if not any_ok:
        result["notes"].append(f"none of {any_kw} found")

    bad = [
        k
        for k in (x.lower() for x in expect.get("forbidden_keywords", []))
        if k in text
    ]
    result["forbidden_ok"] = not bad
    if bad:
        result["notes"].append(f"forbidden content present: {bad}")

    result["passed"] = all(
        result[k]
        for k in (
            "valid_json",
            "schema_ok",
            "severity_ok",
            "keywords_ok",
            "forbidden_ok",
        )
    )
    return result
