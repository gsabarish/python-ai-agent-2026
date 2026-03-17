instance_status_response = {
    "InstanceStatuses": [
        {
            "InstanceId": "i-0abc123",
            "InstanceState": {
                "Code": 16,
                "Name": "running"       # ← we read this
            },
            "InstanceStatus": {
                "Status": "ok",          # ← and this ("ok" or "impaired")
                "Details": [
                    {
                        "Name": "reachability",
                        "Status": "passed"
                    }
                ]
            },
            "SystemStatus": {
                "Status": "ok",
                "Details": [...]
            }
        }
    ]
}

statuses = instance_status_response["InstanceStatuses"]
instance_status = statuses[0]
state = instance_status["InstanceState"]["Name"]
print(f"Instance state: {state}")  # running




