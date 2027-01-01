from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.analytics import get_analytics_summary, get_recent_metrics
from backend.app.anomaly import evaluate_recent_metrics
from backend.app.cloud import get_cloud_metrics
from backend.app.database.database import database_configured, initialize_database, test_database_connection
from backend.app.incidents import create_incident, list_incidents, update_incident
from backend.app.monitoring.collector import collect_and_store_network_metrics
from backend.app.simulator import run_scenario
from backend.app.monitoring.network import check_dns, check_http, check_ping, check_tcp, run_network_diagnostics

app = FastAPI(title="NetCloud Insight API",
    description="Network, cloud infrastructure and operational intelligence for IT operations.",
    version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class IncidentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = ""
    severity: str = "warning"
    source: str = "manual"

class IncidentUpdate(BaseModel):
    status: str

@app.on_event("startup")
def startup():
    if database_configured():
        initialize_database()

@app.get("/")
def home():
    return {"project":"NetCloud Insight","status":"operational","version":app.version,"docs":"/docs"}

@app.get("/health")
def health():
    return {"status":"healthy","timestamp":datetime.now(timezone.utc).isoformat()}

@app.get("/health/database")
def database_health():
    if not database_configured():
        return {"status":"not_configured","message":"Set DB_* variables in the project-root .env file."}
    try:
        return {"status":"connected","database":test_database_connection()}
    except Exception as error:
        return {"status":"disconnected","message":str(error)}

@app.get("/api/v1/network/diagnostics")
def network_diagnostics():
    return run_network_diagnostics()

@app.post("/api/v1/network/collect")
def collect_network():
    return collect_and_store_network_metrics()

@app.get("/api/v1/network/dns")
def dns_monitor(host: str = Query(default="google.com",min_length=1,max_length=253)):
    return check_dns(host=host)

@app.get("/api/v1/network/tcp")
def tcp_monitor(host: str = Query(default="google.com",min_length=1),port: int = Query(default=443,ge=1,le=65535)):
    return check_tcp(host=host,port=port)

@app.get("/api/v1/network/ping")
def ping_monitor(host: str = Query(default="8.8.8.8",min_length=1),count: int = Query(default=4,ge=1,le=10)):
    return check_ping(host=host,count=count)

@app.get("/api/v1/network/http")
def http_monitor(url: str = Query(default="https://www.google.com",min_length=8)):
    if not url.startswith(("http://","https://")):
        raise HTTPException(status_code=422,detail="URL must start with http:// or https://")
    return check_http(url=url)

@app.post("/api/v1/simulations/{scenario}")
def simulate_failure(scenario: str):
    try:
        return run_scenario(scenario)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.get("/api/v1/cloud/metrics")
def cloud_metrics():
    return get_cloud_metrics()

@app.get("/api/v1/analytics/summary")
def analytics_summary():
    return get_analytics_summary()

@app.get("/api/v1/alerts/evaluate")
def evaluate_alerts():
    return evaluate_recent_metrics()


@app.get("/api/v1/analytics/metrics")
def recent_metrics(limit: int = Query(default=100,ge=1,le=1000)):
    return {"items":get_recent_metrics(limit)}

@app.get("/api/v1/incidents")
def incidents(limit: int = Query(default=100,ge=1,le=500)):
    return {"items":list_incidents(limit)}

@app.post("/api/v1/incidents",status_code=201)
def add_incident(payload: IncidentCreate):
    if payload.severity not in {"info","warning","critical"}:
        raise HTTPException(status_code=422,detail="severity must be info, warning or critical")
    try:
        return create_incident(payload.title,payload.description,payload.severity,payload.source)
    except RuntimeError as error:
        raise HTTPException(status_code=503,detail=str(error))

@app.patch("/api/v1/incidents/{incident_id}")
def change_incident(incident_id: int,payload: IncidentUpdate):
    try:
        incident=update_incident(incident_id,payload.status)
    except (RuntimeError,ValueError) as error:
        raise HTTPException(status_code=400,detail=str(error))
    if incident is None:
        raise HTTPException(status_code=404,detail="Incident not found")
    return incident
