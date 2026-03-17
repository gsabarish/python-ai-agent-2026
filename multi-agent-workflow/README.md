# Phase 2 — Multi-Agent Workflow: EC2 Incident Response

## Overview

A multi-agent system using Amazon Bedrock Multi-Agent Collaboration to automate EC2 incident response. A supervisor agent coordinates two specialized sub-agents — a diagnostician and a remediator — to detect and resolve EC2 issues autonomously.

## Architecture

```
User prompt ("my instance seems slow")
    │
    ▼
orchestrator.py (Python client)
    │  invoke_agent()
    ▼
Supervisor Agent (ec2-incident-supervisor)
    │
    ├──▶ Sub-agent 1: Diagnostician (ec2-diagnostician)
    │         │  action group
    │         ▼
    │    Lambda: diagnose_instance.py
    │         │  describe_instances() + get_metric_statistics()
    │         ▼
    │    Returns: plain-English diagnosis string
    │
    └──▶ Sub-agent 2: Remediator (ec2-remediator)
              │  action group
              ▼
         Lambda: remediate_instance.py
              │  start / reboot / stop+start
              ▼
         Returns: action taken
```

## Components

| File | Description |
|------|-------------|
| `orchestrator.py` | Python client — invokes the supervisor agent and prints the response |
| `agents/diagnose_instance.py` | Lambda — checks EC2 state and CloudWatch CPU metrics |
| `agents/remediate_instance.py` | Lambda — takes remediation action based on diagnosis |

## AWS Resources

| Resource | Name |
|----------|------|
| Supervisor Agent | `ec2-incident-supervisor` |
| Diagnostician Sub-Agent | `ec2-diagnostician` |
| Remediator Sub-Agent | `ec2-remediator` |
| Lambda Function | `diagnose-instance` |
| Lambda Function | `remediate-instance` |
| IAM Role | `bedrock-agent-lambda-role` |

## Remediation Decision Logic

| Diagnosis | Action |
|-----------|--------|
| Instance state: `stopped` | Start the instance |
| Status check: `impaired` | Stop the instance and start it on a new host |
| CPU > 80% | Reboot the instance |
| Everything normal | Report findings, no action taken |

## How the Supervisor Knows What to Do

The supervisor does not follow hardcoded logic — it uses the LLM to reason based on:
1. **Supervisor instructions** — explicitly states the two-step workflow (diagnose first, then remediate)
2. **Collaborator descriptions** — remediator is described as acting "after diagnosis", signaling dependency order
3. **The user prompt** — "diagnose and remediate" implies a sequence

## Key Python Concepts

- Bedrock Multi-Agent Collaboration with supervisor/sub-agent pattern
- `boto3` clients for `bedrock-agent-runtime`, `ec2`, and `cloudwatch`
- `cloudwatch.get_metric_statistics()` with time windows using `datetime` and `timedelta`
- `ec2.describe_instance_status()` vs `ec2.describe_instances()` (stopped instances)
- `ec2.get_waiter("instance_stopped").wait()` to avoid race conditions in stop+start
- Python `lambda` functions for sorting CloudWatch datapoints by timestamp
- String matching with `str.lower()` and `in` for diagnosis-based routing
- `any()` with generator for CPU threshold detection

## Running Locally

```bash
# Activate virtual environment
source .venv/bin/activate

# Set environment variables in .env
SUPERVISOR_AGENT_ID=<your supervisor agent id>
SUPERVISOR_AGENT_ALIAS_ID=<your supervisor alias id>

# Run the orchestrator
python multi-agent-workflow/orchestrator.py
```

## Lambda Deployment

### diagnose-instance
1. Rename file to `diagnose_instance.py` in inline editor
2. Set handler to `diagnose_instance.lambda_handler`
3. Add IAM permission: `cloudwatch:GetMetricStatistics`
4. Add resource-based policy allowing `bedrock.amazonaws.com` to invoke

### remediate-instance
1. Rename file to `remediate_instance.py` in inline editor
2. Set handler to `remediate_instance.lambda_handler`
3. **Set timeout to 10 minutes** (stop+start waiter can take several minutes)
4. Add IAM permissions: `ec2:StartInstances`, `ec2:StopInstances`, `ec2:RebootInstances`, `ec2:DescribeInstances`, `ec2:DescribeInstanceStatus`
5. Add resource-based policy allowing `bedrock.amazonaws.com` to invoke

## Bedrock Agent Setup

### Sub-agents (ec2-diagnostician and ec2-remediator)
- Create each agent with an action group wired to its Lambda
- Use cross-region inference model ID (e.g. `us.anthropic.claude-3-5-haiku-20241022-v1:0`)
- Create a versioned alias (e.g. `v1`) — required for supervisor registration

### Supervisor (ec2-incident-supervisor)
- Enable **Multi-Agent Collaboration** and set mode to **Supervisor**
- Register both sub-agents as collaborators using their versioned aliases
- After any model or configuration change: create a new alias version and update the supervisor collaborator to point to it

## Testing

### Stopped instance test
```bash
# Stop the instance
aws ec2 stop-instances --instance-ids <instance-id>

# Run the orchestrator
python multi-agent-workflow/orchestrator.py
```

### High CPU test
```bash
# SSH into the instance and run stress
sudo yum install stress -y
stress --cpu $(nproc) --timeout 300

# Wait 2-3 minutes for CloudWatch to collect data, then run
python multi-agent-workflow/orchestrator.py
```

### Lambda test events

**diagnose-instance:**
```json
{
  "actionGroup": "diagnose-instance-action",
  "function": "diagnose_instance",
  "parameters": [
    {
      "name": "instance_id",
      "type": "String",
      "value": "i-0abc1234567890123"
    }
  ]
}
```

**remediate-instance:**
```json
{
  "actionGroup": "remediate-instance-action",
  "function": "remediate_instance",
  "parameters": [
    {
      "name": "instance_id",
      "type": "String",
      "value": "i-0abc1234567890123"
    },
    {
      "name": "diagnosis",
      "type": "String",
      "value": "Instance state: stopped, status check: N/A. Average CPU over last 5 minutes: unavailable."
    }
  ]
}
```
