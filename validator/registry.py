from typing import Callable, Dict, List
from dataclasses import dataclass

@dataclass
class Violation:
    name: str
    detail: str

Check = Callable[[dict, dict], List[Violation]]  # (plan, state)->violations

_REGISTRY: Dict[str, Check] = {}

def register(name: str, fn: Check) -> None:
    _REGISTRY[name] = fn

def checks() -> Dict[str, Check]:
    return dict(_REGISTRY)
