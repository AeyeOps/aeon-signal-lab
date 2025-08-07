from fastapi import FastAPI, Depends, Body
from fastapi.responses import JSONResponse, PlainTextResponse
from typing import Callable, Any
from .dashboard import app as dash_app
from solver.lns import LNSPlanner
from ops.shadow_plc import PLCShadowAdapter
from adapters.plc_shadow_local import PLCShadowLocal
from adapters.state_builder import to_state
from ops.approvals import submit_draft, approve, reject, get as get_plan
from metrics.kpis import compute_kpis
from ops.store import save_plan as store_save_plan, get_plan as store_get_plan, save_metrics
from .auth import require_api_key
from signals.manager import GeneratorManager
from signals.provider import list_generators
from signals.session import SyntheticSession
import threading
import json

app = FastAPI()
app.mount("/dashboard", dash_app)
planner = LNSPlanner(time_budget_ms=200)
shadow = PLCShadowAdapter()
gm = GeneratorManager()
_session_thread = None
_session_running = False

def _default_sink(patch: dict) -> None:
    pass

@app.post("/plan")
async def plan(state: dict, _: None = Depends(require_api_key)):
    plan = planner.plan(state)
    pid = plan.get('id') or 'plan-ephemeral'
    store_save_plan(pid, 'draft', plan)
    return JSONResponse(plan)

@app.post("/kpis")
async def kpis(state: dict, _: None = Depends(require_api_key)):
    plan = planner.plan(state)
    k = compute_kpis(plan)
    save_metrics(plan.get('id','ephemeral'), {"kpis": k, "meta": plan.get('meta',{})})
    return JSONResponse(k)

@app.post("/metrics/export")
async def metrics_export(state: dict, _: None = Depends(require_api_key)):
    plan = planner.plan(state)
    kpis = compute_kpis(plan)
    payload = {"plan_meta": plan.get("meta", {}), "kpis": kpis}
    return PlainTextResponse(json.dumps(payload))

@app.post("/approve")
async def approve_plan(plan: dict, _: None = Depends(require_api_key)):
    pid = submit_draft(plan)
    return {"plan_id": pid, "status": "draft"}

@app.post("/approve/{pid}")
async def approve_pid(pid: str, _: None = Depends(require_api_key)):
    ok = approve(pid)
    return {"plan_id": pid, "approved": ok}

@app.post("/reject/{pid}")
async def reject_pid(pid: str, reason: str = "", _: None = Depends(require_api_key)):
    ok = reject(pid, reason)
    return {"plan_id": pid, "rejected": ok}

@app.get("/plan/{pid}")
async def get_pid(pid: str, _: None = Depends(require_api_key)):
    return JSONResponse(get_plan(pid) or {})

@app.post("/diff")
async def diff(state: dict):
    legacy = shadow.fetch_jobs()  # stub
    plan = planner.plan(state)
    return JSONResponse(shadow.diff(legacy, plan))

@app.get("/generators")
async def generators(_: None = Depends(require_api_key)):
    return {"generators": list_generators(), "capabilities": gm.capabilities(), "defaults": gm.defaults()}

@app.post("/generators/config")
async def configure_generators(cfg: dict, _: None = Depends(require_api_key)):
    gm.configure(cfg)
    return {"ok": True}

@app.post("/generators/tick")
async def generators_tick(step: int = 0, _: None = Depends(require_api_key)):
    return gm.tick(step)

@app.post("/generators/session/start")
async def generators_session_start(period_sec: int = 1, _: None = Depends(require_api_key)):
    return gm.start_session(period_sec=period_sec)

@app.post("/generators/session/stop")
async def generators_session_stop(_: None = Depends(require_api_key)):
    return gm.stop_session()

@app.post("/generators/config/reload")
async def generators_config_reload(cfg: dict = Body(...), _: None = Depends(require_api_key)):
    return gm.hot_reload(cfg)

@app.get("/health")
async def health():
    return {"ok": True}

@app.post("/plc/load-local")
async def plc_load_local(payload: dict, _: None = Depends(require_api_key)):
    base = payload.get("base")
    if not base:
        return JSONResponse({"ok": False, "error": "missing base"}, status_code=400)
    loader = PLCShadowLocal(base)
    raw = loader.fetch()
    state = to_state(raw)
    return JSONResponse({"ok": True, "state": state.get('summary', {} )})

@app.post("/plc/sync")
async def plc_sync(payload: dict, _: None = Depends(require_api_key)):
    mode = payload.get("mode")
    from providers.factory import load_runtime_config
    cfg = load_runtime_config()
    provider = (mode or cfg.get('providers', {}).get('plc') or 'shadow_local')
    if provider == 'shadow_local':
        base = payload.get("base")
        if not base:
            return JSONResponse({"ok": False, "error": "missing base"}, status_code=400)
        from adapters.plc_shadow_wrapper import PLCShadowLocalAdapter
        client = PLCShadowLocalAdapter(base)
    else:
        from adapters.plc_http_adapter import PLCVendorHTTPAdapter
        base_url = payload.get('base_url') or cfg.get('plc', {}).get('base_url') or ''
        client = PLCVendorHTTPAdapter(base_url)
    orders = client.fetch_orders(limit=1000)
    tanks = client.fetch_tanks(limit=1000)
    vehicles = client.fetch_vehicles(limit=1000)
    terminals = client.fetch_terminals(limit=1000)
    raw = {"tasks": orders.get("items", []), "tanks": tanks.get("items", []), "vehicles": vehicles.get("items", []), "terminals": terminals.get("items", [])}
    state = to_state(raw)
    return JSONResponse({"ok": True, "summary": state.get('summary', {} ), "meta": {"orders": len(orders.get('items', [])), "provider": provider}})
