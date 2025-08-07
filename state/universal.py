from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List

SCHEMA_VERSION = "v0"

@dataclass
class TimeWindow:
    start: int  # epoch minutes
    end: int

@dataclass
class Location:
    lat: float
    lon: float

@dataclass
class Vehicle:
    id: str
    home_base: Location
    compartments: Dict[str, float]  # product -> capacity
    current_load: Dict[str, float] = field(default_factory=dict)
    last_product: str | None = None
    max_payload_kg: float | None = None
    hose_count: int | None = None
    discharge_lpm: float | None = None
    axle_limit_kg: float | None = None

@dataclass
class Driver:
    id: str
    hours_remaining: float  # driving hours remaining
    shift_start: int
    shift_end: int
    home_base: Location

@dataclass
class Terminal:
    id: str
    location: Location
    hours: List[TimeWindow]
    product_inventory: Dict[str, float]
    price_index: float | None = None
    queue_length_est: float = 0.0

@dataclass
class Tank:
    site_id: str
    product: str
    level_pct: float
    burn_rate_per_hour: float
    critical_pct: float
    target_pct: float

@dataclass
class Task:
    id: str
    site_id: str
    product: str
    quantity: float
    window: TimeWindow | Dict[str, int]
    priority: float = 0.0
    hard_window: bool = True

@dataclass
class StochasticModels:
    drive_time_factor: float = 1.0
    dwell_minutes_mean: float = 20.0

@dataclass
class UniversalLogisticsState:
    version: str = SCHEMA_VERSION
    vehicles: List[Vehicle] = field(default_factory=list)
    drivers: List[Driver] = field(default_factory=list)
    terminals: List[Terminal] = field(default_factory=list)
    tasks: List[Task] = field(default_factory=list)
    tanks: List[Tank] = field(default_factory=list)
    stochastic: StochasticModels = field(default_factory=StochasticModels)
    extras: Dict[str, Any] = field(default_factory=dict)
