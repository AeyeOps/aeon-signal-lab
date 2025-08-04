from typing import Dict

class CompatibilityMatrix:
    def __init__(self, rules: Dict[str, Dict[str, bool]] | None = None):
        self.rules = rules or {}

    def compatible(self, prev_product: str, next_product: str) -> bool:
        if prev_product == next_product:
            return True
        return bool(self.rules.get(prev_product, {}).get(next_product, False))
