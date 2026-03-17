import os
import uuid
from dotenv import load_dotenv
import boto3
from botocore.exceptions import ClientError

load_dotenv()

# Read agent identifiers from .env — never hardcode these.
AGENT_ID = os.environ.get("BEDROCK_AGENT_ID")
AGENT_ALIAS_ID = os.environ.get("BEDROCK_AGENT_ALIAS_ID")


def invoke_agent(prompt: str) -> str:
    """
    Sends a prompt to the Bedrock Agent and returns its response.
    """
    if not AGENT_ID or not AGENT_ALIAS_ID:
        raise ValueError("BEDROCK_AGENT_ID and BEDROCK_AGENT_ALIAS_ID must be set in .env")

    client = boto3.client("bedrock-agent-runtime")
    session_id = str(uuid.uuid4())

    try:
        response = client.invoke_agent(
            agentId=AGENT_ID,
            agentAliasId=AGENT_ALIAS_ID,
            sessionId=session_id,
            inputText=prompt,
        )

        # Iterate the EventStream and collect text chunks.
        # Each chunk arrives as bytes — decode to string and accumulate.
        output = ""
        for event in response["completion"]:
            if "chunk" in event:
                output += event["chunk"]["bytes"].decode("utf-8")

        return output

    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        error_message = e.response["Error"]["Message"]
        raise RuntimeError(f"Bedrock agent call failed [{error_code}]: {error_message}") from e


if __name__ == "__main__":
    instance_id = input("Enter the EC2 instance ID to restart: ").strip()
    prompt = f"Restart instance {instance_id}"
    print(f"\nPrompt: {prompt}\n")
    result = invoke_agent(prompt)
    print(f"Agent: {result}")
