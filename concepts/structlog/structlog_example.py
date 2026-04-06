"""
structlog_example.py
--------------------
structlog produces structured (key=value) log lines instead of plain text.
This makes logs searchable and parseable by tools like CloudWatch Logs Insights,
Datadog, or Splunk.

Install: pip3 install structlog
"""

import structlog

# ------------------------------------------------------------
# 1. BASIC USAGE — log an event with context fields attached
# ------------------------------------------------------------

log = structlog.get_logger()

# Plain logging:        logger.info("Agent invoked for instance i-0abc123")
# structlog equivalent:
log.info("agent_invoked", instance_id="i-0abc123", agent="ec2-incident-supervisor")

# Output:
# {"instance_id": "i-0abc123", "agent": "ec2-incident-supervisor", "event": "agent_invoked", ...}

# The key difference: fields are queryable.
# In CloudWatch Logs Insights you can run:
#   filter instance_id = "i-0abc123"

# ------------------------------------------------------------
# 2. LOG LEVELS — same as standard logging
# ------------------------------------------------------------

log.debug("debug_message", detail="only shown in debug mode")
log.info("info_message", status="ok")
log.warning("warning_message", retries=2)
log.error("error_message", error_code="ThrottlingException")

# ------------------------------------------------------------
# 3. BINDING CONTEXT — attach fields that appear on every log line
# ------------------------------------------------------------

# Use bind() to create a logger that always includes certain fields.
# Useful when you want every log line in a function to include instance_id.

request_log = log.bind(instance_id="i-0abc123", request_id="abc-123")

request_log.info("diagnosis_started")
request_log.info("diagnosis_complete", state="stopped", cpu="unavailable")
request_log.error("remediation_failed", error_code="InvalidInstanceID")

# Every line above automatically includes instance_id and request_id.
# No need to repeat them on every log call.

# ------------------------------------------------------------
# 4. REAL PATTERN — how we'll use it in orchestrator.py
# ------------------------------------------------------------

import uuid

def invoke_supervisor(instance_id: str) -> str:
    session_id = str(uuid.uuid4())

    # Bind context once at the top of the function
    op_log = log.bind(instance_id=instance_id, session_id=session_id)

    op_log.info("supervisor_invoked")

    try:
        # Simulating a successful response
        result = f"Instance {instance_id} diagnosed and remediated."
        op_log.info("supervisor_complete", response_length=len(result))
        return result

    except Exception as e:
        # Log the error with full context — instance_id and session_id are included automatically
        op_log.error("supervisor_failed", error=str(e))
        raise


if __name__ == "__main__":
    invoke_supervisor("i-0abc123")
