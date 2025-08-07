from typing import Dict, Any, List
import random
from .provider import SignalGenerator, register

class TanksGenerator:
    name = "tanks"
    def __init__(self):
        self.cfg = self.default_config()
    def capabilities(self) -> List[str]:
        return ["tanks"]
    def default_config(self) -> Dict[str, Any]:
        return {"n_sites": 50, "low_pct": 0.1, "high_pct": 0.9}
    def configure(self, cfg: Dict[str, Any]) -> None:
        self.cfg.update(cfg)
    def sample(self, t: int) -> Dict[str, Any]:
        out = []
        for i in range(self.cfg["n_sites"]):
            out.append({
                "site_id": f"S{i+1}",
                "product": random.choice(["D","G"]),
                "level_pct": random.uniform(self.cfg["low_pct"], self.cfg["high_pct"]) * 100,
                "burn_rate_per_hour": random.uniform(0.5, 2.0),
                "critical_pct": 10.0,
                "target_pct": 80.0,
            })
        return {"tanks": out}

register(TanksGenerator())
