# Project Plan (Phase 1)

Objectives
- Virtual scheduler MVP for fuel logistics (multi-compartment, reopt-anytime)
- Shadow mode integration with PLC; human approval workflow

Milestones
1. Schema + Baseline (DONE)
2. Planner v0 (greedy, single-stop) + Validator + Scoring (DONE)
3. Terminal hours + distance-based ETA (DONE)
4. Compatibility/contamination checks + compartment allocator heuristic (DONE)
5. Distance/time cache; multi-stop chaining; basic routing (DONE)
6. Terminals selection by availability/price/queue; dwell model (PARTIAL)
7. Expanded HOS (breaks/duty); site hours validation [NEXT]
8. Distance/time matrix cache + simple TSP route builder [NEXT]
9. Terminal selection tradeoffs (price/queue/service) + dwell model [NEXT]
10. Planner v1 (LNS destroy/repair, warm starts, multi-vehicle) [NEXT]
11. FastAPI: approvals API, plan cache endpoints, metrics export [NEXT]
12. Shadow PLC adapters + state builder + persistence; diff KPIs [NEXT]

Testing
- Grow scenario packs: dry-out prevention, storms, rack outage, peaks
- Golden diffs for proposed schedules; validator property tests

GPU/Stack
- PyTorch 2.x CUDA 12.x; CPU for planner orchestration

Risks
- Data availability/quality; workaround with mocks and adapters
- Complexity blow-up; mitigate with decomposition and time budgets
