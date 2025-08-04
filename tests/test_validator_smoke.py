from validator import checks

def test_validator_stubs():
    assert hasattr(checks, "check_time_windows")
    assert hasattr(checks, "check_hos")
    assert hasattr(checks, "check_capacity")
    assert hasattr(checks, "check_compatibility")
