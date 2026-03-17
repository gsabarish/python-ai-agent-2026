import boto3
import logging
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event: dict, context: object) -> dict:
    """
    Entry point for the Remediator action group.

    Receives instance_id and diagnosis from the supervisor agent.
    Decides what remediation action to take based on the diagnosis string
    and executes it.
    """
    logger.info("Received event: %s", event)

    parameters = event.get("parameters", [])

    instance_id = next(
        (p["value"] for p in parameters if p["name"] == "instance_id"),
        None,
    )
    diagnosis = next(
        (p["value"] for p in parameters if p["name"] == "diagnosis"),
        None,
    )

    if not instance_id or not diagnosis:
        return _build_response(event, "Error: instance_id and diagnosis parameters are required.")

    logger.info("Diagnosis received: %s", diagnosis)
    diagnosis_lower = diagnosis.lower()

    if "stopped" in diagnosis_lower:
        result = _start_instance(instance_id)
    elif "impaired" in diagnosis_lower:
        result = _stop_and_start_instance(instance_id)
    elif "cpu" in diagnosis_lower and any(
        float(word.strip("%")) > 80
        for word in diagnosis_lower.split()
        if word.strip("%").replace(".", "").isdigit()
    ):
        result = _reboot_instance(instance_id)
    else:
        result = f"Instance {instance_id} appears healthy. No action taken."

    return _build_response(event, result)


def _reboot_instance(instance_id: str) -> str:
    """Sends a reboot signal — OS-level restart, same host, same IP."""
    ec2 = boto3.client("ec2")
    try:
        ec2.reboot_instances(InstanceIds=[instance_id])
        logger.info("Reboot initiated for %s", instance_id)
        return f"Instance {instance_id} is rebooting. It will be back online in 1-2 minutes."
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        logger.error("Reboot failed [%s]", error_code)
        return f"Failed to reboot {instance_id}. AWS error: {error_code}"


def _start_instance(instance_id: str) -> str:
    """Starts a stopped instance."""
    ec2 = boto3.client("ec2")
    try:
        ec2.start_instances(InstanceIds=[instance_id])
        logger.info("Start initiated for %s", instance_id)
        return f"Instance {instance_id} is starting. It will be available in 1-2 minutes."
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        logger.error("Start failed [%s]", error_code)
        return f"Failed to start {instance_id}. AWS error: {error_code}"


def _stop_and_start_instance(instance_id: str) -> str:
    """
    Stops then starts an instance — forces reallocation to a new host.
    Used when the instance status check is impaired, indicating a host-level issue.
    The waiter polls until the instance is fully stopped before starting it again.
    """
    ec2 = boto3.client("ec2")
    try:
        ec2.stop_instances(InstanceIds=[instance_id])
        logger.info("Stopping %s — waiting for instance to reach stopped state", instance_id)

        # Wait until fully stopped before starting — starting too early will fail.
        ec2.get_waiter("instance_stopped").wait(InstanceIds=[instance_id])

        ec2.start_instances(InstanceIds=[instance_id])
        logger.info("Start initiated for %s after stop", instance_id)
        return (
            f"Instance {instance_id} was stopped and restarted on a new host. "
            f"It will be available in 2-3 minutes."
        )
    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        logger.error("Stop/start failed [%s]", error_code)
        return f"Failed to stop/start {instance_id}. AWS error: {error_code}"


def _build_response(event: dict, message: str) -> dict:
    """Wraps a plain-text message in the shape Bedrock expects from a Lambda action group."""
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
