import redis
import json
from flask import request

#Fission function with http trigger that store in redis the dict that arrive from the senl2json fission function

def main():

    msg = request.get_data()
    name_value_dict = dict(json.loads(msg.decode("utf-8").replace("'", '"')))
    print(f'{name_value_dict}')

    r = redis.Redis(host='redis', port=6379, db=0)

    # Salva ogni coppia chiave-valore su Redis
    for key, value in name_value_dict.items():
        r.set(key, value)

    return "dati salvati"
