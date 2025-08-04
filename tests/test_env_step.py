from env.core import LogisticsEnv, EnvConfig

def test_env_reset_and_step():
    env = LogisticsEnv(EnvConfig(seed=1))
    obs = env.reset()
    assert "depots" in obs and "vehicles" in obs
    o2, r, done, info = env.step({})
    assert isinstance(r, float)
    assert "t" in info
