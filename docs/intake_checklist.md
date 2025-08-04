# Intake Checklist: Fuel Logistics Virtual Scheduler

Data/Signals
- Tanks/VMI: current level, capacity, burn rate, target/critical, days-to-empty, stockout cost
- Orders: products, quantities, locations, hard/soft windows, penalties, priority/tier
- Vehicles: per-compartment capacities, current contents, cleaning state, equipment capabilities
- Drivers: HOS remaining, shift bounds, home base, certifications
- Terminals/Racks: inventory by product, queue lengths, outages, dwell distributions
- Network: depots, preferred/restricted routes, distance/drive-time matrices
- Traffic/Weather: live + forecast speeds/alerts, road surface risks
- Economics: revenue/margin, costs (km/hr/tour), tolls

Ops/Process
- Reopt triggers and cadence; SLA for reopt latency
- Approval workflow and roles; override reasons taxonomy
- Shadow mode setup vs legacy; comparison metrics and thresholds
- Plan cache/rollback policies; audit retention

Security/Quality
- Secrets handling; PII minimization; logging redaction
- Data freshness targets per feed; backfill strategy
- Calibration harness for stochastic models; seed control
- Test scenarios coverage: dry-outs, storms, outages, peaks
