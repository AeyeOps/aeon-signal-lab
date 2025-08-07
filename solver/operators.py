from typing import Dict, List, Tuple
import random

def _route_cost(route: Dict) -> float:
    # simple proxy: number of stops and hours used
    return len(route.get('stops', [])) - 0.1 * float(route.get('hours_used', 0.0))

def _plan_cost(plan: Dict) -> float:
    return sum(_route_cost(r) for r in plan.get('routes', []))

def relocate(plan: Dict) -> Dict:
    routes = plan.get('routes', [])
    if len(routes) < 1:
        return plan
    r = random.choice(routes)
    if len(r.get('stops', [])) < 2:
        return plan
    i = random.randrange(len(r['stops']))
    j = random.randrange(len(r['stops']))
    if i == j:
        return plan
    new = dict(plan)
    nr = list(routes)
    rs = list(r['stops'])
    rs.insert(j, rs.pop(i))
    cand = dict(r, stops=rs)
    # accept only if cost improves
    if _route_cost(cand) >= _route_cost(r):
        nr[routes.index(r)] = cand
        new['routes'] = nr
        return new
    return plan

def two_opt(plan: Dict) -> Dict:
    routes = plan.get('routes', [])
    if len(routes) < 1:
        return plan
    r = random.choice(routes)
    rs = r.get('stops', [])
    if len(rs) < 3:
        return plan
    i, k = sorted(random.sample(range(1, len(rs)), 2))
    new_stops = rs[:i] + list(reversed(rs[i:k])) + rs[k:]
    cand = dict(r, stops=new_stops)
    if _route_cost(cand) >= _route_cost(r):
        new = dict(plan)
        nr = list(routes)
        nr[routes.index(r)] = cand
        new['routes'] = nr
        return new
    return plan

def swap(plan: Dict) -> Dict:
    routes = plan.get('routes', [])
    if len(routes) < 1:
        return plan
    r = random.choice(routes)
    rs = r.get('stops', [])
    if len(rs) < 2:
        return plan
    i, k = sorted(random.sample(range(len(rs)), 2))
    rs2 = list(rs)
    rs2[i], rs2[k] = rs2[k], rs2[i]
    cand = dict(r, stops=rs2)
    if _route_cost(cand) >= _route_cost(r):
        new = dict(plan)
        nr = list(routes)
        nr[routes.index(r)] = cand
        new['routes'] = nr
        return new
    return plan
