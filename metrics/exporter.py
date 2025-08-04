from typing import Dict
import json
from pathlib import Path
from .kpis import compute_kpis

def export_to_file(plan: Dict, path: str) -> str:
    payload = {"plan_meta": plan.get("meta", {}), "kpis": compute_kpis(plan)}
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload))
    return str(p)
