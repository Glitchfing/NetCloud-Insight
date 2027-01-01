# NetCloud Insight

**Network Monitoring · Cloud Infrastructure · Operational Data Analytics · IT Operations**

NetCloud Insight is an observability and operational-intelligence project for investigating network, cloud and application service health. It combines live network probes, optional AWS CloudWatch metrics, PostgreSQL history, threshold-based alerts, a labelled failure simulator, incident tracking and a React dashboard.

## What is implemented

### 1. Network intelligence
- DNS resolution and lookup duration.
- TCP connection reachability and connection-establishment latency.
- ICMP ping statistics and packet loss where the operating system permits parsing.
- HTTP endpoint status and round-trip duration.
- On-demand network collection with optional PostgreSQL persistence.

### 2. AWS CloudWatch
- Reads EC2 CPUUtilization, NetworkIn and NetworkOut from CloudWatch.
- Uses the standard AWS credential provider chain (environment credentials, shared profile or instance role).
- Requires `AWS_INSTANCE_ID` and `AWS_REGION`.
- Returns `not_configured` when AWS is not configured. It does not invent cloud metrics.

### 3. Operational analytics
- Stores measurements in PostgreSQL `monitoring_metrics`.
- Summarizes samples, healthy/unhealthy checks and average response time by monitor type.
- Calculates 24-hour availability by target.
- Returns recent stored measurements.

### 4. Threshold alerts
- Evaluates the latest stored checks against transparent latency, response-time and packet-loss thresholds.
- An anomaly/threshold breach is an investigation signal, not proof of root cause.
- Current implementation is rule-based; Isolation Forest is a future extension, not claimed as implemented.

### 5. Failure simulation
Four reproducible scenarios can insert **explicitly labelled simulated** records: network latency, packet loss, API degradation and service outage. These records use `simulated://` targets and include `data_source: simulated` in details. They are not live measurements.

### 6. Incident workflow
- Create incidents with info, warning or critical severity.
- List incidents and update them to open, acknowledged or resolved.
- Incidents are stored in PostgreSQL.

### 7. React dashboard
- Overview of network checks, AWS integration state, stored sample count and incidents.
- Network diagnostic results, CloudWatch values, analytics summaries and incident queue.
- Refreshes automatically every 60 seconds; API base URL can be configured with `VITE_API_URL`.

## Architecture

```text
Network probes (DNS / TCP / Ping / HTTP)       AWS CloudWatch (EC2)
                    |                                  |
                    +------------- FastAPI ------------+
                                   |
                         PostgreSQL persistence
                                   |
                 Analytics + threshold alert evaluation
                                   |
                   Incident tracking / REST API
                                   |
                         React + Vite dashboard
```

## Technology

- Python, FastAPI, Uvicorn
- PostgreSQL, SQLAlchemy, psycopg2
- Requests, socket, subprocess
- AWS boto3 / CloudWatch
- Pandas, NumPy, scikit-learn are available for planned extensions
- React, Vite, Lucide
- Pytest and GitHub Actions CI

## Local setup (Windows PowerShell)

Run commands from the repository root. Use one virtual environment consistently; this repository's recommended environment is `.venv` at the root.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set the PostgreSQL values. Do not commit `.env`.

```dotenv
DB_USER=postgres
DB_PASSWORD=your_local_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=netcloud_insight
AWS_REGION=ap-south-1
AWS_INSTANCE_ID=
```

Start the API:

```powershell
python -m uvicorn backend.app.main:app --reload
```

The API can start without PostgreSQL or AWS configured. Those features report their configuration state and become available when credentials and services are configured.

### PostgreSQL
Create the database once if it does not already exist:

```sql
CREATE DATABASE netcloud_insight;
```

The application creates its `monitoring_metrics` and `incidents` tables and indexes on startup when DB_* variables are configured.

### Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. If the API runs elsewhere, set `VITE_API_URL` before starting Vite.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | API health |
| GET | `/health/database` | PostgreSQL connection state |
| GET | `/api/v1/network/diagnostics` | Run live network checks |
| POST | `/api/v1/network/collect` | Run checks and store results |
| GET | `/api/v1/network/dns?host=google.com` | DNS check |
| GET | `/api/v1/network/tcp?host=google.com&port=443` | TCP check |
| GET | `/api/v1/network/ping?host=8.8.8.8&count=4` | Ping check |
| GET | `/api/v1/network/http?url=https://example.com` | HTTP check |
| GET | `/api/v1/cloud/metrics` | Recent AWS EC2 CloudWatch metrics |
| GET | `/api/v1/analytics/summary` | Historical analytics |
| GET | `/api/v1/analytics/metrics?limit=100` | Recent stored metrics |
| GET | `/api/v1/alerts/evaluate` | Evaluate stored metrics against thresholds |
| POST | `/api/v1/simulations/{scenario}` | Insert a labelled test scenario |
| GET | `/api/v1/incidents` | List incidents |
| POST | `/api/v1/incidents` | Create an incident |
| PATCH | `/api/v1/incidents/{id}` | Update incident status |

Available simulation names: `network_latency`, `packet_loss`, `api_degradation`, `service_outage`.

Example incident request:

```json
{
  "title": "Investigate API response degradation",
  "description": "Elevated response time observed in monitoring history.",
  "severity": "warning",
  "source": "network-monitor"
}
```

## Tests

Install test dependencies and run:

```powershell
python -m pip install httpx pytest
python -m pytest -q
```

GitHub Actions runs backend API tests and a frontend production build for pushes to main/build branches and pull requests.

## Data integrity and limitations

- Live network checks are real observations from the machine running the backend; results vary with network conditions and firewall policy.
- ICMP may be blocked. A failed ping alone does not prove a service is down.
- TCP latency measures connection establishment, not application processing time.
- HTTP duration measures the full request round trip.
- Cloud metrics are only returned when AWS credentials and an EC2 instance ID are configured.
- Simulated records are clearly labelled and must not be represented as real production telemetry.
- Availability is calculated from recorded checks, not from an independent synthetic SLA probe.
- Threshold alerts are simple rules. They do not establish root cause.
- Prometheus/Grafana dashboards, continuous scheduled collection, Isolation Forest, Power BI exports and distributed deployment remain future extensions.

## Security and cost

Never commit `.env`, AWS access keys, passwords or production secrets. Prefer an IAM role with least-privilege CloudWatch read permissions. AWS EC2, CloudWatch, S3, public IPv4 and related services may incur charges; review current AWS pricing and remove resources when finished.
