# Architecture

Directories
- adapters/: VMI, orders, vehicles, terminals, traffic, weather, economics; compatibility matrix
- state/: UniversalLogisticsState + stochastic models (drive/dwell/queues)
- solver/: anytime planner (LNS + RL-guided destroy/repair), compartment allocator
- validator/: constraints (HOS, windows, German regs, contamination), explain violations
- scoring/: multi-objective score with shift-specific weights; stockout risk & position value
- ops/: reopt engine, triggers, plan cache, audit, shadow comparator vs legacy
- ui/: proposed-schedule JSON schema + diff generation; approval API endpoints
- tests/: scenario packs (dry-out prevention, storm, rack outage, peak demand) + e2e

Key Components
- CompatibilityMatrixService: product mixing rules, cleaning times, contamination risk
- StochasticModels: calibrated dwell/drive/rack queue distributions; online updates
- ConstraintValidator: universal + domain-specific layers
- AnytimePlanner: LNS with time-bounded iterations, warm starts from PlanCache
- PositionValue: next-opportunity value estimate for future-state objective

Interfaces
- Ingest(events)->StateDelta; BuildState()->UniversalLogisticsState
- Plan(state, time_budget)->ProposedSchedule
- Validate(plan, state)->violations[]; Score(plan, state)->metrics
- Approve(plan)->commit; Reopt(trigger)->new plan
