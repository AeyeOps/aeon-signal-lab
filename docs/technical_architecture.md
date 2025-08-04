# Technical Architecture

Components
- Adapters: plc_shadow.PLCShadow (fetch raw), ops.shadow_plc.PLCShadowAdapter (diff KPIs)
- State: state.universal.UniversalLogisticsState (schema), state builder (TBD)
- Solver: solver.anytime_planner (greedy multi-stop), solver.lns (LNS wrapper)
- Routing: routing.tsp (greedy tsp), routing.distance_cache (cache)
- Terminals: terminals.selector (tradeoffs + dwell influence)
- Validator: validator.checks (tw/hos/capacity/compat), validator.hos (breaks/site-hours)
- Scoring: scoring.engine (terms registry), scoring.terms.* (service, slack, distance, dwell, etc.)
- Ops: ops.plan_cache (warm starts), ops.approvals (in-memory), ops.triggers (hooks)
- UI/API: ui.app (FastAPI endpoints: plan, kpis, metrics/export, diffs, approvals)
- Metrics: metrics.kpis (KPIs), metrics.exporter (file export)

Data Flow
1. Adapters fetch raw → State builder maps to UniversalLogisticsState
2. Solver plans using terminals, routing, and caches; warm-start via plan_cache
3. Validator checks constraints; Scoring computes objective terms; KPIs derived
4. UI exposes endpoints for planning, KPIs, metrics export, diffs, approvals
5. PLC Shadow diff compares candidate vs legacy KPIs

Extensibility
- Registry patterns for constraints and scoring; YAML-driven objectives
- Schema versioning; extras bag for forward-compatible fields
- Plug-in adapters and triggers; modular directories per concern

Performance
- LNS time budgets; incremental reopt; caching distances; GPU-ready encoder (future)
- Multi-vehicle reassignment in LNS; destroy/repair loop for exploration

Security & Ops
- No secrets in logs; add auth and persistence next (SQLite); rate limiting recommended
- Metrics export for monitoring; Prometheus integration planned
