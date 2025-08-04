from validator.checks import check_compatibility

def test_contamination_requires_cleaning_time():
    plan = {
        'routes': [{
            'id': 'r1',
            'stops': [
                {'product':'D','eta':100},
                {'product':'G','eta':105},
            ]
        }]
    }
    state = {'constraints': {'cleaning_time_minutes': 10}}
    v = check_compatibility(plan, state)
    assert any(x.name == 'contamination' for x in v)
