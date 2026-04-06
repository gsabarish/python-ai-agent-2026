import os
from dataclasses import dataclass


@dataclass
class Settings:
    aws_region: str
    supervisor_agent_id: str
    supervisor_agent_alias_id: str


def load_settings() -> Settings:
    missing = []

    aws_region = os.environ.get("AWS_DEFAULT_REGION")
    supervisor_agent_id = os.environ.get("SUPERVISOR_AGENT_ID")
    supervisor_agent_alias_id = os.environ.get("SUPERVISOR_AGENT_ALIAS_ID")

    if not aws_region:
        missing.append("AWS_DEFAULT_REGION")
    if not supervisor_agent_id:
        missing.append("SUPERVISOR_AGENT_ID")
    if not supervisor_agent_alias_id:
        missing.append("SUPERVISOR_AGENT_ALIAS_ID")

    if missing:
        raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

    return Settings(
        aws_region=aws_region,
        supervisor_agent_id=supervisor_agent_id,
        supervisor_agent_alias_id=supervisor_agent_alias_id,
    )
