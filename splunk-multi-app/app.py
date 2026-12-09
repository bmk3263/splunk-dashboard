import os
import time
import random
import json
import urllib.request

HEC_URL = "http://splunk:8088/services/collector/event"
HEC_TOKEN = "11111111-1111-1111-1111-111111111111"
SERVICE_NAME = os.environ.get("SERVICE_NAME", "checkout-service")
HOST_NAME = os.environ.get("HOSTNAME", "ubuntu-container")

endpoints_map = {
    "checkout-service": ["/api/login", "/api/orders", "/api/checkout", "/health"],
    "payment-service": ["/pay/card", "/pay/upi", "/pay/refund", "/pay/status"]
}

endpoints = endpoints_map.get(SERVICE_NAME, ["/api/v1/data"])
statuses = [200, 200, 200, 201, 400, 404, 500]

print(f"Starting {SERVICE_NAME} on {HOST_NAME}...", flush=True)
while True:
    endpoint = random.choice(endpoints)
    status = random.choice(statuses)
    latency_ms = random.randint(15, 120) if status < 400 else random.randint(250, 1500)
    level = "ERROR" if status >= 500 else ("WARN" if status >= 400 else "INFO")

    payload = {
        "sourcetype": "_json",
        "index": "main",
        "host": HOST_NAME,
        "event": {
            "service": SERVICE_NAME,
            "pod": HOST_NAME,
            "level": level,
            "endpoint": endpoint,
            "status_code": status,
            "response_time_ms": latency_ms
        }
    }

    req = urllib.request.Request(
        HEC_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Splunk {HEC_TOKEN}",
            "Content-Type": "application/json"
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            print(f"[{SERVICE_NAME}] Sent {endpoint} -> {status} (HEC {resp.status})", flush=True)
    except Exception as e:
        print(f"[{SERVICE_NAME}] Waiting for Splunk: {e}", flush=True)

    time.sleep(2)
