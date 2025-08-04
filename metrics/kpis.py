from typing import Dict

def compute_kpis(plan: Dict) -> Dict:
    routes = plan.get('routes', [])
    stops = sum(len(r.get('stops', [])) for r in routes)
    return {
        'routes': len(routes),
        'stops': stops,
        'service_level': plan.get('service_level', 0.0),
    }
