import json
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")
Base = declarative_base()
engine = None
SessionLocal = None

required = ("DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME")
if all(os.getenv(key) for key in required):
    url = URL.create("postgresql+psycopg2", username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"], host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]), database=os.environ["DB_NAME"])
    engine = create_engine(url, pool_pre_ping=True, pool_size=5, max_overflow=10)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def database_configured():
    return engine is not None

def get_db():
    if SessionLocal is None:
        raise RuntimeError("Database is not configured. Copy .env.example to .env and set DB_* values.")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_database_connection():
    if engine is None:
        raise RuntimeError("Database is not configured. Set DB_USER, DB_PASSWORD, DB_HOST, DB_PORT and DB_NAME.")
    with engine.connect() as connection:
        return connection.execute(text("SELECT current_database()")).scalar_one()

def initialize_database():
    if engine is None:
        return False
    statements = [
        """CREATE TABLE IF NOT EXISTS monitoring_metrics (
        id BIGSERIAL PRIMARY KEY, monitor_type VARCHAR(30) NOT NULL,
        target VARCHAR(255) NOT NULL, status VARCHAR(20) NOT NULL,
        response_time_ms DOUBLE PRECISION, packet_loss_percent DOUBLE PRECISION,
        status_code INTEGER, details JSONB, recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW())""",
        "CREATE INDEX IF NOT EXISTS idx_metrics_recorded_at ON monitoring_metrics(recorded_at DESC)",
        "CREATE INDEX IF NOT EXISTS idx_metrics_type ON monitoring_metrics(monitor_type)",
        """CREATE TABLE IF NOT EXISTS incidents (
        id BIGSERIAL PRIMARY KEY, title VARCHAR(200) NOT NULL,
        description TEXT NOT NULL DEFAULT '', severity VARCHAR(20) NOT NULL DEFAULT 'warning',
        status VARCHAR(20) NOT NULL DEFAULT 'open', source VARCHAR(100) NOT NULL DEFAULT 'manual',
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        resolved_at TIMESTAMPTZ)""",
    ]
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
    return True

def save_metric(monitor_type, target, status, response_time_ms=None,
                packet_loss_percent=None, status_code=None, details=None):
    if engine is None:
        return False
    with engine.begin() as connection:
        connection.execute(text("""INSERT INTO monitoring_metrics
        (monitor_type,target,status,response_time_ms,packet_loss_percent,status_code,details)
        VALUES (:monitor_type,:target,:status,:response_time_ms,:packet_loss_percent,:status_code,CAST(:details AS JSONB))"""),
        {"monitor_type":monitor_type,"target":target,"status":status,
         "response_time_ms":response_time_ms,"packet_loss_percent":packet_loss_percent,
         "status_code":status_code,"details":json.dumps(details or {})})
    return True
