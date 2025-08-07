from typing import Tuple
import os
import math

class ETAServiceClient:
    def __init__(self):
        self.speed_kmph = float(os.environ.get("AEO_SPEED_KMPH", "50"))
    def time_min(self, a: Tuple[float,float], b: Tuple[float,float]) -> float:
        lat1, lon1 = a
        lat2, lon2 = b
        R = 6371.0
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        sa = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(sa), math.sqrt(1-sa))
        km = R * c
        return (km / max(self.speed_kmph, 1e-6)) * 60.0
