from typing import Dict, List

def terminal_score(t: Dict) -> float:
    price = float(t.get('price', 0.0))
    queue = float(t.get('queue', 0.0))
    service = float(t.get('service_level', 1.0))
    return price + 0.5 * queue - 0.2 * service

def select_terminal(product: str, terminals: List[Dict]) -> Dict | None:
    candidates = [t for t in terminals if product in t.get('inventory', {product: True})]
    if not candidates and terminals:
        return min(terminals, key=terminal_score)
    return min(candidates, key=terminal_score) if candidates else None
