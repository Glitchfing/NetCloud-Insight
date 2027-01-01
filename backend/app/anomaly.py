from backend.app.database.database import engine
from backend.app.incidents import create_incident
from sqlalchemy import text

THRESHOLDS = {"latency_ms": 250.0, "response_time_ms": 2000.0, "packet_loss_percent": 3.0}

def evaluate_recent_metrics():
    """Apply transparent operational thresholds to the latest stored measurements."""
    if engine is None:
        return {"status":"database_unavailable","alerts":[]}
    with engine.connect() as connection:
        rows=connection.execute(text("""SELECT DISTINCT ON (monitor_type,target)
            monitor_type,target,status,response_time_ms,packet_loss_percent,recorded_at
            FROM monitoring_metrics ORDER BY monitor_type,target,recorded_at DESC""")).mappings().all()
    alerts=[]
    for row in rows:
        reasons=[]
        if row["status"]!="healthy": reasons.append("latest check status is "+str(row["status"]))
        if row["response_time_ms"] is not None and row["response_time_ms"]>THRESHOLDS["response_time_ms"]:
            reasons.append("response time exceeded 2000 ms")
        if row["monitor_type"]=="tcp" and row["response_time_ms"] is not None and row["response_time_ms"]>THRESHOLDS["latency_ms"]:
            reasons.append("TCP connection latency exceeded 250 ms")
        if row["packet_loss_percent"] is not None and row["packet_loss_percent"]>THRESHOLDS["packet_loss_percent"]:
            reasons.append("packet loss exceeded 3%")
        if reasons:
            alerts.append({"monitor_type":row["monitor_type"],"target":row["target"],"severity":"critical" if row["status"]!="healthy" or (row["packet_loss_percent"] or 0)>3 else "warning","reasons":reasons,"recorded_at":row["recorded_at"].isoformat()})
    return {"status":"evaluated","thresholds":THRESHOLDS,"alert_count":len(alerts),"alerts":alerts}
