from adapters.state_builder import to_state

def test_state_builder_normalizes():
    raw = {
        'tasks': [{'window': [1,2], 'location': {'lat':'1.0','lon':'2.0'}}],
        'depot': {'lat':'0','lon':'0'}
    }
    s = to_state(raw)
    assert s['tasks'][0]['window'] == {'start':1,'end':2}
    assert isinstance(s['tasks'][0]['location']['lat'], float)
    assert isinstance(s['depot']['lat'], float)
