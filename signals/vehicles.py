from typing import Dict, Any, List
import random
from .provider import SignalGenerator, register

class VehiclesGenerator:
    name = "vehicles"
    def __init__(self):
        self.cfg = self.default_config()
    def capabilities(self) -> List[str]:
        return ["vehicles","drivers"]
    def default_config(self) -> Dict[str, Any]:
        return {"n_vehicles": 10}
    def configure(self, cfg: Dict[str, Any]) -> None:
        self.cfg.update(cfg)
    def sample(self, t: int) -> Dict[str, Any]:
        veh = []
        drv = []
        for i in range(self.cfg["n_vehicles"]):
            veh.append({"id": f"V{i+1}", "compartments": {"D": 12000}})
            drv.append({"id": f"DR{i+1}", "hours_remaining": 8.0})
        return {"vehicles": veh, "drivers": drv}

register(VehiclesGenerator())
