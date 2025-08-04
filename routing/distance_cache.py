from typing import Tuple, Dict
import math

class DistanceCache:
    def __init__(self):
        self._d: Dict[Tuple[Tuple[float,float], Tuple[float,float]], float] = {}

    def _h(self, a: Tuple[float,float], b: Tuple[float,float]) -> float:
        (lat1,lon1),(lat2,lon2)=a,b
        R=6371.0
        dlat=math.radians(lat2-lat1); dlon=math.radians(lon2-lon1)
        sa=math.sin(dlat/2)**2+math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
        return 2*R*math.atan2(math.sqrt(sa), math.sqrt(1-sa))

    def km(self, a: Tuple[float,float], b: Tuple[float,float]) -> float:
        key=(a,b)
        if key not in self._d:
            self._d[key]=self._h(a,b)
        return self._d[key]
