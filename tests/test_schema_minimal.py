from state.universal import UniversalLogisticsState

def test_min_schema_instantiation():
    s = UniversalLogisticsState()
    assert s.version == "v0"
    assert isinstance(s.tasks, list)
    assert isinstance(s.tanks, list)
    assert isinstance(s.vehicles, list)
    assert isinstance(s.drivers, list)
    assert isinstance(s.terminals, list)
