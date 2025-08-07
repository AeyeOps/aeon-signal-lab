# PLC Integration Specification (Port + Adapters)

## Goals
- Integrate with PLC platforms (LogisticsCloud SaaS, legacy/others) via a stable port
- Keep AEON domain clean: map vendor DTOs -> UniversalLogisticsState, validate, and act
- Support read-only shadow, incremental rollout to actions, and future provider swaps

## 1) PLCClient Port (Domain-Facing)
Interface (Python Protocol) to implement by all adapters:
- fetch_orders(since: Optional[str|int], cursor: Optional[tuple], limit: int=1000) -> Result
- fetch_tanks(since, cursor, limit) -> Result
- fetch_vehicles(since, cursor, limit) -> Result
- fetch_terminals(since, cursor, limit) -> Result
- ack(kind: str, ids: list[str]) -> AckResult
- health() -> HealthResult
- Result schema: { items: [DTO], next_cursor: Optional[tuple], meta: {tenant, request_id}, errors: [..] }
- Cursors: (created_at_iso, id) or vendor-native; adapters normalize to tuple
- Auth: ApiKey (+ Token/JWT optional). Tenant scoping required where applicable
- Timeouts/retries: adapter-level with backoff; idempotent semantics

## 2) Adapters (Integration-Facing)
- PLCShadowLocalAdapter
  - Reads JSON/CSV from a base dir; no auth; deterministic
  - Implements PLCClient; file patterns: orders, tanks, vehicles, terminals

- PLCVendorHTTPAdapter
  - Config: base_url, tenant, api_key, token/jwt, timeouts, rate-limit policy
  - Endpoints: LoadData/BuildShift/FetchBuildShift for scheduling; masterdata for entities
  - Pagination: limit, since, cursor via query params; 429 Retry-After respected
  - Headers: {ApiKey, Authorization: Bearer <jwt>} as needed

- PLCGraphQLAdapter (future)
  - Config: graphql_url, queries, variables; uses edges/cursors; auth headers

All adapters return vendor DTOs mapped to AEON DTOs below.

## 3) DTO Mapping -> UniversalLogisticsState
- Orders/Positions -> tasks.Order: id, site_id, product, quantity, window[start,end], location[{lat,lon}], priority
- Customer/Storage -> tanks.Tank: site_id, product, level_pct, burn_rate_per_hour, critical_pct, target_pct, capacity?
- Vehicle/Compartment -> vehicles.Vehicle: id, compartments{product: capacity}, last_product?, home_base?
- LoadingPoint/Terminal -> terminals.Terminal: id, hours[], price?, queue?, inventory?
- Provenance: extras: { vendor: {id, source, timestamps} } where useful
- Normalize via adapters/state_builder.to_state; validate via validator.checks

## 4) Config & Provider Registry
- configs/runtime.yaml
  providers:
    plc: shadow_local | vendor_http | graphql
    eta: local_cache | svc
    distance: local_cache
- providers/registry.py and providers/factory.py
  - register('plc.shadow_local', lambda: PLCShadowLocalAdapter(...))
  - register('plc.vendor_http', lambda: PLCVendorHTTPAdapter(...))
  - get_provider('plc.<mode>') from runtime
  - allow hot-reload via /generators/config or dedicated /providers/reload

## 5) API Surfaces
- POST /plc/load-local {base}: existing; returns state summary
- POST /plc/sync {since?, limit?, cursor?}
  - Resolves active PLC adapter; calls fetch_*; runs state_builder + validator
  - Returns {ok, summary: {counts, errors}, next_cursor}
- Future actions (feature-flagged): /plc/ack, /plc/order/create, /plc/hold

## 6) Observability & Resilience
- Structured logs: {tenant, endpoint, request_id, duration_ms, status, items, next_cursor}
- Redact secrets; no payload dumps by default
- Retries: exponential backoff; respect 429 Retry-After
- Health: adapter.health() checks connectivity/auth; surfaced at /health (extended)

## 7) Contract Tests
- Golden samples for vendor responses -> expected mapped fragments
- Adapter unit tests: auth headers, pagination, cursor propagation, error mapping
- API smoke with TestClient: /plc/sync using shadow_local and mocked HTTP vendor
- Validation tests: malformed inputs produce summary.errors with provenance

## 8) Rollout Plan
- Phase A (read-only shadow): implement PLCClient + ShadowLocal + VendorHTTP skeleton; /plc/sync
- Phase B (hybrid): proxy some PLC services (e.g., compartment allocation) behind provider; stitch results
- Phase C (actions): enable propose/approve/apply; ack/update calls, guarded by feature flags
- Phase D (advanced): real-time SignalR hub subscription; delta-based incremental sync

## 9) Implementation Tasks
- [ ] Define PLCClient Protocol and DTO types (adapters/base.py)
- [ ] Implement PLCShadowLocalAdapter (wrap existing plc_shadow_local.py)
- [ ] Implement PLCVendorHTTPAdapter skeleton with requests + retries
- [ ] Wire provider registry and runtime config selection
- [ ] Add /plc/sync endpoint in ui/app.py
- [ ] Add contract tests under tests/test_plc_port.py
- [ ] Extend state_builder for future attributes (priority, capacity) (done)
- [ ] Document mapping tables in docs/schema-alignment-strategy.md

This spec enables a clean, incrementally extensible PLC integration while preserving AEON’s domain boundaries and testability.