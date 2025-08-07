from typing import Dict, List, Any

def _norm_window(w: Any) -> Dict[str, int]:
    if isinstance(w, dict):
        return {'start': int(w.get('start', 0)), 'end': int(w.get('end', 0))}
    if isinstance(w, (list, tuple)) and len(w) == 2:
        return {'start': int(w[0]), 'end': int(w[1])}
    return {'start': 0, 'end': 0}

def _norm_loc(loc: Any) -> Dict[str, float]:
    if not isinstance(loc, dict):
        return {'lat': 0.0, 'lon': 0.0}
    return {'lat': float(loc.get('lat', 0.0)), 'lon': float(loc.get('lon', 0.0))}

def _require_keys(obj: Dict, keys: List[str], ctx: str, errors: List[Dict[str, Any]]):
    missing = [k for k in keys if k not in obj]
    if missing:
        errors.append({"context": ctx, "error": f"missing keys: {','.join(missing)}"})

def _validate_ranges(obj: Dict[str, Any], ranges: Dict[str, tuple], ctx: str, errors: List[Dict[str, Any]]):
    for k, (lo, hi) in ranges.items():
        v = obj.get(k)
        try:
            if v is None or float(v) < lo or float(v) > hi:
                errors.append({"context": ctx, "error": f"{k} out of range [{lo},{hi}]"})
        except Exception:
            errors.append({"context": ctx, "error": f"{k} invalid"})

def to_state(raw: Dict) -> Dict:
    from .plc_mapper import map_order, map_tank, map_vehicle, map_driver, map_terminal
    errors: List[Dict[str, Any]] = []
    tasks: List[Dict[str, Any]] = []
    for t in raw.get('tasks', []):
        mapped = map_order(t) if any(k in t for k in ('AuftragID','OrderID','Produkt','LieferzeitVon','LieferzeitBis')) else t
        tt: Dict[str, Any] = dict(mapped)
        try:
            tt['window'] = _norm_window(mapped.get('window', t.get('window', {})))
            tt['location'] = _norm_loc(mapped.get('location', t.get('location', {})))
            if 'priority' in mapped:
                tt['priority'] = int(mapped.get('priority'))
            _require_keys(tt, ['id','site_id','product','quantity','window','location'], 'task', errors)
            _validate_ranges({'quantity': tt.get('quantity', 0)}, {'quantity': (0, 1e9)}, 'task', errors)
        except Exception as e:
            errors.append({"context": 'task', "error": str(e)})
            continue
        tasks.append(tt)
    tanks = [map_tank(x) for x in raw.get('tanks', [])]
    for tk in tanks:
        _require_keys(tk, ['site_id','product','level_pct','burn_rate_per_hour','critical_pct','target_pct'], 'tank', errors)
        _validate_ranges({'level_pct': tk.get('level_pct', 0)}, {'level_pct': (0, 100)}, 'tank', errors)
        if 'capacity' in tk:
            _validate_ranges({'capacity': tk.get('capacity', 0)}, {'capacity': (0, 1e9)}, 'tank', errors)
    vehicles = [map_vehicle(x) for x in raw.get('vehicles', [])]
    drivers = [map_driver(x) for x in raw.get('drivers', [])]
    terminals = [map_terminal(x) for x in raw.get('terminals', [])]
    depot = _norm_loc(raw.get('depot', {'lat':0.0,'lon':0.0}))
    state = {
        'tasks': tasks,
        'tanks': tanks,
        'vehicles': vehicles,
        'drivers': drivers,
        'terminals': terminals,
        'depot': depot,
        'summary': {
            'tasks': len(tasks),
            'vehicles': len(vehicles),
            'drivers': len(drivers),
            'terminals': len(terminals),
            'errors': errors,
        }
    }
    return state
