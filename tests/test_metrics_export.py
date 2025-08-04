from metrics.exporter import export_to_file

def test_export_writes_file(tmp_path):
    plan = {"routes": [], "service_level": 0.0, "meta": {"iterations":1}}
    out = export_to_file(plan, str(tmp_path/"metrics.json"))
    assert tmp_path.joinpath("metrics.json").exists()
