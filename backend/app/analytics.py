from sqlalchemy import text
from backend.app.database.database import engine


def get_analytics_summary():
    if engine is None:
        return {"status": "database_unavailable", "message": "Configure PostgreSQL to view historical analytics.", "total_samples": 0, "by_type": [], "availability": []}
    with engine.connect() as connection:
        total = connection.execute(text("SELECT COUNT(*) FROM monitoring_metrics")).scalar_one()
        by_type = connection.execute(text("""
            SELECT monitor_type, COUNT(*) AS samples,
                   COUNT(*) FILTER (WHERE status = 'healthy') AS healthy,
                   COUNT(*) FILTER (WHERE status <> 'healthy') AS unhealthy,
                   ROUND(AVG(response_time_ms)::numeric, 2) AS avg_response_time_ms
            FROM monitoring_metrics GROUP BY monitor_type ORDER BY monitor_type
        """)).mappings().all()
        availability = connection.execute(text("""
            SELECT monitor_type, target,
                   COUNT(*) AS samples,
                   ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'healthy') /
                         NULLIF(COUNT(*), 0), 2) AS availability_percent
            FROM monitoring_metrics
            WHERE recorded_at >= NOW() - INTERVAL '24 hours'
            GROUP BY monitor_type, target ORDER BY monitor_type, target
        """)).mappings().all()
    return {
        "status": "available",
        "total_samples": total,
        "by_type": [dict(row) for row in by_type],
        "availability_24h": [dict(row) for row in availability],
    }


def get_recent_metrics(limit=100):
    if engine is None:
        return []
    with engine.connect() as connection:
        rows = connection.execute(text("""
            SELECT id, monitor_type, target, status, response_time_ms,
                   packet_loss_percent, status_code, details, recorded_at
            FROM monitoring_metrics ORDER BY recorded_at DESC LIMIT :limit
        """), {"limit": limit}).mappings().all()
    return [dict(row) for row in rows]
