from typing import Tuple, Dict
import math

class DistanceCache:
    def __init__(self, speed_kmph: float = 50.0):
        self.speed_kmph = speed_kmph
        self._km: Dict[Tuple[Tuple[float,float], Tuple[float,float]], float] = {}
        self._time: Dict[Tuple[Tuple[float,float], Tuple[float,float]], float] = {}

    def _h(self, a: Tuple[float,float], b: Tuple[float,float]) -> float:
        (lat1,lon1),(lat2,lon2)=a,b
        R=6371.0
        dlat=math.radians(lat2-lat1); dlon=math.radians(lon2-lon1)
        sa=math.sin(dlat/2)**2+math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
        return 2*R*math.atan2(math.sqrt(sa), math.sqrt(1-sa))

    def km(self, a: Tuple[float,float], b: Tuple[float,float]) -> float:
        key=(a,b)
        if key not in self._km:
            self._km[key]=self._h(a,b)
        return self._km[key]

    def time_min(self, a: Tuple[float,float], b: Tuple[float,float]) -> float:
        key=(a,b)
        if key not in self._time:
            km = self.km(a,b)
            self._time[key] = (km / max(1e-6, self.speed_kmph)) * 60.0
        return self._time[key]
