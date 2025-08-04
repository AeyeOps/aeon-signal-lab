import json, os, time

def log_event(path: str, event: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    event = {**event, "ts": time.time()}
    with open(path, "a") as f:
        f.write(json.dumps(event)+"\n")
