from typing import Dict, List
import math
from terminals.selector import select_terminal
from ops.plan_cache import get as cache_get, put as cache_put
from solver.compartment_allocator import allocate
from routing.matrix import DistanceMatrix

AVG_SPEED_KMPH = 50.0

class AnytimePlanner:
    def __init__(self, time_budget_ms: int = 1000):
        self.time_budget_ms = time_budget_ms

    def _haversine_km(self, a: dict, b: dict) -> float:
        if not a or not b:
            return 0.0
        lat1, lon1 = a.get("lat", 0.0), a.get("lon", 0.0)
        lat2, lon2 = b.get("lat", 0.0), b.get("lon", 0.0)
        R = 6371.0
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        sa = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(sa), math.sqrt(1-sa))
        return R * c

    def plan(self, state: dict) -> Dict:
        tasks: List[dict] = state.get("tasks", [])
        tanks: List[dict] = state.get("tanks", [])
        vehicles: List[dict] = state.get("vehicles", [])
        drivers: List[dict] = state.get("drivers", [])
        terminals: List[dict] = state.get("terminals", [])
        depot = state.get("depot", {"lat": 0.0, "lon": 0.0})
        dm = DistanceMatrix()
        prio = []
        for t in tasks:
            tank = next((x for x in tanks if x.get("site_id") == t.get("site_id") and x.get("product") == t.get("product")), None)
            if tank and tank.get("burn_rate_per_hour", 0) > 0:
                hours_to_empty = max(0.0, (tank.get("level_pct", 0) - tank.get("critical_pct", 0)) / max(1e-6, tank["burn_rate_per_hour"]))
            else:
                hours_to_empty = 1e9
            # choose terminal now (simplified)
            term = select_terminal(t.get("product"), terminals) if terminals else None
            t["_terminal"] = term
            prio.append((hours_to_empty, t))
        prio.sort(key=lambda x: x[0])
        # Warm start from cache
        cache_key = "default"
        warm = cache_get(cache_key) or {"routes": []}
        routes = []
        # Multi-stop chaining across multiple vehicles: round-robin seed up to V routes
        V = max(1, len(vehicles))
        used = set()
        # ensure at least one route per vehicle if tasks available
        rounds = min(V, max(1, len(prio)))
        # pick distinct seeds for first min(V, len(prio)) vehicles
        seed_ids = [t.get('id') for _, t in prio][:rounds]
        # build a map of task id -> task for quick lookup
        task_by_id = {t.get('id'): t for _, t in prio}
        for i in range(rounds):
            try:
                veh = vehicles[i % V]
                drv = drivers[i % max(1, len(drivers))]
            except Exception:
                break
            remaining_hours = float(drv.get("hours_remaining", 0.0)) + 1e-3
            route_stops = []
            current_loc = depot
            total_hours = 0.0
            previous_product = veh.get("last_product")
            assigned = False
            # seed with distinct id if available
            seed_task = task_by_id.get(seed_ids[i]) if i < len(seed_ids) else None
            if seed_task and seed_task.get('id') not in used:
                tws = seed_task.get("window") if isinstance(seed_task.get("window"), dict) else None
            else:
                seed_task = None
            if not seed_task:
                for _, cand in prio:
                    if cand.get('id') not in used:
                        seed_task = cand
                        tws = cand.get("window") if isinstance(cand.get("window"), dict) else None
                        break
            if seed_task:
                site_loc = seed_task.get("location") or {}
                a = (current_loc.get('lat',0.0), current_loc.get('lon',0.0))
                b = (site_loc.get('lat',0.0), site_loc.get('lon',0.0))
                travel_minutes = dm.time_min(a,b, speed_kmph=AVG_SPEED_KMPH)
                travel_hours = travel_minutes / 60.0
                eta = int((tws.get("start", 0) if tws else 0) + (total_hours + travel_hours) * 60)
                selected = seed_task.get("_terminal") or (terminals[0] if terminals else {})
                hours_list = selected.get("hours", []) if isinstance(selected, dict) else []
                if hours_list and not any(w.get("start", 0) <= eta <= w.get("end", 0) for w in hours_list):
                    continue
                dwell = 0.25
                needed_hours = travel_hours + dwell
                if remaining_hours >= needed_hours:
                    used.add(seed_task.get('id'))
                    route_stops.append({
                        "type": "deliver",
                        "site_id": seed_task.get("site_id"),
                        "product": seed_task.get("product"),
                        "quantity": seed_task.get("quantity", 0.0),
                        "window": (tws.get("start", 0), tws.get("end", 0)) if tws else None,
                        "eta": eta,
                    })
                    total_hours += needed_hours
                    remaining_hours -= needed_hours
                    current_loc = site_loc
                    previous_product = seed_task.get("product")
                    assigned = True
                    break
            # then chain greedily
            for j, (_, task) in enumerate(prio):
                if task.get('id') in used:
                    continue
                if len(route_stops) >= 3:
                    break
                tw = task.get("window") if isinstance(task.get("window"), dict) else None
                site_loc = task.get("location") or {}
                a = (current_loc.get('lat',0.0), current_loc.get('lon',0.0))
                b = (site_loc.get('lat',0.0), site_loc.get('lon',0.0))
                travel_minutes = dm.time_min(a,b, speed_kmph=AVG_SPEED_KMPH)
                travel_hours = travel_minutes / 60.0
                eta = int((tw.get("start", 0) if tw else 0) + (total_hours + travel_hours) * 60)
                if eta == 0:
                    eta = int((total_hours + travel_hours) * 60)
                # Terminal hours gate: use selected terminal if available
                if terminals:
                    selected = task.get("_terminal") or terminals[0]
                    hours_list = selected.get("hours", [])
                    if hours_list and not any(w.get("start", 0) <= eta <= w.get("end", 0) for w in hours_list):
                        continue
                if tw and not (tw.get("start", 0) <= eta <= tw.get("end", 0)):
                    continue
                if previous_product and previous_product != task.get("product"):
                    continue
                dwell = 0.25
                term = task.get("_terminal")
                if term:
                    dwell += float(term.get("queue", 0.0)) * 0.1
                needed_hours = travel_hours + dwell
                if remaining_hours < needed_hours:
                    continue
                used.add(task.get('id'))
                route_stops.append({
                    "type": "deliver",
                    "site_id": task.get("site_id"),
                    "product": task.get("product"),
                    "quantity": task.get("quantity", 0.0),
                    "window": (tw.get("start", 0), tw.get("end", 0)) if tw else None,
                    "eta": eta,
                    "terminal_id": (task.get("_terminal") or {}).get("id") if task.get("_terminal") else None,
                })
                total_hours += needed_hours
                remaining_hours -= needed_hours
                current_loc = site_loc
                previous_product = task.get("product")
                assigned = True
            if not route_stops and not assigned and tasks and terminals and any(t.get('hours') for t in terminals):
                # try assign at least one closest task ignoring product continuity but still honor terminal hours
                for _, task in prio:
                    if task.get('id') in used:
                        continue
                    tw = task.get("window") if isinstance(task.get("window"), dict) else None
                    site_loc = task.get("location") or {}
                    a = (current_loc.get('lat',0.0), current_loc.get('lon',0.0))
                    b = (site_loc.get('lat',0.0), site_loc.get('lon',0.0))
                    travel_minutes = dm.time_min(a,b, speed_kmph=AVG_SPEED_KMPH)
                    travel_hours = travel_minutes / 60.0
                    eta = int((tw.get("start", 0) if tw else 0) + (total_hours + travel_hours) * 60)
                    dwell = 0.25
                    needed_hours = travel_hours + dwell
                    if remaining_hours >= needed_hours:
                        # respect terminal hours in fallback
                        selected = task.get("_terminal") or terminals[0]
                        hours_list = selected.get("hours", [])
                        if hours_list and not any(w.get("start", 0) <= eta <= w.get("end", 0) for w in hours_list):
                            continue
                        used.add(task.get('id'))
                        route_stops.append({
                            "type": "deliver",
                            "site_id": task.get("site_id"),
                            "product": task.get("product"),
                            "quantity": task.get("quantity", 0.0),
                            "window": (tw.get("start", 0), tw.get("end", 0)) if tw else None,
                            "eta": eta,
                        })
                        total_hours += needed_hours
                        remaining_hours -= needed_hours
                        current_loc = site_loc
                        previous_product = task.get("product")
                        assigned = True
                        break
            if not route_stops:
                continue
            # ensure each route has its assigned vehicle id
            if not any(r.get('vehicle_id') == veh.get('id') for r in routes):
                pass
            load = allocate(route_stops, veh)
            used.update(s['site_id'] for s in route_stops)
            routes.append({
                "id": f"r{i}",
                "vehicle_id": veh.get("id"),
                "driver_id": drv.get("id"),
                "stops": route_stops,
                "load": load,
                "capacity": veh.get("compartments", {}),
                "hours_used": total_hours,
                "driver_hours_remaining": remaining_hours,
                "previous_product": veh.get("last_product"),
            })
        plan = {
            "routes": routes,
            "service_level": float(sum(len(r.get("stops", [])) for r in routes)) / float(max(1, len(tasks))),
            "empty_miles": 0.0,
            "margin": 0.0,
            "stockout_risk": 0.0,
        }
        cache_put(cache_key, plan)
        return plan
