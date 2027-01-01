from backend.app.database.database import save_metric

SCENARIOS = {
    "network_latency": {"monitor_type":"tcp","target":"simulated://network-latency","status":"healthy","response_time_ms":420.0,"packet_loss_percent":0.0,"description":"Elevated TCP connection latency"},
    "packet_loss": {"monitor_type":"ping","target":"simulated://packet-loss","status":"failed","response_time_ms":310.0,"packet_loss_percent":8.0,"description":"Elevated packet loss and failed probe"},
    "api_degradation": {"monitor_type":"http","target":"simulated://api-degradation","status":"healthy","response_time_ms":2800.0,"packet_loss_percent":None,"description":"Slow API response"},
    "service_outage": {"monitor_type":"http","target":"simulated://service-outage","status":"failed","response_time_ms":None,"packet_loss_percent":None,"description":"Unavailable service endpoint"},
}

def run_scenario(name):
    if name not in SCENARIOS:
        raise ValueError("Unknown scenario. Choose: "+", ".join(SCENARIOS))
    item=SCENARIOS[name].copy()
    description=item.pop("description")
    saved=save_metric(**item,status=item["status"],details={"data_source":"simulated","scenario":name,"description":description})
    return {"scenario":name,"data_source":"simulated","description":description,"persisted":saved,"measurement":item}
