def score(plan: dict, state: dict) -> float:
    return float(plan.get("service_level", 0.0))
