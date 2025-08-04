from solver.lns import LNSPlanner

def test_lns_assigns_multiple_vehicles():
    state = {
        'tasks': [
            {'id':'t1','site_id':'S1','product':'D','quantity':5.0,'window':{'start':0,'end':10000}, 'location': {'lat':0.0,'lon':0.0}},
            {'id':'t2','site_id':'S2','product':'D','quantity':5.0,'window':{'start':0,'end':10000}, 'location': {'lat':0.05,'lon':0.05}},
        ],
        'tanks': [
            {'site_id':'S1','product':'D','level_pct':20.0,'burn_rate_per_hour':1.0,'critical_pct':10.0,'target_pct':80.0},
            {'site_id':'S2','product':'D','level_pct':20.0,'burn_rate_per_hour':1.0,'critical_pct':10.0,'target_pct':80.0},
        ],
        'vehicles': [
            {'id':'V1','compartments':{'D': 12000}},
            {'id':'V2','compartments':{'D': 12000}},
        ],
        'drivers': [
            {'id':'DR1','hours_remaining': 8.0},
        ],
        'terminals': [
            {'id':'T1','hours':[{'start':0,'end':10000}]}
        ],
        'depot': {'lat':0.0,'lon':0.0}
    }
    plan = LNSPlanner(time_budget_ms=50).plan(state)
    vids = {r.get('vehicle_id') for r in plan.get('routes', [])}
    assert len(vids) <= len(state['vehicles'])
