def score(plan: dict, state: dict) -> float:
    return -float(plan.get("empty_miles", 0.0))
