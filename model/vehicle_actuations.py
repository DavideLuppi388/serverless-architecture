import json

class VehicleActuations:

    def __init__(self):
        self.EBS = False
        self.DRS = False
        self.engineCoolingDown = 0.0
        self.ERS = False

    def to_json(self):
        return json.dumps(self, default=lambda o: o.__dict__)