from typing import Dict, Optional

_CACHE: Dict[str, Dict] = {}

def put(key: str, plan: Dict) -> None:
    _CACHE[key] = plan

def get(key: str) -> Optional[Dict]:
    return _CACHE.get(key)
