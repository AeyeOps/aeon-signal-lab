from typing import Dict

class PLCShadow:
    def fetch(self) -> Dict:
        return {"tasks": [], "tanks": [], "vehicles": [], "drivers": [], "terminals": []}

    def to_state(self, raw: Dict) -> Dict:
        return raw
