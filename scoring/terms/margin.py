def score(plan: dict, state: dict) -> float:
    return float(plan.get("margin", 0.0))
