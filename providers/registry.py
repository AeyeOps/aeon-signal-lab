from typing import Dict, Callable, Any

_REGISTRY: Dict[str, Callable[[], Any]] = {}

def register(name: str, factory: Callable[[], Any]) -> None:
    _REGISTRY[name] = factory

def get(name: str) -> Any:
    f = _REGISTRY.get(name)
    if not f:
        raise KeyError(name)
    return f()

def list_providers() -> Dict[str, str]:
    return {k: f.__name__ for k, f in _REGISTRY.items()}
