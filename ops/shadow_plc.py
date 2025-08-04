from typing import Dict
from metrics.kpis import compute_kpis

class PLCShadowAdapter:
    def __init__(self):
        self.enabled = True

    def fetch_jobs(self) -> Dict:
        return {"routes": [], "legacy_kpis": {}}

    def submit_draft_plan(self, plan: Dict) -> None:
        pass

    def diff(self, legacy: Dict, plan: Dict) -> Dict:
        legacy_kpis = legacy.get("legacy_kpis", {}) or {"routes": 0, "stops": 0, "service_level": 0.0}
        plan_kpis = compute_kpis(plan)
        return {
            "legacy": legacy_kpis,
            "candidate": plan_kpis,
            "delta": {
                "routes": plan_kpis.get("routes",0) - legacy_kpis.get("routes",0),
                "stops": plan_kpis.get("stops",0) - legacy_kpis.get("stops",0),
                "service_level": plan_kpis.get("service_level",0.0) - legacy_kpis.get("service_level",0.0),
            },
        }
