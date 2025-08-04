from fastapi import FastAPI, Depends
from fastapi.responses import HTMLResponse
from .auth import require_api_key

app = FastAPI()

@app.get("/", response_class=HTMLResponse)
async def index(_: None = Depends(require_api_key)):
    return """
    <html>
    <head><title>ÆON Planner Dashboard</title></head>
    <body>
      <h1>ÆON Planner</h1>
      <p>Use POST /plan, /kpis, /diff, and approvals endpoints on main API.</p>
    </body>
    </html>
    """
