from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse
from .auth import require_api_key
from signals.manager import GeneratorManager
from signals.provider import list_generators
from ops.approvals import get as get_plan
from ops.store import list_plans

app = FastAPI()
_gm = GeneratorManager()

HTML_HEAD = """
<head>
  <title>ÆON Planner Dashboard</title>
  <script src="https://unpkg.com/htmx.org@1.9.12"></script>
  <style>
    body { font-family: sans-serif; margin: 1.5rem; }
    h1, h2 { margin: 0.5rem 0; }
    section { margin-bottom: 2rem; }
    table { border-collapse: collapse; width: 100%; }
    th, td { border: 1px solid #ddd; padding: 6px; }
    th { background: #f6f6f6; text-align: left; }
    input, select, button, textarea { padding: 6px; margin: 2px; }
    code { background: #f6f6f6; padding: 2px 4px; }
  </style>
</head>
"""

@app.get("/", response_class=HTMLResponse)
async def index(_: None = Depends(require_api_key)):
    return f"""
    <html>
    {HTML_HEAD}
    <body>
      <h1>ÆON Planner</h1>
      <section>
        <h2>Signals Generators</h2>
        <div hx-get="/dashboard/generators" hx-trigger="load" hx-target="#gen-list" hx-swap="innerHTML"></div>
        <div id="gen-list"></div>
      </section>
      <section>
        <h2>Approvals</h2>
        <div hx-get="/dashboard/approvals" hx-trigger="load, every 5s" hx-target="#approvals" hx-swap="innerHTML"></div>
        <div id="approvals"></div>
      </section>
    </body>
    </html>
    """

@app.get("/generators", response_class=HTMLResponse)
async def generators(_: None = Depends(require_api_key)):
    caps = _gm.capabilities()
    defs = _gm.defaults()
    rows = []
    for name in list_generators():
        cfg = defs.get(name, {})
        rows.append(f"""
          <tr>
            <td><b>{name}</b><br/><small>caps: <code>{', '.join(caps.get(name, []))}</code></small></td>
            <td><textarea id=cfg-{name} rows=6 cols=60>{cfg}</textarea></td>
            <td>
              <button hx-post="/dashboard/generators/apply" hx-vals='{{"name":"{name}"}}' hx-include="#cfg-{name}" hx-target="#gen-status" hx-swap="innerHTML">Apply</button>
            </td>
          </tr>
        """)
    html = """
    <table>
      <thead><tr><th>Name</th><th>Config (dict)</th><th>Actions</th></tr></thead>
      <tbody>
    """ + "\n".join(rows) + """
      </tbody>
    </table>
    <div style="margin-top:8px;">
      <button hx-post="/dashboard/generators/session/start" hx-target="#gen-status" hx-swap="innerHTML">Start Session</button>
      <button hx-post="/dashboard/generators/session/stop" hx-target="#gen-status" hx-swap="innerHTML">Stop Session</button>
      <span id="gen-status"></span>
    </div>
    """
    return html

@app.post("/generators/apply", response_class=HTMLResponse)
async def generators_apply(request: Request, _: None = Depends(require_api_key)):
    form = await request.form()
    name = form.get("name")
    raw = form.get(f"cfg-{name}") or "{}"
    try:
        cfg = eval(raw, {"__builtins__": {}})
        if not isinstance(cfg, dict):
            raise ValueError("config must be dict")
        _gm.hot_reload({name: cfg})
        return "<span style='color: green;'>applied</span>"
    except Exception as e:
        return f"<span style='color: red;'>error: {e}</span>"

@app.post("/generators/session/start", response_class=HTMLResponse)
async def generators_start(_: None = Depends(require_api_key)):
    _gm.start_session(period_sec=1)
    return "<span>session: running</span>"

@app.post("/generators/session/stop", response_class=HTMLResponse)
async def generators_stop(_: None = Depends(require_api_key)):
    _gm.stop_session()
    return "<span>session: stopped</span>"

@app.get("/approvals", response_class=HTMLResponse)
async def approvals(cursor: str | None = None, status: str | None = None, _: None = Depends(require_api_key)):
    cur_tuple = None
    if cursor:
        try:
            ts, pid = cursor.split("|", 1)
            cur_tuple = (ts, pid)
        except Exception:
            cur_tuple = None
    page = list_plans(limit=20, cursor=cur_tuple, status=status)
    rows = []
    for it in page["items"]:
        rows.append(f"<tr><td>{it['id']}</td><td>{it['status']}</td><td>{it['created_at']}</td><td>{it['updated_at']}</td></tr>")
    if not rows:
        rows.append("<tr><td colspan=4><i>No plans</i></td></tr>")
    next_link = ""
    if page["next_cursor"]:
        c = f"{page['next_cursor'][0]}|{page['next_cursor'][1]}"
        next_link = f"<a hx-get='/dashboard/approvals?cursor={c}' hx-target='#approvals' hx-swap='innerHTML'>Next</a>"
    return """
    <div style='margin-bottom:8px;'>
      <label>Status filter:</label>
      <select hx-get="/dashboard/approvals" hx-target="#approvals" hx-vals="js:{status:this.value}">
        <option value="">All</option>
        <option>draft</option>
        <option>approved</option>
        <option>rejected</option>
      </select>
    </div>
    <table>
      <thead><tr><th>Plan ID</th><th>Status</th><th>Created</th><th>Updated</th></tr></thead>
      <tbody>
    """ + "\n".join(rows) + """
      </tbody>
    </table>
    <div style='margin-top:8px;'>
      """ + next_link + """
    </div>
    """
