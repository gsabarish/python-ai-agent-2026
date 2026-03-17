# --- Python Built-in Exception Types ---
#
# The rule of thumb: pick the exception that best describes
# *what went wrong*, not just *that something went wrong*.
# This helps callers know how to handle or debug the error.


# --- ValueError ---
# Use when: the TYPE is correct but the VALUE is unacceptable.

def set_timeout(seconds: int) -> None:
    if seconds <= 0:
        raise ValueError(f"Timeout must be positive, got: {seconds}")
    print(f"Timeout set to {seconds}s")

# The caller passed an int (correct type), but -5 makes no sense.
# try:
#     set_timeout(-5)
# except ValueError as e:
#     print(e)  # Timeout must be positive, got: -5

# Real example from our agent.py:
# if not AGENT_ID:
#     raise ValueError("BEDROCK_AGENT_ID must be set in .env")
# — the variable exists but its value is None/empty — wrong value, not wrong type.


# --- TypeError ---
# Use when: the wrong TYPE was passed entirely.

def reboot(instance_id: str) -> None:
    if not isinstance(instance_id, str):
        raise TypeError(f"instance_id must be a str, got: {type(instance_id).__name__}")
    print(f"Rebooting {instance_id}")

# try:
#     reboot(12345)  # passed an int instead of a string
# except TypeError as e:
#     print(e)  # instance_id must be a str, got: int

# Note: Python will often raise TypeError automatically before you do,
# e.g. if you try to call "hello".upper() on an int. You'd only raise it
# manually when you need a clearer message than Python gives you.


# --- KeyError ---
# Use when: a required key is missing from a dict.
# (Python raises this automatically — you rarely raise it manually.)

event = {"actionGroup": "restart-ec2"}

try:
    function_name = event["function"]  # key doesn't exist
except KeyError as e:
    print(f"Missing key: {e}")  # Missing key: 'function'

# This is exactly why we use event.get("function") in our code —
# .get() avoids KeyError by returning None instead of crashing.


# --- RuntimeError ---
# Use when: something went wrong at runtime that doesn't fit a more specific type.
# A catch-all for "this shouldn't have happened" situations.

def connect_to_bedrock(region: str) -> None:
    connected = False  # pretend the connection failed
    if not connected:
        raise RuntimeError(f"Failed to connect to Bedrock in region: {region}")

# try:
#     connect_to_bedrock("us-east-1")
# except RuntimeError as e:
#     print(e)


# --- Summary: which to use when ---
#
# ValueError   → right type, wrong value   ("" or None or -1)
# TypeError    → wrong type entirely       (int instead of str)
# KeyError     → missing dict key          (Python raises automatically)
# RuntimeError → something broke at runtime, no better category fits
#
# And from our project:
# ClientError  → AWS API rejected the call (boto3 raises this, we catch it)
