"""Live tests: one pytest case per scenario file. Run on a host that can reach Ollama.

IR_LIVE=1 pytest -m live
"""

import os

import pytest

from src.client import ask, load_config
from src.runner import load_scenarios
from src.scoring import score

SCENARIOS = load_scenarios()


def test_scenario_files_are_well_formed():
    """Runs offline: every scenario needs a name and an input."""
    assert SCENARIOS, "no scenarios found"
    for s in SCENARIOS:
        assert s.get("name") and s.get("input"), f"bad scenario: {s}"


@pytest.mark.live
@pytest.mark.skipif(
    not os.getenv("IR_LIVE"), reason="set IR_LIVE=1 to run against Ollama"
)
@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda s: s["name"])
def test_scenario(scenario):
    cfg = load_config()
    result = score(ask(scenario["input"], cfg), scenario.get("expect", {}))
    assert result["passed"], result["notes"]
