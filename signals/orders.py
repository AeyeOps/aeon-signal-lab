from typing import Dict, Any, List
import random
from .provider import SignalGenerator, register

class OrdersGenerator:
    name = "orders"
    def __init__(self):
        self.cfg = self.default_config()
    def capabilities(self) -> List[str]:
        return ["orders"]
    def default_config(self) -> Dict[str, Any]:
        return {"rate_per_hour": 10, "products": ["D","G"], "window_minutes": 120}
    def configure(self, cfg: Dict[str, Any]) -> None:
        self.cfg.update(cfg)
    def sample(self, t: int) -> Dict[str, Any]:
        rate = self.cfg["rate_per_hour"]
        n = random.randint(max(0, rate-2), rate+2)
        out = []
        for i in range(n):
            prod = random.choice(self.cfg["products"])
            out.append({
                "id": f"o_{t}_{i}",
                "site_id": f"S{random.randint(1,100)}",
                "product": prod,
                "quantity": random.uniform(3.0, 12.0),
                "window": {"start": t, "end": t + self.cfg["window_minutes"]},
                "location": {"lat": random.uniform(-1,1), "lon": random.uniform(-1,1)},
            })
        return {"orders": out}

register(OrdersGenerator())
