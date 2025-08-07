from typing import Dict, List
import time
import random
from .anytime_planner import AnytimePlanner
from .operators import relocate, two_opt, swap
from .sharding import shard_by_geo
from .stitching import stitch
from typing import Callable
from scoring.engine import score_plan, load_objectives

class LNSPlanner:
    def __init__(self, time_budget_ms: int = 200):
        self.time_budget_ms = time_budget_ms
        self.seed = AnytimePlanner(time_budget_ms=50)

    def _destroy(self, state: dict, fraction: float = 0.3) -> dict:
        s = {**state}
        tasks: List[dict] = list(state.get('tasks', []))
        k = max(1, int(len(tasks) * fraction))
        random.shuffle(tasks)
        s['tasks'] = tasks[:-k]
        return s

    def _reassign_vehicles(self, plan: Dict, state: dict) -> Dict:
        vehicles = state.get('vehicles', [])
        if not vehicles:
            return plan
        new_routes = []
        for idx, r in enumerate(plan.get('routes', [])):
            veh = vehicles[idx % len(vehicles)]
            nr = dict(r)
            nr['vehicle_id'] = veh.get('id')
            new_routes.append(nr)
        plan = dict(plan)
        plan['routes'] = new_routes
        return plan

    def plan(self, state: dict, repair: Callable[[Dict, Dict], Dict] | None = None) -> Dict:
        start = time.time()
        shard_states = shard_by_geo(state, k=2)
        shard_plans = [self._reassign_vehicles(self.seed.plan(s), s) for s in shard_states]
        best = stitch(shard_plans)
        if repair:
            best = repair(best, state)
        try:
            weights = load_objectives("configs/objectives.yaml")
        except Exception:
            weights = {"service": 1.0}
        best_score = score_plan(best, state, weights).get("total", 0.0)
        it = 0
        while (time.time() - start) * 1000.0 < self.time_budget_ms:
            it += 1
            cand_state = self._destroy(state, fraction=0.2 + 0.2 * random.random())
            cand = self._reassign_vehicles(self.seed.plan(cand_state), state)
            # destroy/repair ops
            r = random.random()
            if r < 0.34:
                cand = relocate(cand)
            elif r < 0.67:
                cand = swap(cand)
            else:
                cand = two_opt(cand)
            cand_score = score_plan(cand, state, weights).get("total", 0.0)
            # accept if better or with small probability (SA-like)
            if cand_score > best_score or random.random() < 0.05:
                best, best_score = cand, cand_score
        best.setdefault("meta", {})
        best["meta"].update({"iterations": it, "time_ms": int((time.time()-start)*1000)})
        return best
