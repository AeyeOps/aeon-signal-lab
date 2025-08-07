from typing import List, Dict
from .registry import Violation


def check_time_windows(plan: Dict, state: Dict) -> List[Violation]:
    v: List[Violation] = []
    for r in plan.get("routes", []):
        # support both single-stop and multi-stop
        if r.get("stops"):
            for s in r["stops"]:
                tw = s.get("window")
                eta = s.get("eta")
                if tw and eta is not None and not (tw[0] <= eta <= tw[1]):
                    v.append(Violation(name="time_window", detail=f"route {r.get('id')} stop eta {eta} outside {tw}"))
        else:
            tw = r.get("window")
            eta = r.get("eta")
            if tw and eta is not None and not (tw[0] <= eta <= tw[1]):
                v.append(Violation(name="time_window", detail=f"route {r.get('id')} eta {eta} outside {tw}"))
    return v


def check_hos(plan: Dict, state: Dict) -> List[Violation]:
    v: List[Violation] = []
    max_shift = float(state.get('constraints', {}).get('max_shift_hours', 14.0))
    for r in plan.get("routes", []):
        hrs = float(r.get("hours_used", 0.0))
        rem = float(r.get("driver_hours_remaining", 24.0))
        if hrs > rem or hrs > max_shift:
            v.append(Violation(name="hos", detail=f"route {r.get('id')} uses {hrs}h; rem {rem}h; max {max_shift}h"))
    return v


def check_capacity(plan: Dict, state: Dict) -> List[Violation]:
    v: List[Violation] = []
    for r in plan.get("routes", []):
        cap = r.get("capacity", {})
        load = r.get("load", {})
        for prod, qty in load.items():
            if qty > cap.get(prod, 0.0) + 1e-6:
                v.append(Violation(name="capacity", detail=f"route {r.get('id')} {prod} {qty}>{cap.get(prod,0.0)}"))
        # per-stop quantity should not exceed product capacity
        for s in r.get('stops', []):
            p = s.get('product')
            q = float(s.get('quantity', 0.0))
            if p in cap and q > cap.get(p, 0.0) + 1e-6:
                v.append(Violation(name="capacity", detail=f"route {r.get('id')} stop exceeds compartment cap for {p}"))
    return v


def check_compatibility(plan: Dict, state: Dict) -> List[Violation]:
    v: List[Violation] = []
    cleaning_time = float(state.get('constraints', {}).get('cleaning_time_minutes', 0.0))
    for r in plan.get("routes", []):
        prev = r.get("previous_product")
        last_eta = None
        for s in r.get("stops", []):
            prod = s.get("product")
            eta = s.get("eta", 0)
            if prev and prev != prod:
                if last_eta is not None and (eta - last_eta) < cleaning_time:
                    v.append(Violation(name="contamination", detail=f"route {r.get('id')} {prev}-> {prod} without cleaning time"))
            prev = prod
            last_eta = eta
    return v
