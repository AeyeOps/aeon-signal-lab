from fastapi import FastAPI, Depends
from fastapi.responses import JSONResponse, PlainTextResponse
from .dashboard import app as dash_app
from solver.lns import LNSPlanner
from ops.shadow_plc import PLCShadowAdapter
from ops.approvals import submit_draft, approve, reject, get as get_plan
from metrics.kpis import compute_kpis
from ops.store import save_plan as store_save_plan, get_plan as store_get_plan, save_metrics
from .auth import require_api_key
import json

app = FastAPI()
app.mount("/dashboard", dash_app)
planner = LNSPlanner(time_budget_ms=200)
shadow = PLCShadowAdapter()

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

@app.get("/health")
async def health():
    return {"ok": True}
