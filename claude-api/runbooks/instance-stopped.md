# Runbook: EC2 Instance Stopped Unexpectedly

## Alert Condition
EC2 instance transitions to a stopped state without a scheduled maintenance window or planned action.

## Immediate Triage (First 5 Minutes)
1. Confirm the instance state in the EC2 console or via CLI:
   `aws ec2 describe-instances --instance-ids <instance-id> --query "Reservations[0].Instances[0].State.Name"`
2. Check if the stop was intentional — review CloudTrail for `StopInstances` API calls in the last 30 minutes.
3. Identify the environment (prod/staging/dev) and assess customer impact.

## Investigation Steps
1. Check the instance system logs in the EC2 console (Actions → Monitor and troubleshoot → Get system log) for kernel panics or OOM errors.
2. Review CloudTrail to identify who or what triggered the stop:
   - Was it an Auto Scaling policy?
   - Was it a scheduled Lambda or EventBridge rule?
   - Was it manual?
3. Check CloudWatch for memory and disk metrics leading up to the stop — OOM killer may have caused a crash.
4. Review EC2 status checks for hardware failures on the underlying host.

## Remediation
| Finding | Action |
|---|---|
| Accidental manual stop | Start the instance: `aws ec2 start-instances --instance-ids <instance-id>` |
| OOM / memory issue | Start instance, then investigate memory leak before traffic is restored |
| Hardware failure (status check failed) | Stop and start the instance to migrate to a new host |
| Auto Scaling policy triggered stop | Review and adjust the scaling policy |
| Unknown cause | Start the instance and monitor closely for recurrence |

## Escalation
- If the instance fails to start → escalate to infrastructure team.
- If status checks fail after restart → stop and start to migrate to a new host.
- If the same instance stops more than twice in 24 hours → escalate to application team for root cause analysis.

## Related Runbooks
- `high-cpu.md` — if high CPU preceded the stop
- `rds-slow.md` — if the instance stopped due to a database connection storm
