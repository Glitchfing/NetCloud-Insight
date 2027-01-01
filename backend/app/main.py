from datetime import datetime, timezone
from backend.app.database.database import test_database_connection

from fastapi import FastAPI, Query




from backend.app.monitoring.network import (
    check_dns,
    check_http,
    check_ping,
    check_tcp,
    run_network_diagnostics,
)

app = FastAPI(
    title="NetCloud Insight API",
    description="Network and Cloud Infrastructure Monitoring and Operational Analytics Platform",
    version="0.1.0",
)


@app.get("/")
def home():
    return {
        "project": "NetCloud Insight",
        "message": "Monitoring API is running",
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/v1/network/diagnostics")
def network_diagnostics():
    return run_network_diagnostics()


@app.get("/api/v1/network/dns")
def dns_monitor(host: str = Query(default="google.com", min_length=1)):
    return check_dns(host=host)


@app.get("/api/v1/network/tcp")
def tcp_monitor(
    host: str = Query(default="google.com", min_length=1),
    port: int = Query(default=443, ge=1, le=65535),
):
    return check_tcp(host=host, port=port)


@app.get("/api/v1/network/ping")
def ping_monitor(
    host: str = Query(default="8.8.8.8", min_length=1),
    count: int = Query(default=4, ge=1, le=10),
):
    return check_ping(host=host, count=count)


@app.get("/api/v1/network/http")
def http_monitor(url: str = Query(default="https://www.google.com", min_length=8)):
    return check_http(url=url)



@app.get("/health/database")
def database_health():
    try:
        database = test_database_connection()

        return {
            "status": "connected",
            "database": database
        }

    except Exception as error:
        return {
            "status": "disconnected",
            "error": str(error)
        }