def score(plan: dict, state: dict) -> float:
    total = 0.0
    for r in plan.get('routes', []):
        for s in r.get('stops', []):
            w = s.get('window')
            eta = s.get('eta')
            if w and eta is not None:
                total += float(w[1] - eta)
    return total
