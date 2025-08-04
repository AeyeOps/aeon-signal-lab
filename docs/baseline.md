# Baseline: Virtual Scheduler for Fuel Logistics

Goals
- Maximize deliveries, minimize empty miles, eliminate dry-outs
- Multi-load, multi-drop, multi-compartment; stochastic; reopt anytime
- Human-in-the-loop approval; shadow vs legacy until pilot

Top Signals
- Tank/VMI state: level, burn rate, days-to-empty, critical/target, stockout cost
- Orders: hard/soft windows, penalties, priority/tier, contamination/compatibility
- Vehicle capacity: per-compartment capacities, product compatibility, cleaning state, load/unload times
- Driver/HOS: remaining drive/on-duty, breaks, shift bounds, home base
- Terminals/racks: product availability, queue lengths, outages, dwell distributions
- Travel graph: live/forecast speeds, closures, restrictions, distance/drive-time matrices
- Weather risk: precip/wind/visibility, road surface, black ice probability, alerts
- Network: fleet availability/positions/ETAs, depot capacity, preferred/restricted routes
- Economics: revenue/margin, variable costs (km/hr/tour), tolls, price indices
- Future-state value: positioning score, demand density, return-load opportunities

System Shape
- Core: Anytime VRP (LNS + RL repair) with stochastic drive/dwell; compartment packing
- Policy: Multi-objective (service/no-dryouts, empty miles, utilization, margin) via weighted scoring
- Loop: ingest → propose → validate → score → publish → approve/adjust
- Triggers: new/cancelled orders, tank thresholds, traffic/weather/rack events, HOS changes
- Safety: constraint validator; contamination prevention; rollback plan cache

Artifacts
- ProposedSchedule: routes, loads, timing, risks, metrics, diffs
- PlanCache: last-good plans per depot/shift; reopt seeds
- AuditLog: approvals, overrides, reasons, constraint waivers

KPIs
- Dry-out rate, service level, empty miles, utilization, margin, reopt latency, dispatcher touches/plan
