# Phase 3 — AgentCore Deployment: EC2 Incident Response

Packages the multi-agent EC2 incident response workflow into a production-ready Docker container and deploys it to Amazon BedrockAgentCore.

## What This Phase Covers

- Centralized config management with `@dataclass` and startup validation
- Structured logging with `structlog` and `log.bind()` for queryable CloudWatch logs
- FastAPI web server exposing `/ping` (health) and `/invocations` (agent) endpoints
- Docker containerization and image push to Amazon ECR
- Deployment to Amazon BedrockAgentCore runtime
- Invoking the AgentCore runtime via the `bedrock-agentcore` boto3 client

## Architecture

```
invoke_runtime.py
      │
      ▼
BedrockAgentCore Runtime (Docker container)
      │  POST /invocations  {"prompt": "..."}
      ▼
app.py (FastAPI + uvicorn)
      │
      ▼
invoke_supervisor()
      │
      ▼
Bedrock Supervisor Agent (ec2-incident-supervisor)
      │
      ├── ec2-diagnostician → diagnose-instance Lambda
      └── ec2-remediator    → remediate-instance Lambda
```

## Files

| File | Purpose |
|---|---|
| `app.py` | FastAPI app — health check and invocations endpoints |
| `configs/settings.py` | Loads and validates env vars at startup |
| `Dockerfile` | Container image definition |
| `deploy.py` | Builds Docker image and pushes to ECR |
| `invoke_runtime.py` | Test client — invokes the AgentCore runtime via boto3 |
| `requirements.txt` | Python dependencies for the container |

## Environment Variables

Add these to your `.env` file (never commit `.env`):

```
AWS_DEFAULT_REGION=us-east-1
SUPERVISOR_AGENT_ID=<your-supervisor-agent-id>
SUPERVISOR_AGENT_ALIAS_ID=<your-supervisor-agent-alias-id>
ECR_REPOSITORY_URI=<your-ecr-repository-uri>
AGENT_RUNTIME_ARN=<your-agentcore-runtime-arn>
AWS_ACCOUNT_ID=<your-aws-account-id>
```

## Local Testing

```bash
# Install dependencies
pip3 install -r requirements.txt

# Start the FastAPI server
uvicorn app:app --host 0.0.0.0 --port 8080 --reload

# Test health endpoint
curl -X GET http://localhost:8080/ping

# Test invocations endpoint
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"prompt": "My instance i-0abc123 seems to be having issues. Please diagnose and remediate it."}'
```

## Deploy to AgentCore

```bash
# Build and push to ECR
python deploy.py

# Then update the runtime in the AgentCore console to pull the latest image
```

## Invoke AgentCore Runtime

```bash
python invoke_runtime.py
# Enter the EC2 instance ID when prompted
```

## Key Python Concepts Introduced

- `@dataclass` — auto-generated `__init__` for config objects
- `structlog` with `log.bind()` — structured, queryable log fields
- `FastAPI` — HTTP endpoints with automatic request validation via Pydantic
- `subprocess.run()` — running shell commands (docker build/push) from Python
- `base64.b64decode()` — decoding ECR authorization tokens
- `StreamingBody.read()` — reading streaming HTTP responses from AWS SDK
