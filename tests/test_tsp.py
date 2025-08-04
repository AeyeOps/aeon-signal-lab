from routing.tsp import greedy_tsp

def test_tsp_respects_max_hours():
    pts = [{"lat":i*0.1, "lon":i*0.1} for i in range(10)]
    route = greedy_tsp(pts, start={"lat":0.0,"lon":0.0}, max_hours=0.01)
    assert route  # at least one
    total = sum(p['travel_hours'] for p in route)
    assert total <= 0.011
