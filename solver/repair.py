from typing import Dict, List

def simple_repair(plan: Dict, state: Dict) -> Dict:
    vehicles = state.get('vehicles', [])
    if not vehicles:
        return plan
    nr = []
    for i, r in enumerate(plan.get('routes', [])):
        v = vehicles[i % len(vehicles)]
        nr.append(dict(r, vehicle_id=v.get('id')))
    return dict(plan, routes=nr)

def boundary_swap(plan: Dict, state: Dict) -> Dict:
    routes: List[Dict] = plan.get('routes', [])
    if len(routes) < 2:
        return plan
    r1, r2 = routes[0], routes[1]
    if not r1.get('stops') or not r2.get('stops'):
        return plan
    s1 = r1['stops'][-1]
    s2 = r2['stops'][0]
    nr1 = list(r1['stops']); nr2 = list(r2['stops'])
    nr1[-1], nr2[0] = s2, s1
    new = dict(plan)
    new['routes'] = [dict(r1, stops=nr1), dict(r2, stops=nr2)] + routes[2:]
    return new
