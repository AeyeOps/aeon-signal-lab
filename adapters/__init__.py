from typing import Any, Dict

class Adapter:
    def fetch(self) -> Dict[str, Any]:
        raise NotImplementedError

class OrdersAdapter(Adapter):
    pass

class TanksAdapter(Adapter):
    pass

class VehiclesAdapter(Adapter):
    pass

class DriversAdapter(Adapter):
    pass

class TerminalsAdapter(Adapter):
    pass
