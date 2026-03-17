import boto3
import logging
from datetime import datetime, timezone, timedelta
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event: dict, context: object) -> dict:
    """
    Entry point for the Diagnostician action group.

    Receives an instance_id from the supervisor agent, checks its
    EC2 state and CloudWatch CPU metrics, and returns a plain-English
    diagnosis for the remediator to act on.
    """
    logger.info("Received event: %s", event)

    parameters = event.get("parameters", [])
    instance_id = next(
        (p["value"] for p in parameters if p["name"] == "instance_id"),
        None,
    )

    if not instance_id:
        return _build_response(event, "Error: instance_id parameter is missing.")

    state = _get_instance_state(instance_id)
    cpu = _get_cpu_utilization(instance_id)

    diagnosis = (
        f"Instance {instance_id} state: {state}. "
        f"Average CPU over last 5 minutes: {cpu}."
    )

    logger.info("Diagnosis: %s", diagnosis)
    return _build_response(event, diagnosis)


def _get_instance_state(instance_id: str) -> str:
    """
    Returns a plain-English description of the instance state and status check.

    describe_instance_status only returns entries for running instances.
    If the list is empty, we fall back to describe_instances to get the state
    of stopped or terminated instances.
    """
    ec2 = boto3.client("ec2")

    try:
        status_response = ec2.describe_instance_status(InstanceIds=[instance_id])
        statuses = status_response["InstanceStatuses"]

        if not statuses:
            # Instance is likely stopped — describe_instance_status won't include it.
            # Fall back to describe_instances to confirm the actual state.
            detail_response = ec2.describe_instances(InstanceIds=[instance_id])
            state = (
                detail_response["Reservations"][0]["Instances"][0]["State"]["Name"]
            )
            return f"{state}, status check: N/A (instance not running)"

        # Instance is running — extract state and status check result.
        instance_status = statuses[0]
        state = instance_status["InstanceState"]["Name"] # "running"
        status_check = instance_status["InstanceStatus"]["Status"]  # "ok" or "impaired"
        return f"{state}, status check: {status_check}"

    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        logger.error("Failed to get instance state [%s]", error_code)
        return f"unknown (error: {error_code})"


def _get_cpu_utilization(instance_id: str) -> str:
    """
    Returns the average CPU utilization over the last 5 minutes as a string.
    Returns "unavailable" if no data points exist yet in CloudWatch.
    """
    cloudwatch = boto3.client("cloudwatch")

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(minutes=5)

    try:
        response = cloudwatch.get_metric_statistics(
            Namespace="AWS/EC2",
            MetricName="CPUUtilization",
            Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
            StartTime=start_time,
            EndTime=end_time,
            Period=300,
            Statistics=["Average"],
        )

        datapoints = response["Datapoints"]

        if not datapoints:
            return "unavailable (no data points yet — wait a few minutes)"

        latest = sorted(datapoints, key=lambda d: d["Timestamp"])[-1]
        cpu = latest["Average"]
        return f"{cpu:.1f}%"

    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        logger.error("Failed to get CPU metrics [%s]", error_code)
        return f"unknown (error: {error_code})"


def _build_response(event: dict, message: str) -> dict:
    """
    Wraps a plain-text message in the exact shape Bedrock expects back
    from a Lambda action group function.
    """
    return {
        "response": {
            "actionGroup": event.get("actionGroup"),
            "function": event.get("function"),
            "functionResponse": {
                "responseBody": {
                    "TEXT": {
                        "body": message,
                    }
                }
            },
        }
    }
