# Python AI Agent 2026 — AWS AI Projects

A hands-on learning journey building real AWS projects with Python. Each phase introduces new patterns and services, progressing from a single Bedrock agent to a fully orchestrated multi-agent system.

## Project Phases

### [Phase 1 — Single Bedrock Agent: EC2 Restart](bedrock-agent/README.md)
A single Amazon Bedrock Agent that restarts an EC2 instance from a natural language prompt. Covers the fundamentals of Bedrock action groups, Lambda integration, and boto3.

### [Phase 2 — Multi-Agent Workflow: EC2 Incident Response](multi-agent-workflow/README.md)
A supervisor/sub-agent system using Bedrock Multi-Agent Collaboration to automate EC2 incident response. A supervisor coordinates a diagnostician and a remediator to detect and resolve EC2 issues autonomously.

### [Phase 3 — AgentCore Deployment](agentcore-deployment/README.md)
Packages the multi-agent system into a Docker container and deploys it to Amazon BedrockAgentCore. Introduces production patterns — structured logging, config management, FastAPI health endpoints, and ECR image delivery.

## Repository Structure

```
python-ai-agent-2026/
├── bedrock-agent/               # Phase 1 — Single Bedrock Agent
│   ├── README.md
│   ├── agent.py
│   └── action_groups/
│       └── restart_instance.py
│
├── multi-agent-workflow/        # Phase 2 — Multi-Agent Orchestration
│   ├── README.md
│   ├── orchestrator.py
│   └── agents/
│       ├── diagnose_instance.py
│       └── remediate_instance.py
│
├── agentcore-deployment/        # Phase 3 — AgentCore Deployment
│   ├── README.md
│   ├── app.py
│   ├── deploy.py
│   ├── invoke_runtime.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── configs/
│       └── settings.py
│
└── concepts/                    # Intermediate Python concept practice
```

## Getting Started

```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip3 install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your AWS region and Bedrock agent IDs
```

## Prerequisites

- AWS account with Bedrock model access enabled
- IAM permissions for EC2, CloudWatch, Lambda, and Bedrock
- Python 3.10+
