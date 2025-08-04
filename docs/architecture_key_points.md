# Architectural Key Points

Problem framing
- NP-hard heterogeneous VRP: multi-load, multi-drop, multi-compartment with time windows, HOS, contamination, and VMI dry-out risk
- Mode: anytime planner with time budgets; human-in-the-loop approval; shadow→pilot→prod

Core architecture
- Universal state: resources, tasks, terminals, network, stochastic models; minimal now, extensible via schema version + extras
- Encoder: transformer over sets (resources/tasks/constraints) producing latent plan context
- Planner: RL-guided Large Neighborhood Search (destroy/repair) with compartment packing subroutine
- Hierarchical policy: assign → sequence → timing → compartment; fallback heuristics for overload
- Constraint layer: universal + domain-specific validators via registry; explainable violations
- Scoring engine: modular terms (service, empty_miles, margin, stockout_risk, position_value) weighted by config

Scalability & decomposition
- Partition by depot/region/shift; rolling horizon; incremental reopt using state deltas and warm starts from PlanCache
- Caching layers: distances/drive-time, compatibility, dwell/queue distributions; GPU batches for policy eval
- Telemetry-driven triggers: orders/tanks/traffic/weather/rack/HOS; debounce and rate-limit

Training strategy
- Offline: imitation learning from legacy + synthetic curriculum; then PPO for RL fine-tune
- Curriculum: start deterministic, add stochasticity and constraints progressively
- Evaluation: shadow A/B vs legacy; KPI gates for promotion

Extensibility
- Config-first: YAML objectives, constraints, penalties; unknown keys ignored
- Registries: constraints, scoring terms, triggers, adapters; plug-and-play modules
- Schema versioning: ProposedSchedule vN with extras bag to add fields safely

Operations & safety
- Modes: shadow (read-only), propose (drafts), pilot (approve→commit)
- Idempotent writes, diffs, rollback; full audit trail; rate limits per endpoint
- Observability: metrics, traces, plan diffs, decision latency, constraint hit rates

GPU/stack
- PyTorch 2.x CUDA 12.x on RTX 3090; AMP/autocast; CPU fallback for planner core
- Use GPU for encoder/policy eval and large matops; keep LNS orchestration on CPU

Testing
- Scenario packs: dry-out prevention, storm, rack outage, peak demand, HOS edge cases
- Property tests for validators; golden-plan diffs; stochastic tests with fixed seeds
