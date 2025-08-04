def score(plan: dict, state: dict) -> float:
    return -sum(s.get('km', 0.0) for r in plan.get('routes', []) for s in r.get('stops', []))
