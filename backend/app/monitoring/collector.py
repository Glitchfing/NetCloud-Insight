from backend.app.monitoring.network import run_network_diagnostics
from backend.app.database.database import save_metric


def collect_and_store_network_metrics():
    results = run_network_diagnostics()
    saved = 0
    for monitor_type, result in results.items():
        target = result.get("host") or result.get("url") or "unknown"
        response_time = result.get("response_time_ms", result.get("latency_ms", result.get("latency_avg_ms")))
        stored = save_metric(
            monitor_type=monitor_type,
            target=str(target),
            status=result.get("status", "unknown"),
            response_time_ms=response_time,
            packet_loss_percent=result.get("packet_loss_percent"),
            status_code=result.get("status_code"),
            details=result,
        )
        saved += int(stored)
    return {"results": results, "persisted": saved, "database_configured": saved > 0}
