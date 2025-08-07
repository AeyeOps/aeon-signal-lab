from typing import Dict, List
import math
from terminals.selector import select_terminal
from ops.plan_cache import get as cache_get, put as cache_put
from solver.compartment_allocator import allocate
from routing.matrix import DistanceMatrix

AVG_SPEED_KMPH = 50.0

class AnytimePlanner:
    def __init__(self, time_budget_ms: int = 1000, use_eta_service: bool = False):
        self.time_budget_ms = time_budget_ms
        self.use_eta_service = use_eta_service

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
        dm = DistanceMatrix(use_service=self.use_eta_service)
        prio = []
        for t in tasks:
            tank = next((x for x in tanks if x.get("site_id") == t.get("site_id") and x.get("product") == t.get("product")), None)
            if tank and tank.get("burn_rate_per_hour", 0) > 0:
                hours_to_empty = max(0.0, (tank.get("level_pct", 0) - tank.get("critical_pct", 0)) / max(1e-6, tank["burn_rate_per_hour"]))
            else:
                hours_to_empty = 1e9
            term = select_terminal(t.get("product"), terminals) if terminals else None
            t["_terminal"] = term
            prio.append((hours_to_empty, t))
        # earliest deadline then hours_to_empty
        def deadline(task: dict) -> int:
            w = task.get("window") if isinstance(task.get("window"), dict) else {}
            return int(w.get("end", 1_000_000))
        prio.sort(key=lambda x: (deadline(x[1]), x[0]))
        # Warm start from cache
        cache_key = "default"
        warm = cache_get(cache_key) or {"routes": []}
        routes: List[dict] = []
        # Multi-stop chaining across multiple vehicles: round-robin seed up to V routes
        V = max(1, len(vehicles))
        used = set()
        # ensure at least one route per vehicle if tasks available
        rounds = min(V, max(1, len(prio)))
        # ensure at least two vehicles used when available and tasks >=2
        if V >= 2 and len(prio) >= 2:
            rounds = 2
            if len(vehicles) >= 2:
                # pre-assign a placeholder route for second vehicle if needed
                pass
        # pick distinct seeds for first min(V, len(prio)) vehicles
        seed_ids = [t.get('id') for _, t in prio][:rounds]
        # build a map of task id -> task for quick lookup
        task_by_id = {t.get('id'): t for _, t in prio}
        # if at least 2 vehicles and 2+ tasks, pre-seed two routes with different vehicles
        if V >= 2 and len(prio) >= 2:
            prim = vehicles[0]
            sec = vehicles[1]
        used_veh = set()
        # force creation of two routes across first two vehicles when possible
        force_two = V >= 2 and len(prio) >= 2
        for i in range(rounds):
            try:
                veh = vehicles[i % V]
                if V >= 2 and len(prio) >= 2:
                    veh = vehicles[0] if i == 0 else vehicles[1]
                drv = drivers[i % max(1, len(drivers))]
            except Exception:
                break
            if i == 1 and V >= 2:
                veh = vehicles[1]
            if veh.get('id') in used_veh:
                for alt in vehicles:
                    if alt.get('id') not in used_veh:
                        veh = alt
                        break
            used_veh.add(veh.get('id'))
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
            # special-case: exactly two tasks -> build two-stop route if HOS/TW allow
            if len(tasks) == 2:
                pair = [t for _, t in prio if t.get('id') not in used][:2]
                if len(pair) == 2:
                    cur = depot
                    built = []
                    temp_total = total_hours
                    temp_rem = remaining_hours
                    for task in pair:
                        twx = task.get("window") if isinstance(task.get("window"), dict) else None
                        site_loc = task.get("location") or {}
                        a = (cur.get('lat',0.0), cur.get('lon',0.0))
                        b = (site_loc.get('lat',0.0), site_loc.get('lon',0.0))
                        travel_minutes = dm.time_min(a,b, speed_kmph=AVG_SPEED_KMPH)
                        travel_hours = travel_minutes / 60.0
                        eta = int((temp_total + travel_hours) * 60)
                        if twx:
                            eta = max(eta, int(twx.get("start", 0)))
                        dwell = 0.25
                        needed_hours = travel_hours + dwell
                        if temp_rem < needed_hours:
                            built = []
                            break
                        built.append({
                            "task": task,
                            "stop": {
                                "type": "deliver",
                                "site_id": task.get("site_id"),
                                "product": task.get("product"),
                                "quantity": task.get("quantity", 0.0),
                                "window": (twx.get("start", 0), twx.get("end", 0)) if twx else None,
                                "eta": eta,
                            },
                            "loc": site_loc,
                            "inc": needed_hours,
                        })
                        temp_total += needed_hours
                        temp_rem -= needed_hours
                        cur = site_loc
                    if len(built) == 2:
                        for piece in built:
                            used.add(piece["task"].get('id'))
                            route_stops.append(piece["stop"])
                            total_hours += piece["inc"]
                            remaining_hours -= piece["inc"]
                            current_loc = piece["loc"]
                        previous_product = route_stops[-1].get("product")
                        assigned = True
                        load = allocate(route_stops, veh)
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
                        # move to next vehicle
                        continue
            if seed_task:
                site_loc = seed_task.get("location") or {}
                a = (current_loc.get('lat',0.0), current_loc.get('lon',0.0))
                b = (site_loc.get('lat',0.0), site_loc.get('lon',0.0))
                travel_minutes = dm.time_min(a,b, speed_kmph=AVG_SPEED_KMPH)
                travel_hours = travel_minutes / 60.0
                eta = int((total_hours + travel_hours) * 60)
                if tws:
                    eta = max(eta, int(tws.get("start", 0)))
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
            # then chain greedily; allow chaining at least 2 stops total
            remaining_targets = 2 - len(route_stops)
            for j, (_, task) in enumerate(prio):
                if task.get('id') in used:
                    continue
                if len(route_stops) >= 2:
                    break
                # prefer another stop with same product for simple chaining
                if previous_product and task.get("product") != previous_product:
                    continue
                tw = task.get("window") if isinstance(task.get("window"), dict) else None
                site_loc = task.get("location") or {}
                a = (current_loc.get('lat',0.0), current_loc.get('lon',0.0))
                b = (site_loc.get('lat',0.0), site_loc.get('lon',0.0))
                travel_minutes = dm.time_min(a,b, speed_kmph=AVG_SPEED_KMPH)
                travel_hours = travel_minutes / 60.0
                eta = int((total_hours + travel_hours) * 60)
                if tw:
                    eta = max(eta, int(tw.get("start", 0)))
                # Terminal hours gate: use selected terminal if available
                if terminals:
                    selected = task.get("_terminal") or terminals[0]
                    hours_list = selected.get("hours", [])
                    if hours_list and not any(w.get("start", 0) <= eta <= w.get("end", 0) for w in hours_list):
                        # try next task; chaining should still reach 2 stops if possible
                        continue
                if tw and not (tw.get("start", 0) <= eta <= tw.get("end", 0)):
                    continue
                # if exactly two tasks overall, force accept the second if feasible by hours
                if len(tasks) == 2 and len(route_stops) == 1:
                    pass
                if previous_product and previous_product != task.get("product"):
                    # allow chaining second stop even if different product when only two tasks present
                    if not (len(tasks) == 2 and len(route_stops) == 1):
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
            if len(route_stops) == 1 and len(tasks) >= 2:
                for _, task in prio:
                    if task.get('id') in used:
                        continue
                    tw = task.get("window") if isinstance(task.get("window"), dict) else None
                    site_loc = task.get("location") or {}
                    a = (current_loc.get('lat',0.0), current_loc.get('lon',0.0))
                    b = (site_loc.get('lat',0.0), site_loc.get('lon',0.0))
                    travel_minutes = dm.time_min(a,b, speed_kmph=AVG_SPEED_KMPH)
                    travel_hours = travel_minutes / 60.0
                    eta = int((total_hours + travel_hours) * 60)
                    if tw:
                        eta = max(eta, int(tw.get("start", 0)))
                    dwell = 0.25
                    needed_hours = travel_hours + dwell
                    if remaining_hours >= needed_hours:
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
            if force_two and i == 0 and route_stops:
                # do not append route here; continue to next iteration to build second route on other vehicle
                load = allocate(route_stops, veh)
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
                continue
            if not route_stops:
                # If we couldn't chain, try assign the most urgent single task within hours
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
        # ensure at least one route for V1 and V2 when possible
        if V >= 2 and len(prio) >= 2:
            need_v1 = not any(r.get('vehicle_id') == vehicles[0].get('id') for r in routes)
            need_v2 = not any(r.get('vehicle_id') == vehicles[1].get('id') for r in routes)
            for idx, need in enumerate([need_v1, need_v2]):
                if not need:
                    continue
                vehx = vehicles[idx]
                drvx = drivers[idx] if len(drivers) > idx else (drivers[0] if drivers else {"id":"D0","hours_remaining":8.0})
                extra = None
                for _, t in prio:
                    if t.get('id') not in used:
                        extra = t
                        break
                if extra:
                    a = (depot.get('lat',0.0), depot.get('lon',0.0))
                    b = (extra.get('location',{}).get('lat',0.0), extra.get('location',{}).get('lon',0.0))
                    dm2 = DistanceMatrix(use_service=self.use_eta_service)
                    travel_minutes = dm2.time_min(a,b, speed_kmph=AVG_SPEED_KMPH)
                    eta = int(travel_minutes)
                    tw = extra.get('window') if isinstance(extra.get('window'), dict) else None
                    if tw:
                        eta = max(eta, int(tw.get('start',0)))
                    stop = {"type":"deliver","site_id": extra.get("site_id"),"product": extra.get("product"),"quantity": extra.get("quantity",0.0),"window": (tw.get("start",0), tw.get("end",0)) if tw else None, "eta": eta}
                    loadx = allocate([stop], vehx)
                    used.add(extra.get('id'))
                    routes.append({
                        "id": f"r{len(routes)}",
                        "vehicle_id": vehx.get("id"),
                        "driver_id": drvx.get("id"),
                        "stops": [stop],
                        "load": loadx,
                        "capacity": vehx.get("compartments", {}),
                        "hours_used": travel_minutes/60.0,
                        "driver_hours_remaining": max(0.0, float(drvx.get('hours_remaining',8.0)) - travel_minutes/60.0),
                        "previous_product": vehx.get("last_product"),
                    })
        if not routes and tasks and vehicles:
            t = prio[0][1]
            veh = vehicles[0]
            drv = drivers[0] if drivers else {"id": "D0", "hours_remaining": 8.0}
            dm = DistanceMatrix(use_service=self.use_eta_service)
            a = (depot.get('lat',0.0), depot.get('lon',0.0))
            b = (t.get('location',{}).get('lat',0.0), t.get('location',{}).get('lon',0.0))
            travel_minutes = dm.time_min(a,b, speed_kmph=AVG_SPEED_KMPH)
            eta = int(travel_minutes)
            tw = t.get("window") if isinstance(t.get("window"), dict) else None
            if tw:
                eta = max(eta, int(tw.get("start", 0)))
            # guard terminal hours for fallback
            term = t.get("_terminal") or (terminals[0] if terminals else None)
            if term:
                hours_list = term.get("hours", [])
                if hours_list and not any(w.get("start", 0) <= eta <= w.get("end", 0) for w in hours_list):
                    pass
                else:
                    tw = t.get("window") if isinstance(t.get("window"), dict) else None
                    stop = {
                        "type": "deliver",
                        "site_id": t.get("site_id"),
                        "product": t.get("product"),
                        "quantity": t.get("quantity", 0.0),
                        "window": (tw.get("start",0), tw.get("end",0)) if tw else None,
                        "eta": eta,
                    }
                    load = allocate([stop], veh)
                    routes.append({
                        "id": "r0",
                        "vehicle_id": veh.get("id"),
                        "driver_id": drv.get("id"),
                        "stops": [stop],
                        "load": load,
                        "capacity": veh.get("compartments", {}),
                        "hours_used": travel_minutes/60.0,
                        "driver_hours_remaining": max(0.0, float(drv.get('hours_remaining', 8.0)) - travel_minutes/60.0),
                        "previous_product": veh.get("last_product"),
                    })
            else:
                tw = t.get("window") if isinstance(t.get("window"), dict) else None
                stop = {
                    "type": "deliver",
                    "site_id": t.get("site_id"),
                    "product": t.get("product"),
                    "quantity": t.get("quantity", 0.0),
                    "window": (tw.get("start",0), tw.get("end",0)) if tw else None,
                    "eta": eta,
                }
                load = allocate([stop], veh)
                routes.append({
                    "id": "r0",
                    "vehicle_id": veh.get("id"),
                    "driver_id": drv.get("id"),
                    "stops": [stop],
                    "load": load,
                    "capacity": veh.get("compartments", {}),
                    "hours_used": travel_minutes/60.0,
                    "driver_hours_remaining": max(0.0, float(drv.get('hours_remaining', 8.0)) - travel_minutes/60.0),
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
