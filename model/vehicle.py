import json
from model.vehicle_actuations import VehicleActuations
from model.vehicle_descriptor import VehicleDescriptor
from model.vehicle_telemetry_data import VehicleTelemetryData

class Vehicle:
    def __init__(self, uuid, manufacturer, model, driverId):
        self.descriptor = VehicleDescriptor(uuid, manufacturer, model, driverId)
        self.telemetry_data = VehicleTelemetryData()
        self.actuations = VehicleActuations()

    def to_json(self):
        # Combina le rappresentazioni JSON delle sottoclassi
        return json.dumps({
            'descriptor': json.loads(self.descriptor.to_json()),
            'telemetry_data': json.loads(self.telemetry_data.to_json()),
            'actuations': json.loads(self.actuations.to_json())
        })