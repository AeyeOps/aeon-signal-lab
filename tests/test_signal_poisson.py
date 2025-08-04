from signals.base import PoissonDemand

def test_poisson_signal():
    sig = PoissonDemand(lam=2.5, seed=0)
    out = sig.sample(0)
    assert "orders" in out
    assert isinstance(out["orders"], int)
