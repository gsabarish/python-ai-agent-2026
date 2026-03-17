# --- Understanding boto3 ClientError ---
#
# When an AWS API call fails, boto3 raises a ClientError.
# The error details are stored in a nested dict on the exception: e.response
#
# Here's what that response dict looks like for a bad instance ID:
#
# {
#     "Error": {
#         "Code":    "InvalidInstanceID.NotFound",
#         "Message": "The instance ID 'i-0bad000' does not exist"
#     },
#     "ResponseMetadata": {
#         "RequestId": "abc-123",
#         "HTTPStatusCode": 400,
#         ...
#     }
# }
#
# We only care about "Error" — the "ResponseMetadata" is AWS bookkeeping.

# --- Simulating the structure (no real AWS call needed) ---

# Imagine boto3 raised this error. We can recreate its structure manually:
import botocore.exceptions

fake_response = {
    "Error": {
        "Code": "InvalidInstanceID.NotFound",
        "Message": "The instance ID 'i-0bad000' does not exist",
    },
    "ResponseMetadata": {
        "RequestId": "abc-123-def-456",
        "HTTPStatusCode": 400,
    },
}

# boto3 attaches this response dict to the ClientError exception.
# Let's simulate catching it:
try:
    raise botocore.exceptions.ClientError(fake_response, "RebootInstances")
except botocore.exceptions.ClientError as e:
    # e.response is the full dict above
    error_code = e.response["Error"]["Code"]       # "InvalidInstanceID.NotFound"
    error_message = e.response["Error"]["Message"] # "The instance ID 'i-0bad000' does not exist"

    print(f"Error code:    {error_code}")
    print(f"Error message: {error_message}")

# --- Common EC2 error codes you'll encounter ---
#
# "InvalidInstanceID.NotFound"  — instance ID doesn't exist in this region
# "IncorrectInstanceState"      — can't reboot a stopped or terminated instance
# "UnauthorizedOperation"       — your IAM role doesn't have ec2:RebootInstances permission
# "InvalidInstanceID.Malformed" — the instance ID format is wrong (e.g. "i-xyz" instead of "i-0abc123")
#
# Knowing the Code lets you write targeted error handling if needed, e.g.:
#
#   if error_code == "IncorrectInstanceState":
#       return "Instance is already stopped — nothing to reboot."
