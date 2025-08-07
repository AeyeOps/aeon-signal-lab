from __future__ import annotations
from typing import Optional, Tuple, List, Dict, Any
import os
import time
import json
import urllib.parse
import urllib.request
from .base import PLCClient, PLCResult, AckResult, HealthResult

class PLCVendorHTTPAdapter(PLCClient):
    def __init__(self, base_url: str, api_key: str | None = None, token: str | None = None, tenant: str | None = None, timeout: float = 10.0):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key or os.environ.get('PLC_API_KEY', '')
        self.token = token or os.environ.get('PLC_TOKEN', '')
        self.tenant = tenant or os.environ.get('PLC_TENANT', '')
        self.timeout = timeout

    def _headers(self) -> Dict[str, str]:
        h = { 'Accept': 'application/json' }
        if self.api_key:
            h['ApiKey'] = self.api_key
        if self.token:
            h['Authorization'] = f'Bearer {self.token}'
        if self.tenant:
            h['X-Tenant'] = self.tenant
        return h

    def _get(self, path: str, params: Dict[str, Any] | None = None) -> Dict[str, Any]:
        qs = urllib.parse.urlencode(params or {})
        url = f"{self.base_url}{path}{'?' + qs if qs else ''}"
        req = urllib.request.Request(url, headers=self._headers(), method='GET')
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = resp.read().decode('utf-8')
            return json.loads(data) if data else {}

    def _result(self, items: List[Dict[str, Any]], next_cursor: Tuple[str, str] | None = None, errors: List[Dict[str, Any]] | None = None) -> PLCResult:
        return { 'items': items, 'next_cursor': next_cursor, 'meta': { 'adapter': 'vendor_http', 'base_url': self.base_url, 'tenant': self.tenant }, 'errors': errors or [] }

    def fetch_orders(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult:
        try:
            params = { 'limit': limit }
            if since: params['since'] = since
            if cursor: params['cursor'] = '|'.join(cursor)
            data = self._get('/api/Orders', params)
            items = data.get('items') or data.get('orders') or data
            nxt = tuple(data.get('next_cursor')) if isinstance(data.get('next_cursor'), list) else None
            return self._result(items if isinstance(items, list) else [], nxt)
        except Exception as e:
            return self._result([], None, errors=[{'error': str(e)}])

    def fetch_tanks(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult:
        try:
            params = { 'limit': limit }
            if since: params['since'] = since
            if cursor: params['cursor'] = '|'.join(cursor)
            data = self._get('/api/CustomerStorage', params)
            items = data.get('items') or data.get('storages') or data
            nxt = tuple(data.get('next_cursor')) if isinstance(data.get('next_cursor'), list) else None
            return self._result(items if isinstance(items, list) else [], nxt)
        except Exception as e:
            return self._result([], None, errors=[{'error': str(e)}])

    def fetch_vehicles(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult:
        try:
            params = { 'limit': limit }
            data = self._get('/api/Vehicles', params)
            items = data.get('items') or data.get('vehicles') or data
            nxt = tuple(data.get('next_cursor')) if isinstance(data.get('next_cursor'), list) else None
            return self._result(items if isinstance(items, list) else [], nxt)
        except Exception as e:
            return self._result([], None, errors=[{'error': str(e)}])

    def fetch_terminals(self, since: Optional[str] = None, cursor: Optional[Tuple[str, str]] = None, limit: int = 1000) -> PLCResult:
        try:
            params = { 'limit': limit }
            data = self._get('/api/LoadingPoints', params)
            items = data.get('items') or data.get('loadingPoints') or data
            nxt = tuple(data.get('next_cursor')) if isinstance(data.get('next_cursor'), list) else None
            return self._result(items if isinstance(items, list) else [], nxt)
        except Exception as e:
            return self._result([], None, errors=[{'error': str(e)}])

    def ack(self, kind: str, ids: List[str]) -> AckResult:
        return { 'ok': True, 'acknowledged': list(ids), 'errors': [] }

    def health(self) -> HealthResult:
        try:
            self._get('/api/health')
            return { 'ok': True, 'detail': 'ok', 'meta': { 'base_url': self.base_url } }
        except Exception as e:
            return { 'ok': False, 'detail': str(e), 'meta': { 'base_url': self.base_url } }
