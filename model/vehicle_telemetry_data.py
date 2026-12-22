import json
import random
import time
from model.GeoLocation import GeoLocation
from senml import senml
import paho.mqtt.client as mqtt
from conf.mqtt_conf_param import MqttConfigurationParameters

def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))


class VehicleTelemetryData:

    def __init__(self):
        self.FuelLevel = 100.0
        self.geoLocation = GeoLocation(0.0, 0.0, 0.0)
        self.speedKmh = 0.0
        self.engineTemperature = 70.0
        self.brakeTemperature = 30.0
        self.tiresTemperature = 60.0
        self.tiresPressure = 22.0 #psi
        self.GForce = 0.0
        self.vibration = 0.0
        self.timestamp = int(time.time())

        self.mqtt_client = mqtt.Client()
        self.mqtt_client.on_connect = on_connect
        self.mqtt_client.connect(MqttConfigurationParameters.BROKER_ADDRESS, MqttConfigurationParameters.BROKER_PORT)

        self.mqtt_client.loop_start()

    def update_measurements(self):
        self.FuelLevel = self.FuelLevel - random.uniform(0.0, 0.5)
        if self.FuelLevel <= 0.5:
            self.FuelLevel = 100 #ipotizzo un rifornimento perchè un valore sotto lo 0/100 non si può :)
        self.timestamp = int(time.time())
        #Gps lo aggiorna da solo
        self.engineTemperature = 80 + random.uniform(0.0, 20.0)
        self.GForce = random.uniform(-5.0, 5.0)
        self.tiresTemperature = random.uniform(20.0, 25)
        #speed lo aggiorna da solo
        self.tiresPressure = 22 + random.uniform(0.5, 2)
        self.vibration = random.uniform(10, 30)
        #braketemp lo aggiorna da solo

    def to_senml(self):

        base_time = self.timestamp

        records = [
            senml.SenMLMeasurement(name="FuelLevel", value=self.FuelLevel, time=base_time),
            senml.SenMLMeasurement(name="Latitude", value=self.geoLocation.latitude, time=base_time),
            senml.SenMLMeasurement(name="Longitude", value=self.geoLocation.longitude, time=base_time),
            senml.SenMLMeasurement(name="Altitude", value=self.geoLocation.altitude, time=base_time),
            senml.SenMLMeasurement(name="SpeedKmh", value=self.speedKmh, time=base_time),
            senml.SenMLMeasurement(name="EngineTemperature", value=self.engineTemperature, time=base_time),
            senml.SenMLMeasurement(name="BrakeTemperature", value=self.brakeTemperature, time=base_time),
            senml.SenMLMeasurement(name="TiresTemperature", value=self.tiresTemperature, time=base_time),
            senml.SenMLMeasurement(name="TiresPressure", value=self.tiresPressure, time=base_time),
            senml.SenMLMeasurement(name="GForce", value=self.GForce, time=base_time),
            senml.SenMLMeasurement(name="Vibration", value=self.vibration, time=base_time),
        ]

        pack = senml.SenMLDocument(records)

        return pack.to_json()

    def publish_data(self, pack, vehicle_id):
        target_topic = "{0}/{1}/{2}".format(
            MqttConfigurationParameters.VEHICLE_TOPIC,
            vehicle_id,
            MqttConfigurationParameters.VEHICLE_TELEMETRY_TOPIC)
        self.mqtt_client.publish(target_topic, str(pack), 0, False)
        #print(f"Telemetry Data Published: Topic: {target_topic} Payload: {pack}")

    def to_json(self):
        return json.dumps(self, default=lambda o: o.__dict__)