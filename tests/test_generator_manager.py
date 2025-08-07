from signals.manager import GeneratorManager

def test_manager_discovers_and_ticks():
    gm = GeneratorManager()
    caps = gm.capabilities()
    assert 'orders' in caps and 'tanks' in caps and 'vehicles' in caps
    d = gm.defaults()
    assert 'orders' in d
    gm.configure({'orders': {'rate_per_hour': 5}})
    p = gm.tick(0)
    assert 'orders' in p and 'tanks' in p and 'vehicles' in p and 'drivers' in p
