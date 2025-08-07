from typing import Any
import yaml
from .registry import register, get
from routing.distance_cache import DistanceCache
from routing.eta_service import ETAServiceClient

# default registrations
register('eta.local_cache', lambda: ETAServiceClient())
register('eta.svc', lambda: ETAServiceClient())
register('distance.local_cache', lambda: DistanceCache())

def load_runtime_config(path: str = 'configs/runtime.yaml') -> dict:
    try:
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}

def get_provider(name: str) -> Any:
    return get(name)
