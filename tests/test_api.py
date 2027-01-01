from fastapi.testclient import TestClient
from backend.app.main import app

client=TestClient(app)

def test_root():
    response=client.get("/")
    assert response.status_code==200
    assert response.json()["project"]=="NetCloud Insight"

def test_health():
    response=client.get("/health")
    assert response.status_code==200
    assert response.json()["status"]=="healthy"

def test_database_health_is_graceful_without_env(monkeypatch):
    from backend.app import main
    monkeypatch.setattr(main,"database_configured",lambda:False)
    response=client.get("/health/database")
    assert response.status_code==200
    assert response.json()["status"]=="not_configured"

def test_cloud_is_explicitly_unconfigured_without_instance(monkeypatch):
    from backend.app import cloud
    monkeypatch.delenv("AWS_INSTANCE_ID",raising=False)
    response=client.get("/api/v1/cloud/metrics")
    assert response.status_code==200
    assert response.json()["status"]=="not_configured"

def test_analytics_handles_missing_database(monkeypatch):
    from backend.app import analytics
    monkeypatch.setattr(analytics,"engine",None)
    response=client.get("/api/v1/analytics/summary")
    assert response.status_code==200
    assert response.json()["status"]=="database_unavailable"

def test_http_endpoint_rejects_non_http_url():
    response=client.get("/api/v1/network/http",params={"url":"file:///etc/passwd"})
    assert response.status_code==422

def test_incident_rejects_invalid_severity():
    response=client.post("/api/v1/incidents",json={"title":"Test incident","severity":"urgent"})
    assert response.status_code==422
