# ProposedSchedule Schema (Draft v0)

Top-level
- routes: [Route]
- metrics: {service_level, empty_miles, margin, stockout_risk, total}
- version: "v0"

Route
- id: str
- vehicle_id: str | null
- driver_id: str | null
- stops: [Stop]
- load: {product->qty}
- capacity: {product->qty}
- hours_used: float
- driver_hours_remaining: float

Stop
- type: "load" | "deliver"
- site_id or terminal_id: str
- product: str
- quantity: float
- window: [start,end]
- eta: int

Extensibility
- extras: object at any level for forward-compatible fields
