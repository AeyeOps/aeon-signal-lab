def score(plan: dict, state: dict) -> float:
    return -float(plan.get("stockout_risk", 0.0))
