import json
import csv
from pathlib import Path
from typing import Dict, List
from .base import Adapter

class PLCShadowLocal(Adapter):
    def __init__(self, base_path: str):
        self.base = Path(base_path)

    def _read_json(self, name: str) -> List[Dict]:
        p = self.base / f"{name}.json"
        if p.exists():
            return json.loads(p.read_text())
        return []

    def _read_csv(self, name: str) -> List[Dict]:
        p = self.base / f"{name}.csv"
        if not p.exists():
            return []
        with p.open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def fetch(self) -> Dict:
        tasks = self._read_json("orders") or self._read_csv("orders")
        tanks = self._read_json("tanks") or self._read_csv("tanks")
        vehicles = self._read_json("vehicles") or self._read_csv("vehicles")
        drivers = self._read_json("drivers") or self._read_csv("drivers")
        terminals = self._read_json("terminals") or self._read_csv("terminals")
        return {
            "tasks": tasks,
            "tanks": tanks,
            "vehicles": vehicles,
            "drivers": drivers,
            "terminals": terminals,
        }
