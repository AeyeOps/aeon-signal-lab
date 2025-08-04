from ops.shadow_plc import PLCShadowAdapter

def test_shadow_diff_kpis():
    shadow = PLCShadowAdapter()
    legacy = {"legacy_kpis": {"routes":1, "stops":2, "service_level":0.5}}
    plan = {"routes": [{"stops":[{},{}]}, {"stops":[{}]}], "service_level": 0.8}
    d = shadow.diff(legacy, plan)
    assert d['delta']['routes'] == 1
    assert d['delta']['stops'] == 1
    assert abs(d['delta']['service_level'] - 0.3) < 1e-6
