from typing import Dict

TRIGGERS = {}

def register(name: str):
    def _wrap(fn):
        TRIGGERS[name] = fn
        return fn
    return _wrap

def evaluate(state: Dict) -> Dict[str, bool]:
    results = {}
    for name, fn in TRIGGERS.items():
        try:
            results[name] = bool(fn(state))
        except Exception:
            results[name] = False
    return results
