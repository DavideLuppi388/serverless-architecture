# Serverless Architecture – Vehicle Telemetry and Actuation (Monza)

Code of the bachelor's thesis *"Progettazione e Implementazione di Architetture Serverless in Scenari di Edge Computing"* (Design and Implementation of Serverless Architectures in Edge Computing Scenarios), University of Modena and Reggio Emilia, A.Y. 2023-2024. The full thesis (in Italian) is in [`docs/Tesi_DavideLuppi.pdf`](docs/Tesi_DavideLuppi.pdf); the use case is described in Chapter 4.

The use case emulates a **Formula 1 car** driving around the Monza circuit. An emulator generates telemetry and sends it over **MQTT** to a chain of **[Fission](https://fission.io/) serverless functions** running on Kubernetes. The functions store the data in **Redis** and automatically decide on actuations (DRS, ERS, EBS, engine cooling), which are sent back to the vehicle over HTTP.

## Architecture

```
Monza_emulator.py ──MQTT──► fission_mqtt_consumer.py ──HTTP──► senml2json ──► storeinredis ──► Redis
 (SenML telemetry)           (topic vehicle/<uuid>/telemetry)                                     │
        ▲                                                                                         │
        └──── POST /actuations/<type> (Flask :5000) ◄── timer functions: DRS, ERS, EBS, ENGINECOOLINGDOWN ◄┘
```

1. **`process/Monza_emulator.py`** – walks through the waypoints of `gpxfile/monza.gpx` (one per second), computes speed and brake temperature, generates random values for the other sensors and publishes a SenML packet over MQTT. It also runs a Flask server (port 5000) that receives actuation commands.
2. **`process/fission_mqtt_consumer.py`** – subscribes to `vehicle/uuid-1234/telemetry` and forwards every message to the `senml2json` Fission function.
3. **`fissionFunction/`**
   - `senml2json.py` (HTTP trigger) – converts SenML into a name→value dictionary and calls `storeinredis`.
   - `storeinredis.py` (HTTP trigger) – saves each measurement in Redis.
   - `DRS.py`, `ERS.py`, `EBS.py`, `ENGINECOOLINGDOWN.py` (timer triggers) – read Redis and, when needed, POST to the vehicle:
     - **DRS**: enabled inside the straight-line zones, defined as two lat/long rectangles.
     - **ERS**: enabled when `FuelLevel < 40`.
     - **EBS** (emergency brake): triggered when altitude > 0, tire pressure < 22, engine temperature > 120 or vibration > 30.
     - **Engine cooling**: percentage (0–100%) based on engine temperature.
4. **`model/`** – `Vehicle`, `VehicleDescriptor`, `VehicleTelemetryData`, `VehicleActuations` and `GeoLocation` classes.
5. **`utils/util.py`** – target speed computed from the Menger curvature of the waypoints (polynomial inspired by Formula Student) and a simple brake temperature model.
6. **`conf/mqtt_conf_param.py`** – MQTT broker settings (default `127.0.0.1:1883`).
7. **`fission.txt`** – notes with the Fission/Docker commands used: timers, HTTP triggers, dependencies.

## Results reported in the thesis

Function metrics were collected with Prometheus and Grafana (thesis section 4.3): function overhead dropped from about 1 s at start-up (cold start) to nearly zero after about a minute, no new errors appeared during monitoring, the `drs` function recorded no cold starts, and total invocations grew steadily. These results come from the thesis, not from the checks described below.

## Requirements

- Python 3.9+ and `pip install -r requirements.txt`
- An MQTT broker (e.g. Mosquitto) on `127.0.0.1:1883`
- Redis reachable with the hostname `redis` (e.g. a Docker container or a Kubernetes Service)
- A Kubernetes cluster with Fission (e.g. Minikube) for the serverless functions

## Running

```bash
pip install -r requirements.txt
mosquitto &                                     # MQTT broker
docker run -d --name redis -p 6379:6379 redis   # plus a "redis" hostname alias on your network

python process/Monza_emulator.py          # emulator + actuation API (port 5000)
python process/fission_mqtt_consumer.py   # MQTT -> Fission bridge
```

Deploy the functions (see `fission.txt` for details, including the Python environment with `redis`/`requests`):

```bash
fission function create --name senml2json --env python --code fissionFunction/senml2json.py
fission function create --name storeinredis --env python --code fissionFunction/storeinredis.py
fission httptrigger create --url /senml2json --method POST --function senml2json --name senml2json
fission httptrigger create --url /storeinredis --method POST --function storeinredis --name storeinredis

fission function create --name drs --env python --code fissionFunction/DRS.py
fission timer create --name drs-timer --function drs --cron "*/1 * * * * *"
# same for ERS, EBS, ENGINECOOLINGDOWN
```

## Configuration to adapt

Some addresses are hard-coded for the original setup and must be changed for yours:

| Value | File |
|---|---|
| `192.168.49.2:31314` (Fission router) | `process/fission_mqtt_consumer.py`, `fissionFunction/senml2json.py` |
| `10.0.2.15:5000` (emulator host) | `fissionFunction/DRS.py`, `ERS.py`, `EBS.py`, `ENGINECOOLINGDOWN.py` |
| `redis` (Redis host) | emulator and functions |

## Verification status

Checked in an isolated environment (no Kubernetes, Fission or MQTT broker): dependencies install, modules import, speed (80–350 km/h) and brake temperature computation over the 1159 waypoints works, SenML serialization is correct, and the actuation functions' logic behaves as expected. **The full MQTT → Fission → Redis flow has not been tested**, as it needs the infrastructure above.

Notes: `paho-mqtt<2` is required (the code calls `mqtt.Client()` without an API version). The `senml` package depends on `cbor`, which may fail to build on recent Python versions; in that case use `pip install --no-deps senml` plus `cbor2`.
