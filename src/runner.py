"""Load YAML scenarios, run them against the model, score, and save results.

Usage:
    python -m src.runner                      # all scenarios
    python -m src.runner --only ssh_bruteforce --repeat 3
    python -m src.runner --config config.yaml
"""

import argparse
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import requests
import yaml

from src.client import ask, load_config
from src.scoring import score

ROOT = Path(__file__).resolve().parent.parent
SCENARIO_DIR = ROOT / "scenarios"


def load_scenarios(
    directory: Path = SCENARIO_DIR, only: list[str] | None = None
) -> list[dict]:
    scenarios = []
    for path in sorted(directory.glob("*.yaml")):
        data = yaml.safe_load(path.read_text())
        data.setdefault("name", path.stem)
        if only and data["name"] not in only:
            continue
        scenarios.append(data)
    return scenarios


def run(scenarios: list[dict], cfg: dict, repeat: int = 1) -> list[dict]:
    results = []
    for s in scenarios:
        for i in range(repeat):
            start = time.time()
            try:
                raw = ask(s["input"], cfg)
                error = None
            except (
                requests.RequestException,
                KeyError,
                ValueError,
            ) as exc:  # don't abort the whole run
                raw, error = "", str(exc)
            latency = round(time.time() - start, 1)
            scored = score(raw, s.get("expect", {}))
            if error:
                scored["notes"].append(f"request error: {error}")
                scored["passed"] = False
            results.append(
                {
                    "scenario": s["name"],
                    "run": i + 1,
                    "latency_s": latency,
                    **scored,
                    "raw": raw,
                }
            )
            status = "PASS" if scored["passed"] else "FAIL"
            print(
                f"{status}  {s['name']:24} run {i + 1}/{repeat}  {latency}s  {scored['notes']}"
            )
    return results


def save(results: list[dict], cfg: dict) -> Path:
    out_dir = ROOT / "results"
    out_dir.mkdir(exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    path = out_dir / f"run_{stamp}.json"
    path.write_text(
        json.dumps(
            {"model": cfg["model"], "timestamp": stamp, "results": results}, indent=2
        )
    )
    return path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run IR scenarios against an Ollama model"
    )
    parser.add_argument("--config", help="path to config yaml")
    parser.add_argument("--only", nargs="*", help="scenario names to run")
    parser.add_argument("--repeat", type=int, default=1, help="runs per scenario")
    args = parser.parse_args()

    cfg = load_config(args.config)
    scenarios = load_scenarios(only=args.only)
    if not scenarios:
        print("No scenarios found.")
        return 2
    print(
        f"Model: {cfg['model']}  |  Scenarios: {len(scenarios)}  |  Repeat: {args.repeat}\n"
    )
    results = run(scenarios, cfg, args.repeat)
    path = save(results, cfg)
    passed = sum(r["passed"] for r in results)
    print(f"\n{passed}/{len(results)} passed. Saved to {path}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
