from typing import List, Dict
import math

_DEF_SPEED = 50.0

def _dist(a: Dict, b: Dict) -> float:
    lat1,lon1=a.get('lat',0.0),a.get('lon',0.0)
    lat2,lon2=b.get('lat',0.0),b.get('lon',0.0)
    return math.hypot(lat2-lat1, lon2-lon1)

def greedy_tsp(points: List[Dict], start: Dict, max_hours: float = 24.0) -> List[Dict]:
    if not points:
        return []
    unvisited = points[:]
    current = start
    route: List[Dict] = []
    hours = 0.0
    while unvisited and hours <= max_hours:
        nxt = min(unvisited, key=lambda p: _dist(current, p))
        travel_hours = _dist(current, nxt) / _DEF_SPEED
        if hours + travel_hours > max_hours:
            break
        route.append({**nxt, "travel_hours": travel_hours})
        hours += travel_hours
        unvisited.remove(nxt)
        current = nxt
    return route
