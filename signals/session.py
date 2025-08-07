import time
from typing import Dict, Any
from .manager import GeneratorManager

class SyntheticSession:
    def __init__(self, manager: GeneratorManager, steps: int = 10, cadence_seconds: float = 0.0):
        self.manager = manager
        self.steps = steps
        self.cadence_seconds = cadence_seconds
    def run(self) -> Dict[str, Any]:
        out = []
        for s in range(self.steps):
            patch = self.manager.tick(s)
            out.append(patch)
            if self.cadence_seconds:
                time.sleep(self.cadence_seconds)
        return {"patches": out}
