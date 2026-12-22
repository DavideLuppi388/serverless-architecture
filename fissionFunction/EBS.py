import requests
import json
import redis

r = redis.Redis(host='redis', port=6379, db=0)

#EBS fission function with timer trigger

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
    
def critic(alt, tire, eng, vib):
    if float(alt) > 0 or float(tire) < 22 or float(eng) > 120 or float(vib) > 30:
        return True
  
def main():
    
    url = 'http://10.0.2.15:5000/actuations/EBS'
    data_true = {"value": True}
    data_false = {"value": False}
    
    ebs = r.get("EBS")
    if ebs is None:
        # Initialize DRS in Redis if it's not set
        ebs = '0'
        r.set('EBS', ebs)
    alt = r.get('Altitude')
    tire_pres = r.get('TiresPressure')
    eng_temp = r.get('EngineTemperature')
    vib = r.get('Vibration')

    print(f'---------------------------------------------------------------------------{alt}, {tire_pres}, {eng_temp}, {vib}')

    if critic(alt, tire_pres, eng_temp, vib):
        if int(ebs) == 0:
            do_post(url=url, data=data_true)
            r.set('EBS', '1')


    return 'fatto'