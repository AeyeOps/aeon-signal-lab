from fastapi.testclient import TestClient
from ui.app import app

def auth():
    return {"X-API-Key": "dev-key"}

def test_health():
    c = TestClient(app)
    r = c.get("/health")
    assert r.status_code == 200
    assert r.json().get("ok") is True

def test_generators_and_plan():
    c = TestClient(app)
    r = c.get("/generators", headers=auth())
    assert r.status_code in (200, 401)
    state = {
        'tasks': [
            {'id':'t1','site_id':'S1','product':'D','quantity':5.0,'window':{'start':0,'end':10000}, 'location': {'lat':0.0,'lon':0.0}},
        ],
        'tanks': [
            {'site_id':'S1','product':'D','level_pct':20.0,'burn_rate_per_hour':1.0,'critical_pct':10.0,'target_pct':80.0},
        ],
        'vehicles': [ {'id':'V1','compartments':{'D': 12000}} ],
        'drivers': [ {'id':'DR1','hours_remaining': 8.0} ],
        'terminals': [ {'id':'T1','hours':[{'start':0,'end':10000}]} ],
        'depot': {'lat':0.0,'lon':0.0}
    }
    r2 = c.post("/plan", headers=auth(), json=state)
    assert r2.status_code in (200, 401)
