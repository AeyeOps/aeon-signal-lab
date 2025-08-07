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
    d = {
        'id': row.get('AuftragID') or row.get('OrderID') or row.get('id'),
        'site_id': row.get('KundeID') or row.get('SiteID') or row.get('site_id'),
        'product': row.get('Produkt') or row.get('Product') or row.get('product'),
        'quantity': float(row.get('Menge') or row.get('Quantity') or row.get('quantity') or 0.0),
        'window': _window(row),
        'location': _loc(row),
    }
    if 'OrdersPriority' in row or 'priority' in row:
        d['priority'] = int(row.get('OrdersPriority') or row.get('priority') or 0)
    return d

def map_tank(row: Dict[str, Any]) -> Dict[str, Any]:
    d = {
        'site_id': row.get('KundeID') or row.get('SiteID') or row.get('site_id'),
        'product': row.get('Produkt') or row.get('Product') or row.get('product'),
        'level_pct': float(row.get('Fuellstand') or row.get('LevelPct') or row.get('level_pct') or 0.0),
        'burn_rate_per_hour': float(row.get('VerbrauchProStunde') or row.get('BurnRatePerHour') or row.get('burn_rate_per_hour') or 0.0),
        'critical_pct': float(row.get('CriticalPct') or row.get('critical_pct') or 10.0),
        'target_pct': float(row.get('TargetPct') or row.get('target_pct') or 80.0),
    }
    if 'capacity' in row or 'Capacity' in row:
        d['capacity'] = float(row.get('Capacity') or row.get('capacity'))
    return d

def map_vehicle(row: Dict[str, Any]) -> Dict[str, Any]:
    comp = {}
    for k,v in row.items():
        if str(k).startswith('Comp_'):
            comp[k.split('Comp_')[-1]] = float(v)
    d = {
        'id': row.get('FahrzeugID') or row.get('VehicleID') or row.get('id'),
        'compartments': comp or row.get('compartments', {}),
    }
    if 'LastProduct' in row or 'last_product' in row:
        d['last_product'] = row.get('LastProduct') or row.get('last_product')
    if 'MaxPayload' in row or 'max_payload_kg' in row:
        d['max_payload_kg'] = float(row.get('MaxPayload') or row.get('max_payload_kg'))
    if 'HoseCount' in row or 'hose_count' in row:
        d['hose_count'] = int(row.get('HoseCount') or row.get('hose_count'))
    if 'DischargeLPM' in row or 'discharge_lpm' in row:
        d['discharge_lpm'] = float(row.get('DischargeLPM') or row.get('discharge_lpm'))
    if 'AxleLimit' in row or 'axle_limit_kg' in row:
        d['axle_limit_kg'] = float(row.get('AxleLimit') or row.get('axle_limit_kg'))
    return d

def map_driver(row: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'id': row.get('FahrerID') or row.get('DriverID') or row.get('id'),
        'hours_remaining': float(row.get('HOS_Remaining') or row.get('hours_remaining') or 8.0),
    }

def map_terminal(row: Dict[str, Any]) -> Dict[str, Any]:
    hours = [{'start': int(row.get('OpenStart') or 0), 'end': int(row.get('OpenEnd') or 1440)}]
    inv = {}
    for k,v in row.items():
        if str(k).startswith('Inv_'):
            inv[k.split('Inv_')[-1]] = float(v)
    d = {
        'id': row.get('TerminalID') or row.get('id'),
        'hours': hours,
        'price_index': float(row.get('Price') or row.get('price_index') or 0.0),
        'queue': float(row.get('Queue') or row.get('queue') or 0.0),
        'service_level': float(row.get('ServiceLevel') or row.get('service_level') or 1.0),
    }
    if inv:
        d['inventory'] = inv
    return d
