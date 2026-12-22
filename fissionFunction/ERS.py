import requests
import json
import redis

r = redis.Redis(host='redis', port=6379, db=0)

#ERS fission function with trigger timer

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
    
    url = 'http://10.0.2.15:5000/actuations/ERS'
    data_true = {"value": True}
    data_false = {"value": False}
    
    ers = r.get("ERS")
    if ers is None:
        # Initialize DRS in Redis if it's not set
        ers = '0'
        r.set('ERS', ers)

    FuelLevel = r.get('FuelLevel')

    print(f'---------------------------------------------------------------------------, {FuelLevel}')

    if float(FuelLevel) < 40:
        if int(ers) == 0:
            do_post(url, data_true)
            r.set('ERS', '1')
    else:
        if int(ers) == 1:
            do_post(url, data_false)
            r.set('ERS', '0')

    return 'fatto'