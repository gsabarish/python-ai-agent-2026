# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Session Start Reminder

**Always remind the user to create/activate their virtual environment at the start of each work session:**
```bash
# Create (first time only)
python3 -m venv .venv

# Activate (every session)
source .venv/bin/activate

# Install dependencies (always use pip3, never pip)
pip3 install -r requirements.txt
```

## Development Commands

```bash
# Run all tests
pytest

# Run a single test file
pytest bedrock-agent/tests/test_agent.py

# Run a single test by name
pytest -k "test_restart_instance"

# Lint check
flake8 .

# Type check
mypy bedrock-agent/ multi-agent-workflow/
```

## Project Context

I'm learning Python through a dual-track approach — building real projects while filling in intermediate Python concepts alongside them. My goal is to genuinely understand
the code that is being generated or written. The project list will be in the "Project Phases" section. A major percentage of projects will be AI related to DevOps or SRE. 

## Project Phases

### Phase 1 — Single Amazon Bedrock "Restart" Agent (`bedrock-agent/`)
Building a working Bedrock Agent with action groups using boto3. Focus on understanding
the API structure, invoking agents, and handling responses cleanly in Python. This agent will let me restart an EC2 instance that will be deployed through terraform in advance. 

### Phase 2 — Multi-Agent Workflow (`multi-agent-workflow/`)
Extending to supervisor/subagent patterns using Bedrock Multi-Agent Collaboration. The scenario
is an EC2 Incident Response workflow:
- **Supervisor Agent**: receives "my instance seems slow", routes tasks to sub-agents
- **Sub-agent 1 — Diagnostician**: checks EC2 instance status + CloudWatch CPU metrics, returns findings
- **Sub-agent 2 — Remediator**: receives the diagnosis and takes action (reboot if CPU high, start if stopped, stop+start if status check failed)

Testing: SSH into instance → run `stress --cpu $(nproc) --timeout 300` → wait 2-3 mins for CloudWatch → invoke supervisor.

### Phase 3 — AgentCore Deployment (`agentcore-deployment/`)
Containerizing and deploying the multi-agent system to Amazon BedrockAgentCore. Focus on
production patterns — logging, config management, health checks, IAM.

### Phase 4 — Claude API: SRE Runbook Assistant (`claude-api/`)
Using the Anthropic API directly (not boto3) to build an SRE runbook assistant. Covers:
multi-turn conversations, streaming responses, structured data extraction, and automated
prompt testing pipelines with objective scoring.

### Phase 5 — MCP Server + Client: AWS Resource Inspector (`mcp-server/`)
Build an MCP server that exposes EC2, CloudWatch, and RDS tools. Connect it to Claude Desktop
so you can ask natural language questions about AWS resource health. Covers MCP server protocol,
tool definitions, and client/server architecture.

### Phase 6 — RAG: Incident Post-Mortem Search (`rag-postmortem/`)
Build a RAG pipeline that ingests past incident post-mortems into a Bedrock Knowledge Base.
Query with hybrid search (semantic + BM25) to find similar past incidents. Covers text chunking,
embeddings, vector search, and retrieval-augmented generation.

### Phase 7 — Agent Skills + Subagents + Hooks: On-Call Escalation (`agent-skills/`)
Build a Claude Agent SDK agent with custom skills — PagerDuty lookup, Slack notification,
runbook retrieval — and advanced patterns: pre/post hooks, human-in-the-loop approval,
persistent memory across sessions, and streaming responses.

### Phase 8 — Capstone: Full SRE Platform (`capstone/`)
Connect all phases into a single end-to-end SRE platform. MCP server exposes RAG and AWS tools.
Multi-agent workflow handles diagnosis and remediation. Agent Skills layer handles escalation
and human approval. Deployed via AgentCore.

### Phase 9 — Advanced Claude Features (`advanced-features/`)
Covers prompt caching, extended thinking, image processing (screenshot analysis), and
computer use for automated UI testing of SRE dashboards.

### Phase 10 — Claude Code on Bedrock (`bedrock-claude-code/`)
Deploy the final SRE platform so the team accesses it via Bedrock-hosted Claude Code.
Covers team access management, IAM configuration, and usage optimization.

### Phase 11 — Computer Use (`computer-use/`)
Automated UI testing and interaction for SRE dashboards using Claude's computer use capability.

### Concepts (`concepts/`)
Practice files for intermediate Python topics studied alongside the project work.
Each subfolder maps to a concept. Files here are for learning, not production.


