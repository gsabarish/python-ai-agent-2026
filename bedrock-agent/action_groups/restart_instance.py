import boto3
import logging
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event: dict, context: object) -> dict:
    """
    Entry point for the Bedrock Agent action group.

    Bedrock calls this function when the agent decides it needs to
    restart an EC2 instance. The event contains the action group name,
    function name, and any parameters the agent extracted from the user's message.
    """
    logger.info("Received event from Bedrock: %s", event)

    # Bedrock sends parameters as a list of {name, type, value} dicts.
    # We pull out the one named "instance_id".
    parameters = event.get("parameters", [])
    instance_id = next(
        (p["value"] for p in parameters if p["name"] == "instance_id"),
        None,
    )

    # If the agent couldn't extract an instance_id, return an error.
    # The agent will relay this back to the user and ask for clarification.
    if not instance_id:
        return _build_response(event, "Error: instance_id parameter is missing.")

    result_message = _reboot_instance(instance_id)
    return _build_response(event, result_message)


def _reboot_instance(instance_id: str) -> str:
    """
    Sends a reboot signal to the given EC2 instance.

    Returns a plain-English string — the agent uses this text
    to formulate its response to the user.
    """
    ec2 = boto3.client("ec2")

    try:
        ec2.reboot_instances(InstanceIds=[instance_id])
        logger.info("Reboot initiated for instance: %s", instance_id)
        return f"Instance {instance_id} is rebooting. It will be back online in 1-2 minutes."

    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        error_message = e.response["Error"]["Message"]
        logger.error("EC2 ClientError [%s]: %s", error_code, error_message)
        return f"Failed to reboot instance {instance_id}. AWS error: {error_code} — {error_message}"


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
