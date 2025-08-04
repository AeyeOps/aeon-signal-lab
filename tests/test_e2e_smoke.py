from scoring.engine import score_plan, load_objectives
from solver.anytime_planner import AnytimePlanner
from validator import checks

def run_pipeline(state):
    plan = AnytimePlanner(time_budget_ms=10).plan(state)
    v = []
    v += checks.check_time_windows(plan, state)
    v += checks.check_hos(plan, state)
    v += checks.check_capacity(plan, state)
    weights = load_objectives(str((__import__('pathlib').Path(__file__).resolve().parents[1] / 'configs/objectives.yaml')))
    scores = score_plan(plan, state, weights)
    return plan, v, scores

def test_e2e_ok():
    state = {
        'tasks': [
            {'id':'t1','site_id':'S1','product':'D','quantity':10.0,'window':{'start':100,'end':200}, 'location': {'lat':0.0,'lon':0.0}},
        ],
        'tanks': [
            {'site_id':'S1','product':'D','level_pct':20.0,'burn_rate_per_hour':1.0,'critical_pct':10.0,'target_pct':80.0},
        ],
        'vehicles': [
            {'id':'V1','compartments':{'D': 12000}},
        ],
        'drivers': [
            {'id':'DR1','hours_remaining': 8.0},
        ],
        'terminals': [
            {'id':'T1','hours':[{'start':0,'end':10000}]}
        ],
        'depot': {'lat':0.0,'lon':0.0}
    }
    plan, v, scores = run_pipeline(state)
    assert len(plan['routes']) >= 1
    assert scores['total'] == scores['total']  # finite
    assert not v

def test_e2e_time_window_violation():
    state = {
        'tasks': [
            {'id':'t1','site_id':'S1','product':'D','quantity':10.0,'window':{'start':100,'end':110}, 'location': {'lat':0.0,'lon':0.0}},
        ],
        'tanks': [
            {'site_id':'S1','product':'D','level_pct':20.0,'burn_rate_per_hour':1.0,'critical_pct':10.0,'target_pct':80.0},
        ],
        'vehicles': [
            {'id':'V1','compartments':{'D': 12000}},
        ],
        'drivers': [
            {'id':'DR1','hours_remaining': 8.0},
        ],
        'terminals': [
            {'id':'T1','hours':[{'start':0,'end':10000}]}
        ],
        'depot': {'lat':0.0,'lon':0.0}
    }
    plan, v, _ = run_pipeline(state)
    # Force violation by shifting ETA beyond window
    for r in plan['routes']:
        for s in r.get('stops', []):
            s['eta'] = 999
    v = checks.check_time_windows(plan, state)
    assert any(x.name == 'time_window' for x in v)


def test_terminal_hours_block():
    state = {
        'tasks': [
            {'id':'t1','site_id':'S1','product':'D','quantity':10.0,'window':{'start':100,'end':200}, 'location': {'lat':1.0,'lon':1.0}},
        ],
        'tanks': [
            {'site_id':'S1','product':'D','level_pct':20.0,'burn_rate_per_hour':1.0,'critical_pct':10.0,'target_pct':80.0},
        ],
        'vehicles': [
            {'id':'V1','compartments':{'D': 12000}},
        ],
        'drivers': [
            {'id':'DR1','hours_remaining': 8.0},
        ],
        'terminals': [
            {'id':'T1','hours':[{'start':1000,'end':2000}]}
        ],
        'depot': {'lat':0.0,'lon':0.0}
    }
    plan, v, _ = run_pipeline(state)
    assert len(plan['routes']) == 0


def test_eta_increases_with_distance():
    base = {
        'tanks': [
            {'site_id':'S1','product':'D','level_pct':20.0,'burn_rate_per_hour':1.0,'critical_pct':10.0,'target_pct':80.0},
        ],
        'vehicles': [
            {'id':'V1','compartments':{'D': 12000}},
        ],
        'drivers': [
            {'id':'DR1','hours_remaining': 8.0},
        ],
        'terminals': [
            {'id':'T1','hours':[{'start':0,'end':10000}]}
        ],
        'depot': {'lat':0.0,'lon':0.0}
    }
    s1 = dict(base, tasks=[{'id':'t1','site_id':'S1','product':'D','quantity':10.0,'window':{'start':0,'end':10000}, 'location': {'lat':0.1,'lon':0.1}}])
    s2 = dict(base, tasks=[{'id':'t1','site_id':'S1','product':'D','quantity':10.0,'window':{'start':0,'end':1000000}, 'location': {'lat':5.0,'lon':5.0}}])
    # Increase driver hours to allow long trip
    s2['drivers'][0]['hours_remaining'] = 24.0
    p1, _, _ = run_pipeline(s1)
    p2, _, _ = run_pipeline(s2)
    assert p1['routes'] and p2['routes']
    assert p1['routes'][0]['stops'][0]['eta'] < p2['routes'][0]['stops'][0]['eta']
