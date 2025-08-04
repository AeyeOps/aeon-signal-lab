import argparse
import json
from adapters.plc_shadow_local import PLCShadowLocal
from adapters.state_builder import to_state
from solver.lns import LNSPlanner

parser = argparse.ArgumentParser()
parser.add_argument("--base", required=True, help="Base path with orders/tanks/vehicles/drivers/terminals .json/.csv")

if __name__ == "__main__":
    args = parser.parse_args()
    raw = PLCShadowLocal(args.base).fetch()
    state = to_state(raw)
    plan = LNSPlanner(time_budget_ms=200).plan(state)
    print(json.dumps(plan))
