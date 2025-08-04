from typing import Dict, Any

class Signal:
    def sample(self, t: int) -> Dict[str, Any]:
        raise NotImplementedError

class PoissonDemand(Signal):
    def __init__(self, lam: float = 2.0, seed: int = 0):
        import numpy as np
        self.rng = np.random.default_rng(seed)
        self.lam = lam

    def sample(self, t: int) -> Dict[str, Any]:
        k = int(self.rng.poisson(self.lam))
        return {"orders": k}
