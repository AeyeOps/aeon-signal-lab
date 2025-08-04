from typing import List, Dict
from .registry import Violation

def check_breaks(plan: Dict, state: Dict) -> List[Violation]:
    v: List[Violation] = []
    for r in plan.get('routes', []):
        hrs = float(r.get('hours_used', 0.0))
        if hrs > 8.0:
            v.append(Violation(name='hos_break', detail=f"route {r.get('id')} exceeds 8h without break"))
        if hrs > 11.0:
            v.append(Violation(name='hos_drive_limit', detail=f"route {r.get('id')} exceeds 11h driving limit"))
    return v

def check_site_hours(plan: Dict, state: Dict) -> List[Violation]:
    v: List[Violation] = []
    site_hours = {t.get('id'): t.get('hours', []) for t in state.get('terminals', [])}
    customer_hours = state.get('site_hours', {})
    for r in plan.get('routes', []):
        for s in r.get('stops', []):
            sid = s.get('terminal_id') or s.get('site_id')
            tws = site_hours.get(sid, []) or customer_hours.get(sid, [])
            if tws:
                ok = any(w.get('start',0) <= s.get('eta',0) <= w.get('end',0) for w in tws)
                if not ok:
                    v.append(Violation(name='site_hours', detail=f"stop at {sid} outside hours"))
    return v
