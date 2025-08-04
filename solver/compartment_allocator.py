from typing import Dict, List
from collections import defaultdict

def allocate(loads: List[Dict], vehicle: Dict) -> Dict[str, float]:
    cap = dict(vehicle.get("compartments", {}))
    assigned = defaultdict(float)
    for ld in loads:
        prod = ld.get("product")
        qty = float(ld.get("quantity", 0.0))
        avail = cap.get(prod, 0.0)
        take = min(qty, avail)
        if take > 0:
            assigned[prod] += take
            cap[prod] = max(0.0, avail - take)
    return dict(assigned)
