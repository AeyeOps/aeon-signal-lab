from signals.provider import list_generators, get
import signals.orders  # register
import signals.tanks
import signals.vehicles

def test_generators_register_and_sample():
    gens = list_generators()
    assert 'orders' in gens and 'tanks' in gens and 'vehicles' in gens
    o = get('orders').sample(0)
    t = get('tanks').sample(0)
    v = get('vehicles').sample(0)
    assert 'orders' in o and 'tanks' in t and 'vehicles' in v and 'drivers' in v
