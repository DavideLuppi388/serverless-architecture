import requests
import json
import redis

r = redis.Redis(host='redis', port=6379, db=0)

#ENGINE COOLING DOWN fission function with timer trigger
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
    
def get_percentage(value):
    if value >= 80 and value < 85:
        return "0"
    elif value >= 85 and value < 90:
        return "20"
    elif value >= 90 and value < 95:
        return "40"
    elif value >= 95 and value < 100:
        return "60"
    elif value >= 100 and value < 105:
        return "80"
    elif value >= 105 and value < 110:
        return "100"
    else:
        return "100"
    

def main():
    
    url = 'http://10.0.2.15:5000/actuations/engineCoolingDown'
    
    engineCoolingDown = r.get("engineCoolingDown")
    if engineCoolingDown is None:
        # Initialize DRS in Redis if it's not set
        engineCoolingDown = '0'
        r.set('engineCoolingDown', engineCoolingDown)

    eng_temp = r.get('EngineTemperature')
    data_old = float(engineCoolingDown)

    print(f'---------------------------------------------------------------------------, {eng_temp}')

    data = float(get_percentage(float(eng_temp)))

    if data != data_old:
        do_post(url=url, data = {"value": data})
        r.set('engineCoolingDown', data)

    return 'fatto'

