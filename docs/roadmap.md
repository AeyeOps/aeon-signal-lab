# ÆON Signal Lab: Planner Roadmap

Goal: world-class, scalable fuel logistics optimization under real-time signals and human oversight. Start with deterministic feasibility; evolve to near-optimal, horizontally scalable, anytime planning at market scale.

Phase 0 – Foundation (Weeks 0–2)
- Deterministic feasible constructor in AnytimePlanner: earliest-deadline-first + greedy insertion with capacity/compatibility, HOS, and time windows. Single-vehicle then multi-vehicle packing. Guarantees at least one route if feasible.
- Fast feasibility primitives: compartment allocator, compatibility matrix, dwell/drive ETA, simple queueing models. Pluggable distance cache.
- KPIs/metrics instrumentation; plan caching; approvals persistence; API/UI for start/stop sessions and config hot-reload.

Phase 1 – Bounded Local Search (Weeks 2–4)
- Operators: relocate, swap, 2-opt, chain insertion; acceptance: deterministic hill climb + simulated annealing fallback within time budget.
- Multi-drop/multi-load handling: sequence repair around terminals; partial refill logic; contamination/cleaning delays via compatibility matrix.
- Deterministic seeds; reproducibility; smoke/end-to-end test suite green.

Phase 2 – Anytime LNS Core (Weeks 4–8)
- Destroy/repair cycles guided by scoring deltas; segment- and cluster-aware destroy (geo/time/product families).
- Adaptive neighborhoods based on shadow gap vs incumbents; reheating when stuck.
- Rolling horizon: reoptimize only affected subroutes when new orders/signals arrive.

Phase 3 – Horizontal Scale-Out (Weeks 8–12)
- Sharding: partition by geography (k-means or depot Voronoi), time buckets, and product families; solve shards in parallel workers.
- Stitching/repair: cross-shard boundary reconciliation using exchange windows and inter-shard swaps.
- Multi-start per shard: N seeds (greedy variants/perturbations); beam of incumbents with periodic best-of merge.
- Shared services: distance/ETA microservice + cache; metrics exporter; plan store with versioning.

Phase 4 – Realism & Robustness (Weeks 12–16)
- Uncertainty: stochastic dwell/drive (parametric distributions); robust buffers; risk-adjusted scoring.
- HOS deep model: breaks, 60/70-hour cycles, shift resets; terminal/site calendars and curfews.
- Inventory dynamics: tank burn stochasticity; stockout risk curves; vendor rack constraints; product allocations.

Phase 5 – Human-in-the-Loop Excellence (Weeks 16–20)
- Explainability: per-decision deltas; why-not analyses; constraint conflict surfacing.
- Interactive edits: lock subroutes; soft constraints; sandbox vs live compare; shadow diffs + approvals audit.
- What-if: simulate order spikes, terminal outages, weather; scenario comparison with KPI deltas.

Phase 6 – Optimization Depth (Weeks 20–28)
- Metaheuristics: adaptive LNS, tabu memory, ruin-and-recreate hybrids, route-level DP for compartment packing.
- Column generation hook for routing core; label-setting with time windows as a repair oracle.
- Learning-guided repair: train policies to suggest destroy/repair candidates from signal features.

Phase 7 – Market-Scale Operations (Weeks 28+)
- Thousand-vehicle markets: hierarchical planning (depots -> regions -> routes); async regional reopt.
- SLA-aware anytime budgets; degradation modes: feasible-now, improve-later tiers.
- Reliability/SRE: autoscaling workers; backpressure on order intake; persistent caching; watchdogs.

Engineering Enablers
- Config-first: YAML weights/constraints; hot-reload; feature flags for operators.
- Determinism and traces: seeded RNG; decision logs; reproducible replays from signals.
- Performance hygiene: vectorized distance evals; batched ETA; memory-safe data structures.
- Safety: no secrets in logs; input validation; guardrails around HOS and compatibility.

Acceptance Criteria per Phase
- 0: All smoke tests green; single feasible plan under basic scenarios; <500ms for small instances.
- 1: >5% KPI improvement vs baseline on test corpus; <2s for 100-order synthetic.
- 2: Monotone improvement under time budgets; <5s for 200-order synthetic; incremental reopt <1s for small deltas.
- 3: Linear scale with shard count; end-to-end parallel solve; stitching maintains feasibility.
- 4+: Robust to perturbations; incident-free under HOS; measurable stockout reduction in sims.

Start here, ship often, keep time budgets hard, and iterate with metrics.