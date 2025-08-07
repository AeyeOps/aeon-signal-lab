from __future__ import annotations
from typing import Optional, Tuple, List, Dict, Any
from .base import PLCClient, PLCResult, AckResult, HealthResult
from .plc_shadow_local import PLCShadowLocal

class PLCShadowLocalAdapter(PLCClient):
    def __init__(self, base_path: str):
        self._impl = PLCShadowLocal(base_path)
        self._meta = {"adapter": "shadow_local", "base": base_path}

    def _result(self, items: List[Dict[str, Any]]) -> PLCResult:
        return {"items": items, "next_cursor": None, "meta": self._meta, "errors": []}

    def fetch_orders(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult:
        raw = self._impl._read_json("orders") or self._impl._read_csv("orders")
        return self._result(raw[:limit])

    def fetch_tanks(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult:
        raw = self._impl._read_json("tanks") or self._impl._read_csv("tanks")
        return self._result(raw[:limit])

    def fetch_vehicles(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult:
        raw = self._impl._read_json("vehicles") or self._impl._read_csv("vehicles")
        return self._result(raw[:limit])

    def fetch_terminals(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult:
        raw = self._impl._read_json("terminals") or self._impl._read_csv("terminals")
        return self._result(raw[:limit])

    def ack(self, kind: str, ids: List[str]) -> AckResult:
        return {"ok": True, "acknowledged": list(ids), "errors": []}

    def health(self) -> HealthResult:
        return {"ok": True, "detail": "shadow local ok", "meta": self._meta}
