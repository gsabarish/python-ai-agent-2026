import os
import uuid
from dotenv import load_dotenv
import boto3
from botocore.exceptions import ClientError

load_dotenv()

SUPERVISOR_AGENT_ID = os.environ.get("SUPERVISOR_AGENT_ID")
SUPERVISOR_AGENT_ALIAS_ID = os.environ.get("SUPERVISOR_AGENT_ALIAS_ID")


def invoke_supervisor(prompt: str) -> str:
    """
    Sends a prompt to the supervisor agent and returns its final response.
    The supervisor will internally coordinate the diagnostician and remediator.
    """
    if not SUPERVISOR_AGENT_ID or not SUPERVISOR_AGENT_ALIAS_ID:
        raise ValueError("SUPERVISOR_AGENT_ID and SUPERVISOR_AGENT_ALIAS_ID must be set in .env")

    client = boto3.client("bedrock-agent-runtime")
    session_id = str(uuid.uuid4())

    try:
        response = client.invoke_agent(
            agentId=SUPERVISOR_AGENT_ID,
            agentAliasId=SUPERVISOR_AGENT_ALIAS_ID,
            sessionId=session_id,
            inputText=prompt,
        )

        output = ""
        for event in response["completion"]:
            if "chunk" in event:
                output += event["chunk"]["bytes"].decode("utf-8")

        return output

    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        error_message = e.response["Error"]["Message"]
        raise RuntimeError(f"Supervisor agent call failed [{error_code}]: {error_message}") from e


if __name__ == "__main__":
    instance_id = input("Enter the EC2 instance ID to investigate: ").strip()
    prompt = f"My instance {instance_id} seems to be having issues. Please diagnose and remediate it."
    print(f"\nPrompt: {prompt}\n")
    result = invoke_supervisor(prompt)
    print(f"\nSupervisor: {result}")
