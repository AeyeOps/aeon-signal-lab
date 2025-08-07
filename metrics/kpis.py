from typing import Dict

def compute_kpis(plan: Dict) -> Dict:
    routes = plan.get('routes', [])
    stops = sum(len(r.get('stops', [])) for r in routes)
    hours = sum(float(r.get('hours_used', 0.0)) for r in routes)
    cap_used = sum(sum(s.get('quantity', 0.0) for s in r.get('stops', [])) for r in routes)
    empty_miles = float(plan.get('empty_miles', 0.0))
    margin = float(plan.get('margin', 0.0))
    return {
        'routes': len(routes),
        'stops': stops,
        'hours_used': hours,
        'throughput_qty': cap_used,
        'empty_miles': empty_miles,
        'margin': margin,
        'service_level': plan.get('service_level', 0.0),
    }
