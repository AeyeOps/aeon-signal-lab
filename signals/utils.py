from typing import Tuple, List, Iterable
import random
import math

class RNG:
    def __init__(self, seed: int = 42):
        random.seed(seed)
        self._seed = seed
    def uniform(self, a: float, b: float) -> float:
        return random.uniform(a, b)
    def choice(self, items: Iterable):
        return random.choice(list(items))
    def normal(self, mu: float, sigma: float) -> float:
        u1, u2 = random.random(), random.random()
        z0 = math.sqrt(-2.0 * math.log(u1 + 1e-12)) * math.cos(2 * math.pi * u2)
        return mu + sigma * z0
    def poisson(self, lam: float) -> int:
        L = math.exp(-lam)
        k = 0
        p = 1.0
        while p > L:
            k += 1
            p *= random.random()
        return k - 1

class Geo:
    def __init__(self, rng: RNG):
        self.rng = rng
    def jitter(self, lat: float, lon: float, radius_km: float = 1.0) -> Tuple[float, float]:
        r = self.rng.uniform(0, radius_km) / 111.0
        theta = self.rng.uniform(0, 2*math.pi)
        return lat + r * math.cos(theta), lon + r * math.sin(theta)
    def bbox(self, lat_min: float, lon_min: float, lat_max: float, lon_max: float) -> Tuple[float, float]:
        return self.rng.uniform(lat_min, lat_max), self.rng.uniform(lon_min, lon_max)
    def ring(self, center_lat: float, center_lon: float, r_min_km: float, r_max_km: float) -> Tuple[float, float]:
        r = self.rng.uniform(r_min_km, r_max_km) / 111.0
        theta = self.rng.uniform(0, 2*math.pi)
        return center_lat + r * math.cos(theta), center_lon + r * math.sin(theta)
    def cluster(self, centers: List[Tuple[float, float]], radius_km: float = 2.0) -> Tuple[float, float]:
        lat, lon = random.choice(centers)
        return self.jitter(lat, lon, radius_km)

class Identity:
    FIRST = ["Alex","Sam","Jordan","Taylor","Casey","Riley"]
    LAST = ["Smith","Johnson","Lee","Patel","Garcia","Kim"]
    def __init__(self, rng: RNG):
        self.rng = rng
    def name(self) -> str:
        return f"{random.choice(self.FIRST)} {random.choice(self.LAST)}"
    def phone(self) -> str:
        return f"+1-{random.randint(200,999)}-{random.randint(200,999)}-{random.randint(1000,9999)}"
    def email(self, name: str | None = None) -> str:
        base = name or self.name().replace(" ", ".").lower()
        return f"{base}@example.com"
    def id(self, prefix: str = "id", n: int = 8) -> str:
        return f"{prefix}-{''.join(random.choice('abcdefghijklmnopqrstuvwxyz0123456789') for _ in range(n))}"
