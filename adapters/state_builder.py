from typing import Dict, List

def _norm_window(w):
    if isinstance(w, dict):
        return {'start': int(w.get('start', 0)), 'end': int(w.get('end', 0))}
    if isinstance(w, (list, tuple)) and len(w) == 2:
        return {'start': int(w[0]), 'end': int(w[1])}
    return {'start': 0, 'end': 0}

def _norm_loc(loc):
    if not isinstance(loc, dict):
        return {'lat': 0.0, 'lon': 0.0}
    return {'lat': float(loc.get('lat', 0.0)), 'lon': float(loc.get('lon', 0.0))}

def to_state(raw: Dict) -> Dict:
    from .plc_mapper import map_order, map_tank, map_vehicle, map_driver, map_terminal
    errors = []
    tasks = []
    for t in raw.get('tasks', []):
        mapped = map_order(t) if any(k in t for k in ('AuftragID','OrderID','Produkt','LieferzeitVon','LieferzeitBis')) else t
        tt = dict(mapped)
        try:
            tt['window'] = _norm_window(mapped.get('window', t.get('window', {})))
            tt['location'] = _norm_loc(mapped.get('location', t.get('location', {})))
        except Exception as e:
            errors.append({"task": mapped.get('id'), "error": str(e)})
            continue
        tasks.append(tt)
    state = {
        'tasks': tasks,
        'tanks': [map_tank(x) for x in raw.get('tanks', [])],
        'vehicles': [map_vehicle(x) for x in raw.get('vehicles', [])],
        'drivers': [map_driver(x) for x in raw.get('drivers', [])],
        'terminals': [map_terminal(x) for x in raw.get('terminals', [])],
        'depot': _norm_loc(raw.get('depot', {'lat':0.0,'lon':0.0})),
        'summary': {
            'tasks': len(tasks),
            'vehicles': len(raw.get('vehicles', [])),
            'drivers': len(raw.get('drivers', [])),
            'terminals': len(raw.get('terminals', [])),
            'errors': errors,
        }
    }
    return state
