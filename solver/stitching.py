from typing import Dict, List

def stitch(shard_plans: List[Dict]) -> Dict:
    routes: List[Dict] = []
    for p in shard_plans:
        routes.extend(p.get('routes', []))
    return {"routes": routes}
