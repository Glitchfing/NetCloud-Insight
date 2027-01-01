# NetCloud Insight

**Network & Cloud Infrastructure Monitoring and Operational Analytics Platform**

NetCloud Insight is an evolving IT-operations monitoring project. Its first implemented module performs live network diagnostics and exposes the results through a FastAPI REST API.

## Current implementation

### Network diagnostics
- DNS resolution and lookup duration
- TCP connection reachability and connection-establishment time
- ICMP ping statistics: sent, received, lost, packet-loss percentage, and min/max/average round-trip time (where the operating system provides parseable output)
- HTTP endpoint status code and end-to-end request duration

Measurements are collected at runtime. Results are not hardcoded. Network conditions, DNS caching, remote-server load, TLS negotiation, and local firewall policies can affect measurements.

### API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | API process health |
| GET | `/api/v1/network/diagnostics` | Run all network checks |
| GET | `/api/v1/network/dns` | DNS check |
| GET | `/api/v1/network/tcp` | TCP check |
| GET | `/api/v1/network/ping` | Ping check |
| GET | `/api/v1/network/http` | HTTP check |

The individual endpoints accept query parameters:
- DNS: `host`
- TCP: `host`, `port`
- Ping: `host`, `count`
- HTTP: `url`

## Technology
- Python 3.12+
- FastAPI and Uvicorn
- Requests
- Python standard library networking and subprocess modules

The dependency file also includes packages reserved for planned analytics, database, and AWS work. Those integrations are not implemented yet.

## Run locally (Windows PowerShell)

From the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn backend.app.main:app --reload
```

If Python 3.12 is not registered as `py -3.12` on your machine, use an installed compatible Python version.

Open:
- API root: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/health
- Interactive API docs: http://127.0.0.1:8000/docs

Run the network module directly:

```powershell
python -m backend.app.monitoring.network
```

## Notes and limitations
- Ping depends on the system ping utility and ICMP traffic being permitted. A blocked ping does not prove that a host or the internet is unavailable.
- Packet-loss and latency fields can be null if the local ping output format cannot be parsed.
- TCP latency here measures connection establishment, not application response time.
- HTTP duration measures the complete request round trip, not just server processing time.
- The current API runs checks on demand. It does not yet schedule continuous polling or persist historical metrics.
- AWS/CloudWatch collection, PostgreSQL persistence, Prometheus/Grafana, alerting, event correlation, and anomaly detection are planned and are not claimed as completed.

## Roadmap
1. Add tests and more robust platform-specific ping parsing.
2. Add scheduled collection and PostgreSQL historical storage.
3. Add AWS CloudWatch integration.
4. Add threshold-based alerts and incident records.
5. Add operational analytics and anomaly detection.
6. Build monitoring visualizations and deployment documentation.

## Security
Do not commit credentials, access keys, local environment files, or production secrets. Use environment variables and an untracked `.env` file for local configuration.
