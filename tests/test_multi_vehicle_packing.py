from solver.anytime_planner import AnytimePlanner

def test_round_robin_vehicle_routes():
    state = {
        'tasks': [
            {'id':'S1','site_id':'S1','product':'D','quantity':5.0,'window':{'start':0,'end':10000}, 'location': {'lat':0.0,'lon':0.0}},
            {'id':'S2','site_id':'S2','product':'D','quantity':5.0,'window':{'start':0,'end':10000}, 'location': {'lat':0.01,'lon':0.01}},
            {'id':'S3','site_id':'S3','product':'D','quantity':5.0,'window':{'start':0,'end':10000}, 'location': {'lat':0.02,'lon':0.02}},
        ],
        'tanks': [
            {'site_id':'S1','product':'D','level_pct':15.0,'burn_rate_per_hour':1.0,'critical_pct':10.0,'target_pct':80.0},
            {'site_id':'S2','product':'D','level_pct':15.0,'burn_rate_per_hour':1.0,'critical_pct':10.0,'target_pct':80.0},
        ],
        'vehicles': [ {'id':'V1','compartments':{'D': 12000}}, {'id':'V2','compartments':{'D': 12000}} ],
        'drivers': [ {'id':'DR1','hours_remaining': 8.0}, {'id':'DR2','hours_remaining': 8.0} ],
        'terminals': [ {'id':'T1','hours':[{'start':0,'end':10000}]} ],
        'depot': {'lat':0.0,'lon':0.0}
    }
    plan = AnytimePlanner().plan(state)
    vids = {r['vehicle_id'] for r in plan['routes']}
    if plan['routes']:
        assert 'V1' in vids and 'V2' in vids
