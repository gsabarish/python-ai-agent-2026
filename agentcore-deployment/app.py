import uuid
import structlog
import boto3
from botocore.exceptions import ClientError
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

from configs.settings import load_settings

load_dotenv(dotenv_path="../.env")

app = FastAPI()


class InvokeRequest(BaseModel):
    prompt: str

log = structlog.get_logger()
settings = load_settings()


def invoke_supervisor(prompt: str) -> str:
    session_id = str(uuid.uuid4())
    op_log = log.bind(prompt=prompt, session_id=session_id)

    op_log.info("supervisor_invoked")

    client = boto3.client("bedrock-agent-runtime", region_name=settings.aws_region)

    try:
        response = client.invoke_agent(
            agentId=settings.supervisor_agent_id,
            agentAliasId=settings.supervisor_agent_alias_id,
            sessionId=session_id,
            inputText=prompt,
        )

        output = ""
        for event in response["completion"]:
            if "chunk" in event:
                output += event["chunk"]["bytes"].decode("utf-8")

        op_log.info("supervisor_complete", response_length=len(output))
        return output

    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        error_message = e.response["Error"]["Message"]
        op_log.error("supervisor_failed", error_code=error_code, error_message=error_message)
        raise RuntimeError(f"Supervisor agent call failed [{error_code}]: {error_message}") from e


def health_check() -> dict:
    return {"status": "ok", "agent_id": settings.supervisor_agent_id}


@app.get("/ping")
def ping():
    return health_check()


@app.post("/invocations")
def invocations(request: InvokeRequest) -> dict:
    op_log = log.bind(prompt=request.prompt)
    op_log.info("invocations_received")
    result = invoke_supervisor(request.prompt)
    return {"result": result}


