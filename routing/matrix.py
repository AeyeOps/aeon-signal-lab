from typing import Tuple, Dict
import math
from .distance_cache import DistanceCache
from providers.factory import load_runtime_config
class DistanceMatrix:
    def __init__(self, use_service: bool = False):
        cfg = load_runtime_config()
        eta_mode = cfg.get('providers', {}).get('eta', 'local_cache')
        use_service = use_service or (eta_mode == 'svc')
        self.cache = DistanceCache()
        self._km: Dict[Tuple[Tuple[float,float], Tuple[float,float]], float] = {}
        self._use_service = use_service
        try:
            if use_service:
                from .eta_service import ETAServiceClient
                self._svc = ETAServiceClient()
            else:
                self._svc = None
        except Exception:
            self._svc = None

    def km(self, a: Tuple[float,float], b: Tuple[float,float]) -> float:
        key=(a,b)
        if key not in self._km:
            (lat1,lon1),(lat2,lon2) = a,b
            R=6371.0
            dlat=math.radians(lat2-lat1); dlon=math.radians(lon2-lon1)
            sa=math.sin(dlat/2)**2+math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
            self._km[key]= 2*R*math.atan2(math.sqrt(sa), math.sqrt(1-sa))
        return self._km[key]

    def time_min(self, a: Tuple[float,float], b: Tuple[float,float], speed_kmph: float = 50.0) -> float:
        if getattr(self, '_svc', None):
            return self._svc.time_min(a,b)
        return self.cache.time_min(a,b)
