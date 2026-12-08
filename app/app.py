import json, logging, os, random, sys, time, socket
import requests
from flask import Flask, jsonify, request, g
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

INSTANCE = socket.gethostname()


class JsonFormatter(logging.Formatter):
    def format(self, record):
        data = {
            "@timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "message": record.getMessage(),
            "instance": INSTANCE,
        }
        data.update(getattr(record, "extra_fields", {}))
        return json.dumps(data)


handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
log = logging.getLogger("app")
log.setLevel(logging.INFO)
log.addHandler(handler)

REQS = Counter("app_http_requests_total", "Total requests", ["method", "endpoint", "status"])
LAT = Histogram("app_http_request_duration_seconds", "Latency", ["endpoint"])

app = Flask(__name__)
ITEMS = [{"id": 1, "name": "demo"}]


def get_secret():
    """Lee el secreto desde Vault (nunca desde el repo)."""
    addr, token = os.getenv("VAULT_ADDR"), os.getenv("VAULT_TOKEN")
    if not addr or not token:
        return None
    try:
        r = requests.get(f"{addr}/v1/secret/data/app", headers={"X-Vault-Token": token}, timeout=3)
        r.raise_for_status()
        return r.json()["data"]["data"].get("API_KEY")
    except Exception as e:  # noqa
        log.error("No se pudo leer Vault", extra={"extra_fields": {"error": str(e)}})
        return None


@app.before_request
def start():
    g.t = time.time()


@app.after_request
def record(resp):
    ep = request.url_rule.rule if request.url_rule else "unknown"
    dur = time.time() - g.t
    REQS.labels(request.method, ep, resp.status_code).inc()
    LAT.labels(ep).observe(dur)
    if ep != "/metrics":
        log.info("request", extra={"extra_fields": {
            "method": request.method, "path": request.path,
            "status": resp.status_code, "duration_ms": round(dur * 1000, 2)}})
    return resp


@app.get("/")
def index():
    return jsonify(service="demo-app", version=os.getenv("APP_VERSION", "dev"), instance=INSTANCE)


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/secret-check")
def secret_check():
    # Solo confirma que el secreto fue obtenido; nunca lo expone.
    return jsonify(vault_secret_loaded=get_secret() is not None)


@app.get("/api/items")
def items():
    return jsonify(ITEMS)


@app.post("/api/items")
def add_item():
    body = request.get_json(silent=True) or {}
    item = {"id": len(ITEMS) + 1, "name": str(body.get("name", "sin-nombre"))[:50]}
    ITEMS.append(item)
    return jsonify(item), 201


@app.get("/slow")
def slow():
    time.sleep(random.uniform(0.5, 2))
    return jsonify(status="slow")


@app.get("/error")
def error():
    log.error("error simulado", extra={"extra_fields": {"simulated": True}})
    return jsonify(error="boom"), 500


@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}
