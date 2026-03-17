# Phase 1 — Single Bedrock Agent: EC2 Restart

## Overview

A single Amazon Bedrock Agent that can restart an EC2 instance on demand. The agent accepts a natural language prompt, extracts the instance ID, and calls an AWS Lambda function to reboot the instance.

## Architecture

```
User prompt
    │
    ▼
agent.py (Python client)
    │  invoke_agent()
    ▼
Amazon Bedrock Agent
    │  action group
    ▼
AWS Lambda (restart_instance.py)
    │  reboot_instances()
    ▼
EC2 Instance
```

## Components

| File | Description |
|------|-------------|
| `agent.py` | Python client — invokes the Bedrock agent and parses the response |
| `action_groups/restart_instance.py` | Lambda function — receives the action group event and reboots the EC2 instance |

## AWS Resources

| Resource | Name |
|----------|------|
| Bedrock Agent | EC2 restart agent |
| Lambda Function | `restart-instance` |
| IAM Role | `bedrock-agent-lambda-role` |

## How It Works

1. `agent.py` reads the Bedrock agent ID and alias from `.env`
2. It sends a natural language prompt to the agent via `invoke_agent()`
3. The agent uses the LLM to extract the `instance_id` from the prompt
4. The agent calls the `restart_instance` Lambda via the action group
5. The Lambda calls `ec2.reboot_instances()` and returns a plain-text result
6. The agent formats the result and returns it to the Python client

## Key Python Concepts

- `boto3` client for `bedrock-agent-runtime` and `ec2`
- `ClientError` exception handling with `e.response["Error"]["Code"]`
- Generator expressions and `next()` for extracting parameters from Bedrock events
- `uuid.uuid4()` for unique session IDs
- `load_dotenv()` and `os.environ.get()` for configuration
- EventStream parsing from `invoke_agent` response

## Running Locally

```bash
# Activate virtual environment
source .venv/bin/activate

# Set environment variables
cp .env.example .env
# Edit .env with your agent ID and alias

# Run the agent client
python bedrock-agent/agent.py
```

## Environment Variables

```
AWS_DEFAULT_REGION=us-east-1
BEDROCK_AGENT_ID=<your agent id>
BEDROCK_AGENT_ALIAS_ID=<your agent alias id>
```

## Lambda Deployment

1. Rename the file to `restart_instance.py` in the Lambda inline editor (or zip and upload)
2. Set the handler to `restart_instance.lambda_handler`
3. Attach IAM role with `ec2:RebootInstances` permission
4. Add resource-based policy allowing `bedrock.amazonaws.com` to invoke the function

## Testing

**Lambda test event:**
```json
{
  "actionGroup": "restart-instance-action",
  "function": "restart_instance",
  "parameters": [
    {
      "name": "instance_id",
      "type": "String",
      "value": "i-0abc1234567890123"
    }
  ]
}
```

**Agent prompt:**
```
Restart instance i-0abc1234567890123
```
