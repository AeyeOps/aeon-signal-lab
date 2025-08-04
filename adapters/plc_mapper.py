from typing import Dict, Any

def _loc(row: Dict[str, Any]) -> Dict[str, float]:
    lat = row.get('Latitude') or row.get('lat') or row.get('LAT') or 0.0
    lon = row.get('Longitude') or row.get('lon') or row.get('LON') or 0.0
    return {'lat': float(lat), 'lon': float(lon)}

def _window(row: Dict[str, Any]) -> Dict[str, int]:
    s = row.get('LieferzeitVon') or row.get('window_start') or 0
    e = row.get('LieferzeitBis') or row.get('window_end') or 0
    return {'start': int(s), 'end': int(e)}

def map_order(row: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'id': row.get('AuftragID') or row.get('OrderID') or row.get('id'),
        'site_id': row.get('KundeID') or row.get('SiteID') or row.get('site_id'),
        'product': row.get('Produkt') or row.get('Product') or row.get('product'),
        'quantity': float(row.get('Menge') or row.get('Quantity') or row.get('quantity') or 0.0),
        'window': _window(row),
        'location': _loc(row),
    }

def map_tank(row: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'site_id': row.get('KundeID') or row.get('SiteID') or row.get('site_id'),
        'product': row.get('Produkt') or row.get('Product') or row.get('product'),
        'level_pct': float(row.get('Fuellstand') or row.get('LevelPct') or row.get('level_pct') or 0.0),
        'burn_rate_per_hour': float(row.get('VerbrauchProStunde') or row.get('BurnRatePerHour') or row.get('burn_rate_per_hour') or 0.0),
        'critical_pct': float(row.get('CriticalPct') or row.get('critical_pct') or 10.0),
        'target_pct': float(row.get('TargetPct') or row.get('target_pct') or 80.0),
    }

def map_vehicle(row: Dict[str, Any]) -> Dict[str, Any]:
    comp = {}
    for k,v in row.items():
        if str(k).startswith('Comp_'):
            comp[k.split('Comp_')[-1]] = float(v)
    return {
        'id': row.get('FahrzeugID') or row.get('VehicleID') or row.get('id'),
        'compartments': comp or row.get('compartments', {}),
    }

def map_driver(row: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'id': row.get('FahrerID') or row.get('DriverID') or row.get('id'),
        'hours_remaining': float(row.get('HOS_Remaining') or row.get('hours_remaining') or 8.0),
    }

def map_terminal(row: Dict[str, Any]) -> Dict[str, Any]:
    hours = [{'start': int(row.get('OpenStart') or 0), 'end': int(row.get('OpenEnd') or 1440)}]
    return {
        'id': row.get('TerminalID') or row.get('id'),
        'hours': hours,
        'price': float(row.get('Price') or 0.0),
        'queue': float(row.get('Queue') or 0.0),
        'service_level': float(row.get('ServiceLevel') or 1.0),
    }
