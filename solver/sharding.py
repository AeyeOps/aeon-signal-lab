from typing import Dict, List, Tuple

def shard_by_geo(state: Dict, k: int = 2) -> List[Dict]:
    tasks = state.get('tasks', [])
    if len(tasks) <= k:
        return [state]
    shards: List[Dict] = []
    step = max(1, len(tasks)//k)
    for i in range(0, len(tasks), step):
        part = dict(state)
        part['tasks'] = tasks[i:i+step]
        shards.append(part)
    return shards
