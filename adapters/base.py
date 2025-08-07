from __future__ import annotations
from typing import Protocol, Dict, List, Any, Optional, Tuple, runtime_checkable, TypedDict

@runtime_checkable
class Adapter(Protocol):
    def fetch(self) -> Dict[str, List[Dict[str, Any]]]: ...

class ValidationError(Exception):
    pass

class PLCResult(TypedDict, total=False):
    items: List[Dict[str, Any]]
    next_cursor: Optional[Tuple[str, str]]
    meta: Dict[str, Any]
    errors: List[Dict[str, Any]]

class AckResult(TypedDict, total=False):
    ok: bool
    acknowledged: List[str]
    errors: List[Dict[str, Any]]

class HealthResult(TypedDict, total=False):
    ok: bool
    detail: str
    meta: Dict[str, Any]

class PLCClient(Protocol):
    def fetch_orders(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult: ...
    def fetch_tanks(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult: ...
    def fetch_vehicles(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult: ...
    def fetch_terminals(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult: ...
    def ack(self, kind: str, ids: List[str]) -> AckResult: ...
    def health(self) -> HealthResult: ...
