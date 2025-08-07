import json
import os
import sqlite3
from typing import Dict, Optional, List, Tuple

DB_PATH = os.environ.get("AEO_DB_PATH", "aeon_store.db")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS plans (
  id TEXT PRIMARY KEY,
  status TEXT,
  payload TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TRIGGER IF NOT EXISTS trg_plans_updated_at
AFTER UPDATE ON plans
FOR EACH ROW
BEGIN
  UPDATE plans SET updated_at = CURRENT_TIMESTAMP WHERE id = OLD.id;
END;
CREATE INDEX IF NOT EXISTS idx_plans_status_created ON plans(status, created_at DESC, id DESC);
CREATE TABLE IF NOT EXISTS metrics (
  id TEXT,
  payload TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(_SCHEMA)
    except sqlite3.OperationalError:
        pass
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

def list_plans(limit: int = 20, cursor: Optional[Tuple[str, str]] = None, status: Optional[str] = None) -> Dict:
    params: List = []
    where = []
    if status:
        where.append("status = ?")
        params.append(status)
    if cursor:
        where.append("(created_at, id) < (?, ?)")
        params.extend([cursor[0], cursor[1]])
    where_sql = (" WHERE " + " AND ".join(where)) if where else ""
    sql = f"SELECT id, status, created_at, updated_at FROM plans{where_sql} ORDER BY created_at DESC, id DESC LIMIT ?"
    params.append(limit + 1)
    with _conn() as c:
        cur = c.execute(sql, params)
        rows = cur.fetchall()
        items = [{"id": r["id"], "status": r["status"], "created_at": r["created_at"], "updated_at": r["updated_at"]} for r in rows[:limit]]
        next_cursor = None
        if len(rows) > limit:
            last = rows[limit - 1]
            next_cursor = (last["created_at"], last["id"]) if last else None
        return {"items": items, "next_cursor": next_cursor}
