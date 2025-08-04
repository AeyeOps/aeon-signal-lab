from ops.store import save_plan, get_plan, save_metrics

def test_plan_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("AEO_DB_PATH", str(tmp_path/"aeon_store.db"))
    plan = {"id":"p1","routes":[],"meta":{"iterations":1}}
    save_plan("p1","draft",plan)
    loaded = get_plan("p1")
    assert loaded["meta"]["iterations"] == 1

def test_save_metrics(tmp_path, monkeypatch):
    monkeypatch.setenv("AEO_DB_PATH", str(tmp_path/"aeon_store.db"))
    save_metrics("p1", {"kpis":{"routes":1}})
    # smoke: no exception
    assert True
