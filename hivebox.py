"""return version and tempreture"""
import os
import json
import datetime as dt
import requests
import valkey
from flask import Flask
from prometheus_flask_exporter import PrometheusMetrics
from project import VERSION

app = Flask(__name__)
metrics = PrometheusMetrics(app)
valkey_host = os.getenv("VALKEY_HOST", default="localhost")
client = valkey.Valkey(host=valkey_host, port=6379, decode_responses=True)
@app.route("/version")
def print_version():
    """"return version"""
    return {"version":VERSION}

@app.route("/temperature")
def print_temperature():
    """ Get Tempreture from sensor"""
    cached = client.get("avg_fresh_sensors:status")
    if cached is not None:
        return json.loads(cached)
    fresh_sensors = []
    sensebox_ids = os.getenv("SENSEBOX_IDS",default="5eba5fbad46fb8001b799786,"
    "5c21ff8f919bf8001adf2488,"
    "5ade1acf223bd80019a1011c").split(',')
    for sensebox_id in sensebox_ids :
        try:
            r = requests.get('https://api.opensensemap.org/boxes/' + sensebox_id, timeout=20)
        except requests.RequestException:
            continue
        data = r.json()
        for sensor in data['sensors']:
            if sensor.get('title') == 'Temperatur':

                now = dt.datetime.now(tz=dt.UTC)
                last_measurement = dt.datetime.fromisoformat(sensor['lastMeasurement']['createdAt'])
                reading = now - last_measurement

                if reading < dt.timedelta(hours=1) :
                    fresh_sensors.append(float(sensor['lastMeasurement']['value']))

    if fresh_sensors :
        avg_fresh_sensors = sum(fresh_sensors)/ len(fresh_sensors)
        int_temperature = int(avg_fresh_sensors )
        status = ""
        if int_temperature <= 10:
            status = "Too Cold"
        elif 10 < int_temperature <37:
            status = "Good"
        elif int_temperature >= 37:
            status = "Too Hot"
        result= {"temperature":avg_fresh_sensors,"status":status}
        client.set("avg_fresh_sensors:status",json.dumps(result), ex=300)
        return result
    return {"temperature":"No fresh temperature data available"}
