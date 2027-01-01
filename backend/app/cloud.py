import os
from datetime import datetime, timedelta, timezone


def get_cloud_metrics():
    """Read recent EC2 metrics from CloudWatch; never fabricates cloud values."""
    instance_id = os.getenv("AWS_INSTANCE_ID")
    region = os.getenv("AWS_REGION", "ap-south-1")
    if not instance_id:
        return {
            "status": "not_configured",
            "message": "Set AWS_INSTANCE_ID and configure AWS credentials to enable CloudWatch.",
            "instance_id": None,
            "region": region,
            "metrics": [],
        }

    try:
        import boto3
        client = boto3.client("cloudwatch", region_name=region)
        end = datetime.now(timezone.utc)
        start = end - timedelta(minutes=30)
        definitions = [
            ("CPUUtilization", "Percent", "Average"),
            ("NetworkIn", "Bytes", "Sum"),
            ("NetworkOut", "Bytes", "Sum"),
        ]
        metrics = []
        for name, unit, statistic in definitions:
            response = client.get_metric_statistics(
                Namespace="AWS/EC2",
                MetricName=name,
                Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
                StartTime=start,
                EndTime=end,
                Period=300,
                Statistics=[statistic],
                Unit=unit,
            )
            points = sorted(response.get("Datapoints", []), key=lambda item: item["Timestamp"])
            latest = points[-1] if points else None
            metrics.append({
                "name": name,
                "unit": unit,
                "value": latest.get(statistic) if latest else None,
                "timestamp": latest["Timestamp"].isoformat() if latest else None,
                "datapoints": [
                    {"timestamp": p["Timestamp"].isoformat(), "value": p[statistic]}
                    for p in points
                ],
            })
        return {
            "status": "connected",
            "instance_id": instance_id,
            "region": region,
            "period_minutes": 30,
            "metrics": metrics,
        }
    except Exception as error:
        return {
            "status": "error",
            "instance_id": instance_id,
            "region": region,
            "message": str(error),
            "metrics": [],
        }
