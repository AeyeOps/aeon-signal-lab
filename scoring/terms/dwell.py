def score(plan: dict, state: dict) -> float:
    return -sum(0.25 for r in plan.get('routes', []) for _ in r.get('stops', []))
