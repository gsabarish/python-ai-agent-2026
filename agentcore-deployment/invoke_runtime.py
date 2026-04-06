import json
import os
import uuid
import boto3
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env")

AGENT_RUNTIME_ARN = os.environ.get("AGENT_RUNTIME_ARN")
ACCOUNT_ID = os.environ.get("AWS_ACCOUNT_ID")


def invoke_agent_runtime(prompt: str) -> str:
    client = boto3.client("bedrock-agentcore", region_name="us-east-1")
    session_id = str(uuid.uuid4())

    payload = json.dumps({"prompt": prompt}).encode("utf-8")

    response = client.invoke_agent_runtime(
        agentRuntimeArn=AGENT_RUNTIME_ARN,
        contentType="application/json",
        accept="application/json",
        payload=payload,
        runtimeSessionId=session_id,
    )

    result = json.loads(response["response"].read())
    return result


if __name__ == "__main__":
    instance_id = input("Enter the EC2 instance ID to investigate: ").strip()
    prompt = f"My instance {instance_id} seems to be having issues. Please diagnose and remediate it."
    print(f"\nPrompt: {prompt}\n")
    result = invoke_agent_runtime(prompt)
    print(f"Response: {result}")
