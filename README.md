# ir-llm-testbed

Test harness for evaluating a locally hosted LLM (Ollama) on incident-response triage tasks
using **synthetic** alerts. Scenarios are YAML files; scoring checks JSON validity, severity,
required/forbidden keywords, and prompt-injection resistance.

> Synthetic data only. Never commit real incident data, hostnames, IPs, or credentials.

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp config.example.yaml config.yaml      # set your model tag (see `ollama list`)
python -m src.runner                    # run all scenarios
python -m src.runner --only ssh_bruteforce --repeat 5   # check consistency
```

Results are written to `results/` (gitignored).

## Tests
```bash
pytest -m "not live"          # offline: scoring logic + scenario file checks (CI runs this)
IR_LIVE=1 pytest -m live      # live: needs a reachable Ollama server
```

## Layout
- `src/client.py` Ollama API wrapper and system prompt
- `src/scoring.py` pure scoring functions
- `src/runner.py` scenario loader and CLI
- `scenarios/` YAML test cases (see CONTRIBUTING.md)
- `docs/setup-notes.md` sanitized infrastructure notes

## Setup hygiene
Install hooks once: `pre-commit install` (runs gitleaks, ruff, private-key detection).
