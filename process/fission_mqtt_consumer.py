import sys
import os
import requests

# Aggiungi la directory principale del progetto al PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


import paho.mqtt.client as mqtt
from conf.mqtt_conf_param import MqttConfigurationParameters
import httplib2

url = "http://192.168.49.2:31314/senml2json"

def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))

    device_info_topic = "vehicle/uuid-1234/telemetry"
    mqtt_client.subscribe(device_info_topic)

    print("Subscribed to: " + device_info_topic)

# Define a callback method to receive asynchronous messages
def on_message(client, userdata, message):
    message_payload = str(message.payload.decode("utf-8").replace("'", '"'))
    response = requests.post(url=url, data=message_payload)
    #print(message_payload)
    

mqtt_client = mqtt.Client()
mqtt_client.on_message = on_message
mqtt_client.on_connect = on_connect

mqtt_client.connect(MqttConfigurationParameters.BROKER_ADDRESS, MqttConfigurationParameters.BROKER_PORT)

mqtt_client.loop_forever()