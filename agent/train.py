import yaml
import torch
from torch import nn, optim
import numpy as np
from env.core import LogisticsEnv, EnvConfig
from signals.base import PoissonDemand

class Policy(nn.Module):
    def __init__(self, obs_dim: int = 4, hidden: int = 64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, hidden), nn.ReLU(), nn.Linear(hidden, 2)
        )

    def forward(self, x):
        return self.net(x)


def obs_to_vec(obs):
    # very simple features: time, means
    t = obs["t"]
    dep_mean = np.mean(obs["depots"], axis=0)
    veh_mean = np.mean(obs["vehicles"], axis=0)
    v = np.array([t, dep_mean[0], veh_mean[0], veh_mean[1]], dtype=np.float32)
    return torch.from_numpy(v)


def train(cfg_path: str = "configs/baseline.yaml"):
    cfg = yaml.safe_load(open(cfg_path))
    env = LogisticsEnv(EnvConfig(**cfg.get("env", {})))
    policy = Policy()
    opt = optim.Adam(policy.parameters(), lr=cfg.get("lr", 1e-3))

    from metrics.logger import log_event
    for ep in range(cfg.get("episodes", 50)):
        obs = env.reset()
        ep_ret = 0.0
        for _ in range(200):
            x = obs_to_vec(obs)
            _ = policy(x)
            act = {}
            obs, r, done, info = env.step(act)
            # pseudo-loss to drive loop
            loss = (-r)
            opt.zero_grad()
            torch.tensor(loss, requires_grad=True).backward()
            opt.step()
            ep_ret += r
            if done:
                break
        print(f"ep {ep} return {ep_ret:.3f}")
        log_event("metrics/run.jsonl", {"ep": ep, "return": ep_ret})

if __name__ == "__main__":
    import sys
    train(sys.argv[1] if len(sys.argv) > 1 else "configs/baseline.yaml")
