# app.py
import os, time, requests
from fastapi import FastAPI, Response
from prometheus_client import Gauge, Summary, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI()

WUG_URL  = os.getenv("WUG_URL", "https://wug-server/api/v1")
WUG_USER = os.getenv("WUG_USER", "apiuser")
WUG_PASS = os.getenv("WUG_PASS", "apipass")

scrape_seconds = Summary("wug_scrape_seconds", "Time spent scraping WUG")
device_status  = Gauge("wug_device_status", "1=Up, 0=Down", ["device","ip"])
alerts_total   = Gauge("wug_active_alerts", "Active alerts total")

def fetch_devices():
    r = requests.get(f"{WUG_URL}/devices", auth=(WUG_USER, WUG_PASS), timeout=15, verify=False)
    r.raise_for_status()
    return r.json().get("devices", [])

def fetch_alerts():
    r = requests.get(f"{WUG_URL}/alerts/active", auth=(WUG_USER, WUG_PASS), timeout=15, verify=False)
    r.raise_for_status()
    return r.json().get("alerts", [])

@scrape_seconds.time()
def collect():
    # clear old labelsets to avoid stale cardinality
    device_status.clear()
    alerts_total.set(0)

    devices = fetch_devices()
    for d in devices:
        up = 1 if str(d.get("status","")).lower() == "up" else 0
        device_status.labels(device=d.get("name","unknown"), ip=d.get("ip","")).set(up)

    alerts_total.set(len(fetch_alerts()))

@app.get("/metrics")
def metrics():
    try:
        collect()
    except Exception:
        # Fail "open": still expose registry so Prometheus doesn't break
        pass
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)