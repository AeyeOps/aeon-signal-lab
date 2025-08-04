import json
import os
import sqlite3
from typing import Dict, Optional

DB_PATH = os.environ.get("AEO_DB_PATH", "aeon_store.db")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS plans (
  id TEXT PRIMARY KEY,
  status TEXT,
  payload TEXT
);
CREATE TABLE IF NOT EXISTS metrics (
  id TEXT,
  payload TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(_SCHEMA)
    return conn

def save_plan(plan_id: str, status: str, plan: Dict) -> None:
    with _conn() as c:
        c.execute("REPLACE INTO plans(id,status,payload) VALUES(?,?,?)", (plan_id, status, json.dumps(plan)))

def get_plan(plan_id: str) -> Optional[Dict]:
    with _conn() as c:
        cur = c.execute("SELECT payload FROM plans WHERE id=?", (plan_id,))
        row = cur.fetchone()
        return json.loads(row[0]) if row else None

def save_metrics(plan_id: str, payload: Dict) -> None:
    with _conn() as c:
        c.execute("INSERT INTO metrics(id,payload) VALUES(?,?)", (plan_id, json.dumps(payload)))
