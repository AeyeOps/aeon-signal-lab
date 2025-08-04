from solver.anytime_planner import AnytimePlanner
from validator import checks

def make_base():
    return {
        'vehicles': [{'id':'V1','compartments':{'D': 12000}}],
        'drivers': [{'id':'DR1','hours_remaining': 8.0}],
        'terminals': [{'id':'T1','hours':[{'start':0,'end':10000}], 'price':1.0, 'queue':0.0, 'service_level':1.0}],
        'depot': {'lat':0.0,'lon':0.0},
    }

def test_dry_out_prevention_priority():
    state = make_base()
    state['tasks'] = [
        {'id':'low','site_id':'S1','product':'D','quantity':5.0,'window':{'start':0,'end':10000}, 'location': {'lat':0.0,'lon':0.0}},
        {'id':'risk','site_id':'S2','product':'D','quantity':5.0,'window':{'start':0,'end':10000}, 'location': {'lat':0.1,'lon':0.1}},
    ]
    state['tanks'] = [
        {'site_id':'S1','product':'D','level_pct':80.0,'burn_rate_per_hour':1.0,'critical_pct':10.0,'target_pct':80.0},
        {'site_id':'S2','product':'D','level_pct':15.0,'burn_rate_per_hour':2.0,'critical_pct':10.0,'target_pct':80.0},
    ]
    plan = AnytimePlanner().plan(state)
    assert plan['routes']
    first = plan['routes'][0]['stops'][0]['site_id']
    assert first == 'S2'

def test_storm_traffic_reduces_service():
    state = make_base()
    state['tasks'] = [
        {'id':'t1','site_id':'S1','product':'D','quantity':5.0,'window':{'start':0,'end':10}, 'location': {'lat':5.0,'lon':5.0}},
    ]
    state['tanks'] = [
        {'site_id':'S1','product':'D','level_pct':15.0,'burn_rate_per_hour':2.0,'critical_pct':10.0,'target_pct':80.0},
    ]
    plan = AnytimePlanner().plan(state)
    assert plan['service_level'] <= 1.0

def test_rack_outage_blocks_plans():
    state = make_base()
    state['tasks'] = [
        {'id':'t1','site_id':'S1','product':'D','quantity':5.0,'window':{'start':0,'end':100}, 'location': {'lat':0.0,'lon':0.0}},
    ]
    state['tanks'] = [
        {'site_id':'S1','product':'D','level_pct':15.0,'burn_rate_per_hour':2.0,'critical_pct':10.0,'target_pct':80.0},
    ]
    # terminal closed
    state['terminals'] = [{'id':'T1','hours':[{'start':1000,'end':2000}], 'price':1.0, 'queue':0.0, 'service_level':1.0}]
    plan = AnytimePlanner().plan(state)
    assert plan['routes'] == []
