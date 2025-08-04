from pathlib import Path
from scoring.engine import score_plan, load_objectives

def test_scoring_smoke(tmp_path):
    root = Path(__file__).resolve().parents[1]
    weights = load_objectives(str(root / "configs/objectives.yaml"))
    plan = {"service_level": 0.9, "empty_miles": 100.0, "margin": 1000.0, "stockout_risk": 0.1, "routes": []}
    s = score_plan(plan, {}, weights)
    assert "total" in s
