from typing import Dict, Any
from .provider import get, list_generators

CONFIG: Dict[str, Any] = {}

def default_config() -> Dict[str, Any]:
    cfg: Dict[str, Any] = {}
    for name in list_generators():
        cfg[name] = get(name).default_config()
    return cfg

def configure_all(cfg: Dict[str, Any]) -> None:
    for name, conf in cfg.items():
        if name in list_generators():
            get(name).configure(conf)
