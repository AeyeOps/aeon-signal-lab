# CRUSH.md

Repo quickstart
- Python 3.10+. Create venv: python3 -m venv .venv && source .venv/bin/activate
- Install deps: pip install -r requirements.txt
- Run smoke tests: pytest -q

Build/lint/test
- Full test run: pytest -q
- Single file: pytest -q tests/test_validator_smoke.py
- Single test: pytest -q tests/test_validator_smoke.py::test_basic
- Filter by keyword: pytest -q -k "smoke and not e2e"
- Stop on first failure: pytest -q -x
- Coverage (if installed): pytest -q --cov=.
- Type check (if mypy installed): mypy .
- Lint/format (if tools installed): ruff check .; ruff format .

Run apps/scripts
- API (dev): uvicorn ui.app:app --reload
- Train: bash scripts/run_train.sh
- Load PLC local: python scripts/load_plc_local.py --base path/to/data

Project conventions
- Imports: standard lib, third-party, then local; absolute imports preferred; keep groups separated by a blank line.
- Formatting: Black/PEP8 style; 88-char lines; use ruff’s autofix when available; no trailing whitespace.
- Types: add typing to public functions and dataclasses; Prefer typing.NamedTuple/dataclasses where appropriate; enable from __future__ annotations where needed.
- Naming: snake_case for functions/vars; PascalCase for classes; UPPER_SNAKE for constants; module names are short snake_case.
- Errors: raise specific exceptions; avoid bare except; don’t log secrets; include context in messages; return early on invalid inputs.
- Config: YAML in configs/; don’t hardcode paths; use env vars for secrets (see README Run API section).
- Tests: place under tests/ mirroring package layout; use pytest fixtures; deterministic seeds; avoid sleep-based waits.
- Logging/metrics: use metrics/logger.py and metrics/kpis.py; no prints in libraries.
- Architecture: keep adapters/ small and pure; validator/ enforces constraints; solver/ is deterministic core; signals/ provide data sources.

Tooling notes
- Pytest configured via pyproject.toml (pythonpath=["."]); no custom plugins assumed.
- No Cursor/Copilot rule files detected.

Housekeeping
- Add new CLI commands here for future agents. Keep this file ~20–30 lines.
