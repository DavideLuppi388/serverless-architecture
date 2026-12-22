import json
from flask import request
import httplib2
import requests

FISSION_ROUTER = '192.168.49.2:31314'

#Fission function with http trigger that convert senml msg to json msg and create a dict

# URL of the Fission function
url = f'http://{FISSION_ROUTER}/storeinredis'


def main():

    msg = request.get_data()

    senmllist = json.loads(msg)
    # Crea un dizionario nome-valore
    name_value_dict = str({item['n']: item['v'] for item in senmllist})

    resp = requests.post(url=url, data=name_value_dict)

    print(f'{resp}')

    #return f'{name_value_dict}'

    return "fatto"
