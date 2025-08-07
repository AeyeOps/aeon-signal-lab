from typing import Dict, List

def cross_shard_boundary_swap(plan: Dict, state: Dict) -> Dict:
    routes: List[Dict] = plan.get('routes', [])
    if len(routes) < 2:
        return plan
    # swap boundary stops between first two routes as a heuristic
    r1, r2 = routes[0], routes[1]
    if not r1.get('stops') or not r2.get('stops'):
        return plan
    s1 = r1['stops'][-1]
    s2 = r2['stops'][0]
    r1n = dict(r1, stops=r1['stops'][:-1] + [s2])
    r2n = dict(r2, stops=[s1] + r2['stops'][1:])
    return dict(plan, routes=[r1n, r2n] + routes[2:])
