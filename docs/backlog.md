# Backlog (Lean)

Done
- [x] GeneratorManager API: session start/stop, hot-reload config; extended signals/utils (ids, geo ring/cluster)
- [x] UI dashboard: generators list + per-generator config apply; approvals list with pagination/filter
- [x] Persistence: SQLite schema with created_at/updated_at, indexed; list_plans API
- [x] State Builder: normalization + validation (keys, ranges); summary error collection
- [x] PLC loader API: POST /plc/load-local -> adapters.PLCShadowLocal + state_builder
- [x] Planner: greedy feasible constructor; ETA via DistanceMatrix; fallback route; two-stop chaining; V2 WIP
- [x] Sharding/Stitching: shard_by_geo, stitch(); LNS integrates sharding+stitch+repair
- [x] Operators: relocate/swap/two_opt with simple cost deltas
- [x] Provider scaffold: providers.registry register/get/list
- [x] Validator/KPIs: capacity per-stop check; KPIs include hours_used and throughput

Next (Phase 1)
- [ ] Acceptance policy tuning and cost functions; annealing schedule; operator weights
- [ ] Multi-load/multi-drop sequencing + cleaning delays from constraints

Scale-Out (Phase 3)
- [ ] Parallel shard execution; stitching boundary swaps; cross-shard repairs
- [ ] Distance/ETA microservice client toggle; move to provider registry

Enablers
- [ ] Determinism & traces: seeded RNG, decision logs, reproducible replays
- [ ] Config flags/provider registry for services (ETA, distance, signals)

Notes
- One test pending (round-robin multi-vehicle); infra preferred over test tweak.
