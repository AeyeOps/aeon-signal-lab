from typing import Protocol, Dict, Any, List, runtime_checkable

@runtime_checkable
class SignalGenerator(Protocol):
    name: str
    def capabilities(self) -> List[str]: ...
    def default_config(self) -> Dict[str, Any]: ...
    def configure(self, cfg: Dict[str, Any]) -> None: ...
    def sample(self, t: int) -> Dict[str, Any]: ...

_REGISTRY: Dict[str, SignalGenerator] = {}
from providers.registry import register as register_provider

def register(gen: SignalGenerator) -> None:
    _REGISTRY[gen.name] = gen

def list_generators() -> List[str]:
    return list(_REGISTRY.keys())

def get(name: str) -> SignalGenerator:
    return _REGISTRY[name]
