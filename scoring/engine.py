from typing import Dict
import yaml

from .terms import service, empty_miles, margin, stockout, time_slack, distance, dwell

TERMS = {
    "service": service.score,
    "empty_miles": empty_miles.score,
    "margin": margin.score,
    "stockout_risk": stockout.score,
    "time_slack": time_slack.score,
    "distance": distance.score,
    "dwell": dwell.score,
}

def load_objectives(path: str) -> Dict[str, float]:
    with open(path, "r", encoding="utf-8") as f:
        weights = yaml.safe_load(f)
    return weights

def score_plan(plan: dict, state: dict, weights: Dict[str, float]) -> Dict[str, float]:
    raw: Dict[str, float] = {}
    for name, fn in TERMS.items():
        try:
            raw[name] = float(fn(plan, state))
        except Exception:
            raw[name] = 0.0
    total = 0.0
    for k, w in weights.items():
        if k in raw:
            total += w * raw[k]
    raw["total"] = total
    return raw
