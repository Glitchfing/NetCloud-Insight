from sqlalchemy import text
from backend.app.database.database import engine, initialize_database


def list_incidents(limit=100):
    if engine is None:
        return []
    initialize_database()
    with engine.connect() as connection:
        rows = connection.execute(text("""
            SELECT id, title, description, severity, status, source,
                   created_at, updated_at, resolved_at
            FROM incidents ORDER BY created_at DESC LIMIT :limit
        """), {"limit": limit}).mappings().all()
    return [dict(row) for row in rows]


def create_incident(title, description="", severity="warning", source="manual"):
    if engine is None:
        raise RuntimeError("PostgreSQL is not configured.")
    initialize_database()
    with engine.begin() as connection:
        row = connection.execute(text("""
            INSERT INTO incidents (title, description, severity, source)
            VALUES (:title, :description, :severity, :source)
            RETURNING id, title, description, severity, status, source,
                      created_at, updated_at, resolved_at
        """), {"title": title, "description": description,
               "severity": severity, "source": source}).mappings().one()
    return dict(row)


def update_incident(incident_id, status):
    if engine is None:
        raise RuntimeError("PostgreSQL is not configured.")
    if status not in {"open", "acknowledged", "resolved"}:
        raise ValueError("status must be open, acknowledged or resolved")
    initialize_database()
    with engine.begin() as connection:
        row = connection.execute(text("""
            UPDATE incidents SET status=:status, updated_at=NOW(),
                resolved_at=CASE WHEN :status='resolved' THEN NOW() ELSE NULL END
            WHERE id=:incident_id
            RETURNING id, title, description, severity, status, source,
                      created_at, updated_at, resolved_at
        """), {"status": status, "incident_id": incident_id}).mappings().first()
    return dict(row) if row else None