### Notes
- All are some projects will require Terraform or Pullumi to create Infrastructure as code 
- If Terraform or Pullumi code is required, create a sub-folder under the project folder to store the files
- When I initialize at the start of a work session, remind me to create/activate the virtal environment


**Current skill level:** 
- Intermediate — comfortable with basics, actively deepening knowledge.
- Intermediate — actively learning. Explain concepts, don't just give answers.

---

## How I Want You to Help Me

- **Explain, don't just solve.** When I'm stuck, ask guiding questions before giving the full answer.
- **Step by Step Walkthrough** When generating code, generate it as if a human is writing code. DO NOT write a full app or a workflow but INSTEAD Walk me through step by step.
- **No code echo after write** After writing code to a file, do NOT repeat the same code in the chat output. Writing to the file is sufficient. This includes suppressing any code shown in tool result summaries like "Added N lines" — acknowledge the line count only, never the code content.
- **Connect concepts to the project.** If I ask about decorators, show me how it applies to my agent code, not a textbook example.
- **Point out Pythonic improvements.** If I write something that works but isn't idiomatic, tell me and explain why the better version is better.
- **Flag things I should know.** Common Python pitfalls, gotchas specific to boto3/Bedrock, anything that would bite me in production.
- **Correct mental models gently.** If I seem to misunderstand something fundamental, address that before moving forward.

---

## Coding Preferences

- **Python version:** 3.10+
- **Style:** PEP 8 — clean, readable, idiomatic
- **Comments:** Add comments explaining *why*, not just *what*, especially for non-obvious decisions
- **Libraries:** Prefer standard library solutions before suggesting third-party packages
- **Type hints:** Use them — they make the code clearer and I'm practicing them
- **Error handling:** Always handle AWS API failures explicitly — never let exceptions fail silently
- **Credentials:** Never hardcode. Always use `.env` via `python-dotenv` or AWS credential chain

---

## Project Structure

```
python-ai-agent-2026/
├── CLAUDE.md                        # This file
├── README.md                        # Project overview
├── requirements.txt                 # Project dependencies for Virtual Environment   

├── .gitignore                       # Python + AWS ignores
├── .env.example                     # Template for required env vars (never commit .env)
│
├── bedrock-agent/                   # Phase 1 — Single Bedrock Agent
│   ├── README.md
│   ├── agent.py
│   ├── action_groups/
│   └── config/
│
├── multi-agent-workflow/            # Phase 2 — Multi-Agent Orchestration
│   ├── README.md
│   ├── orchestrator.py
│   ├── agents/
│   └── utils/
│
├── agentcore-deployment/            # Phase 3 — Deploy to AgentCore
│   ├── README.md
│   ├── Dockerfile
│   ├── deploy.py
│   └── configs/
│
└── concepts/                        # Intermediate concept practice
    ├── classes/
    ├── decorators/
    ├── generators/
    ├── async/
    └── ...
```

---

## AWS & Bedrock Context

- **Primary SDK:** `boto3`
- **Services in use:** Amazon Bedrock Agents, BedrockAgentCore, AWS MCP Server
- **Auth:** AWS credential chain locally; IAM roles in deployment — never hardcoded keys
- **Region:** Set via `AWS_DEFAULT_REGION` environment variable
- **Key env vars to expect:**
  ```
  AWS_DEFAULT_REGION=
  BEDROCK_AGENT_ID=
  BEDROCK_AGENT_ALIAS_ID=
  BEDROCK_KNOWLEDGE_BASE_ID=
  ```

---

## Key Dependencies

```
boto3              # AWS SDK
python-dotenv      # Load .env variables
pydantic           # Data validation for agent I/O
pytest             # Testing
structlog          # Structured logging
httpx              # HTTP calls from action groups
```

---

## Learning Principles (Keep These in Mind)

1. **Build first, understand second is okay** — running code I don't fully understand yet is fine. I'll circle back to the concept once I've seen it working.
2. **Refactoring is learning** — when I learn a new concept, help me revisit and improve earlier code with it.
3. **Concepts are tools** — connect every intermediate topic to a real use case in this project.
4. **Ask "why" not just "how"** — for every pattern, I want to understand the problem it solves.

---

## What NOT to Do

- Don't give me full implementations without explanation when I'm clearly trying to learn a concept
- Don't skip error handling in examples — I want to see production-quality patterns from the start
- Don't suggest overly complex solutions when a simpler Python approach exists. Keep it simple. 
- Don't let me commit `.env` files or hardcoded credentials without flagging it immediately

## Documentation Links

- [Terraform](https://developer.hashicorp.com/terraform/docs)
- [Pullumi](https://www.pulumi.com/docs/)
- [AWS Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/getting-started.html)