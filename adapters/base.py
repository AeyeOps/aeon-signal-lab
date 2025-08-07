from typing import Protocol, Dict, List, Any, runtime_checkable

@runtime_checkable
class Adapter(Protocol):
    def fetch(self) -> Dict[str, List[Dict[str, Any]]]: ...

class ValidationError(Exception):
    pass
