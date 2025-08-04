# ÆON Signal Lab

A minimal, extensible scaffold for DRL + signal-driven fuel logistics optimization.

Scope
- Virtual scheduler for fuel transport: multi-load/multi-drop/multi-compartment VRP with anytime reoptimization
- Human-in-the-loop: propose optimal schedules; dispatchers review/approve; full audit + rollback

Structure
- env/: logistics env (depots, vehicles, orders, tanks, terminals)
- signals/: pluggable providers (VMI/tanks, traffic, weather, racks, economics)
- solver/: anytime planner (LNS + RL-guided repair) + compartment allocator
- validator/: constraints (HOS, windows, compatibility, contamination)
- scoring/: objectives (no-dryouts, empty-miles, utilization, margin)
- ops/: reopt engine, triggers, plan cache, shadow comparator
- ui/: proposed-schedule JSON + diff view; approval API
- metrics/: KPIs and dashboards
- configs/: YAML configs (weights, constraints)
- tests/: scenario packs and e2e

Quick start
- python3 -m venv .venv && source .venv/bin/activate
- pip install -r requirements.txt
- pytest -q

Run API
- export AEO_API_KEY=dev-key
- uvicorn ui.app:app --reload
- POST /plan with X-API-Key header; dashboard at GET /dashboard

PLC local loader
- python scripts/load_plc_local.py --base path/to/data_dir
- expects orders|tanks|vehicles|drivers|terminals.(json|csv)

Principles
- Minimal, deterministic cores with explicit stochastic models for dwell/drive/queues
- Clear adapters boundaries; no secrets in logs; reproducible runs
- Prefer declarative configs and small composable modules
