import requests
import json
import redis

#DRS fission function with trigger timer

def is_within_bounds(lat, long, lat_min, lat_max, long_min, long_max):
        return lat_min <= lat <= lat_max and long_min <= long <= long_max

rect1 = (37.16240030716261, 105.7924885953511, 0.4308489469803266, 6.710908827715585) #DRS ZONES lat and long 1
rect2 = (96.11198031123598,137.7896015092504, 34.361048682232,88.87180510131029) #DRS ZONES lat and long 2
r = redis.Redis(host='redis', port=6379, db=0)

def do_post(url, data):
    try:
        resp = requests.post(
            url=url,
            headers={'Content-Type': 'application/json'},  # Imposta l'intestazione Content-Type
            data=json.dumps(data)  # Serializza i dati in JSON
        )

        return f'{resp.text}'
    except requests.RequestException as e:
        return f'Exception: {str(e)}'
     

def main():
    
    url = 'http://10.0.2.15:5000/actuations/DRS'
    data_true = {"value": True}
    data_false = {"value": False}

    lat = r.get("Latitude")
    long = r.get("Longitude")
    drs = r.get("DRS")
    if drs is None:
        # Initialize DRS in Redis if it's not set
        drs = '0'
        r.set('DRS', drs)
    print(f'---------------------------------------------------------------------------{lat}, {long}, {drs}')

    if (is_within_bounds(float(lat),float(long), *rect1) or
        is_within_bounds(float(lat),float(long), *rect2)):
        if int(drs) == 0:
            do_post(url, data_true)
            r.set('DRS', '1')
    else:
        if int(drs) == 1:
            do_post(url, data_false)
            r.set('DRS', '0')

    return 'fatto'
