from typing import Any, Dict

_CACHE: Dict[str, Any] = {}

def get(key: str) -> Any:
    return _CACHE.get(key)

def put(key: str, value: Any) -> None:
    _CACHE[key] = value
