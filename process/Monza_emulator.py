import sys
import os

# Aggiungi la directory principale del progetto al PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import redis
import time
import paho.mqtt.client as mqtt
from model.GeoLocation import GeoLocation
from model.vehicle import Vehicle
import json
import gpxpy
import gpxpy.gpx
import threading
from conf.mqtt_conf_param import MqttConfigurationParameters
from utils.util import waypoint_speed, brake_temps
from flask import Flask, request, jsonify

app = Flask(__name__)

def is_within_bounds(lat, long, lat_min, lat_max, long_min, long_max):
        return lat_min <= lat <= lat_max and long_min <= long <= long_max
    

class GpxGeoLocation:

    def __init__(self, gpx_file_path):
        self.gpx_file_path = gpx_file_path
        self.tracks = None
        self.waypoints = None
        self.__init_track()
        self.current_location = None
        self.current_index = 0
        self.is_reverse = False
        self.velocità = waypoint_speed()
        self.brake_temperatures = brake_temps(self.velocità)

    def __init_track(self):

        print(f'Loading GPX Track: {self.gpx_file_path}')

        try:
            gpx_file = open(self.gpx_file_path, 'r')
            gpx = gpxpy.parse(gpx_file)
            self.tracks = gpx.tracks
            self.waypoints = gpx.waypoints

            #for w in self.waypoints[:180]:
             #   print(w.latitude, w.longitude)

        except Exception as err:
            print(f'Error reading target GPX File: {err}')

    def update_measurements(self):

        current_waypoint = self.waypoints[self.current_index]

        self.current_location = GeoLocation(current_waypoint.latitude,
                                            current_waypoint.longitude,
                                            current_waypoint.elevation)

        self.vel_act = self.velocità[self.current_index]
        self.brake_temp_act = self.brake_temperatures[self.current_index]

        #print(f'Current vel: {self.vel_act} - GeoLocation: {self.current_location.to_json()}')

        if self.current_index < len(self.waypoints) - 1:
            self.current_index += 1
        else:
            self.current_index = 0

        return self.current_location, self.vel_act, self.brake_temp_act

    def to_json(self):
        return json.dumps(self, default=lambda o: o.__dict__)

@app.route('/actuations/<actuation_type>', methods=['POST'])
def actuations(actuation_type):
    try:
        payload = request.json  # Assumi che i dati vengano inviati come JSON

        if actuation_type == 'ERS':
            vehicle.actuations.ERS = bool(payload['value'])
            response = f'set ERS on {vehicle.actuations.ERS}'
            print('ERS->', vehicle.actuations.ERS)
        elif actuation_type == 'DRS':
            vehicle.actuations.DRS = bool(payload['value'])
            response = f'set DRS on {vehicle.actuations.DRS}'
            print('DRS->', vehicle.actuations.DRS)
        elif actuation_type == 'EBS':
            vehicle.actuations.EBS = bool(payload['value'])
            response = f'set EBS on {vehicle.actuations.EBS}'
            print('EBS->', vehicle.actuations.EBS)
        elif actuation_type == 'engineCoolingDown':
            vehicle.actuations.engineCoolingDown = float(payload['value'])
            response = f'set engine Cooling Down at {vehicle.actuations.engineCoolingDown}%'
            print('engine Cooling Down->', vehicle.actuations.engineCoolingDown,'%')

        else:
            response = 'Unknown actuation type'

        return jsonify({"status": "success", "message": response})

    except Exception as err:
        return jsonify({"status": "error", "message": str(err)})

GpxGeoLocationDemo = GpxGeoLocation(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gpxfile", "monza.gpx"))
vehicle = Vehicle("uuid-1234", "Manufacturer", "Model X", "Driver-01")
mqtt_client = mqtt.Client()

def telemetry_update():
    while True:
        vehicle.telemetry_data.geoLocation, vehicle.telemetry_data.speedKmh, vehicle.telemetry_data.brakeTemperature =\
            GpxGeoLocationDemo.update_measurements()
        vehicle.telemetry_data.update_measurements()
        pack = vehicle.telemetry_data.to_senml()
        vehicle.telemetry_data.publish_data(pack, vehicle.descriptor.uuid)
        time.sleep(1)

def actuation_update():

    app.run(host='0.0.0.0', port=5000)

r = redis.Redis(host='redis', port=6379, db=0)
if __name__ == '__main__':

    #init redis actuations state
    r.set('DRS', str(0))
    r.set('ERS', str(0))
    r.set('EBS', str(0))
    r.set('engineCoolingDown', str(0))

    Flask_thread = threading.Thread(target=actuation_update)
    while_thread = threading.Thread(target=telemetry_update) #send with mqtt telemetry data to fission_mqtt_consumer.py that start the chain http trigger

    # Avvio dei thread
    Flask_thread.start()
    while_thread.start()






