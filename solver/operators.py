from typing import Dict, List
import random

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
    nr[routes.index(r)] = dict(r, stops=rs)
    new['routes'] = nr
    return new

def two_opt(plan: Dict) -> Dict:
    routes = plan.get('routes', [])
    if len(routes) < 1:
        return plan
    r = random.choice(routes)
    rs = r.get('stops', [])
    if len(rs) < 3:
        return plan
    i, k = sorted(random.sample(range(len(rs)), 2))
    new_stops = rs[:i] + list(reversed(rs[i:k])) + rs[k:]
    new = dict(plan)
    nr = list(routes)
    nr[routes.index(r)] = dict(r, stops=new_stops)
    new['routes'] = nr
    return new
