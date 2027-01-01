
import socket
import time
import subprocess
import platform
import re
import requests

from datetime import datetime, timezone


def get_timestamp():
    return datetime.now(timezone.utc).isoformat()


def check_dns(host="google.com"):
    start = time.perf_counter()

    try:
        ip = socket.gethostbyname(host)
        duration = (time.perf_counter() - start) * 1000

        return {
            "host": host,
            "resolved_ip": ip,
            "response_time_ms": round(duration, 2),
            "status": "healthy",
            "timestamp": get_timestamp()
        }

    except socket.gaierror as error:
        return {
            "host": host,
            "status": "failed",
            "error": str(error),
            "timestamp": get_timestamp()
        }


def check_tcp(host="google.com", port=443):
    start = time.perf_counter()

    try:
        with socket.create_connection((host, port), timeout=5):
            duration = (time.perf_counter() - start) * 1000

            return {
                "host": host,
                "port": port,
                "latency_ms": round(duration, 2),
                "status": "healthy",
                "timestamp": get_timestamp()
            }

    except OSError as error:
        return {
            "host": host,
            "port": port,
            "status": "failed",
            "error": str(error),
            "timestamp": get_timestamp()
        }


def check_ping(host="8.8.8.8", count=4):
    system = platform.system().lower()

    command = (
        ["ping", "-n", str(count), host]
        if system == "windows"
        else ["ping", "-c", str(count), host]
    )

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=20
        )

        output = result.stdout + result.stderr

        # Windows packet statistics
        windows_packets = re.search(
            r"Sent\s*=\s*(\d+),\s*Received\s*=\s*(\d+),\s*Lost\s*=\s*(\d+)",
            output,
            re.IGNORECASE
        )

        # Linux/macOS packet statistics
        unix_packets = re.search(
            r"(\d+)\s+packets transmitted,\s*(\d+)\s+(?:packets )?received",
            output,
            re.IGNORECASE
        )

        sent = received = lost = None

        if windows_packets:
            sent, received, lost = map(
                int, windows_packets.groups()
            )

        elif unix_packets:
            sent, received = map(
                int, unix_packets.groups()
            )
            lost = sent - received

        packet_loss = (
            round((lost / sent) * 100, 2)
            if sent and lost is not None
            else None
        )

        # Windows latency statistics
        windows_latency = re.search(
            r"Minimum\s*=\s*(\d+)ms,\s*Maximum\s*=\s*(\d+)ms,\s*Average\s*=\s*(\d+)ms",
            output,
            re.IGNORECASE
        )

        # Linux/macOS latency statistics
        unix_latency = re.search(
            r"(?:rtt|round-trip).*?=\s*([\d.]+)/([\d.]+)/([\d.]+)",
            output,
            re.IGNORECASE
        )

        minimum = maximum = average = None

        if windows_latency:
            minimum, maximum, average = map(
                int, windows_latency.groups()
            )

        elif unix_latency:
            minimum, average, maximum = map(
                float, unix_latency.groups()
            )

        return {
            "host": host,
            "packets_sent": sent,
            "packets_received": received,
            "packets_lost": lost,
            "packet_loss_percent": packet_loss,
            "latency_min_ms": minimum,
            "latency_max_ms": maximum,
            "latency_avg_ms": average,
            "status": (
                "healthy"
                if sent is not None and received > 0
                else "failed"
            ),
            "raw_output": output,
            "timestamp": get_timestamp()
        }

    except (subprocess.TimeoutExpired, OSError) as error:
        return {
            "host": host,
            "status": "failed",
            "error": str(error),
            "timestamp": get_timestamp()
        }


def check_http(url="https://www.google.com"):
    start = time.perf_counter()

    try:
        response = requests.get(url, timeout=10)

        duration = (time.perf_counter() - start) * 1000

        return {
            "url": url,
            "status_code": response.status_code,
            "response_time_ms": round(duration, 2),
            "status": (
                "healthy" if response.ok else "failed"
            ),
            "timestamp": get_timestamp()
        }

    except requests.RequestException as error:
        return {
            "url": url,
            "status": "failed",
            "error": str(error),
            "timestamp": get_timestamp()
        }


def run_network_diagnostics():
    return {
        "dns": check_dns(),
        "tcp": check_tcp(),
        "ping": check_ping(),
        "http": check_http()
    }


if __name__ == "__main__":
    import json

    results = run_network_diagnostics()

    print(json.dumps(results, indent=4))
