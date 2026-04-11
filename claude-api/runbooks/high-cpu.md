# Runbook: High CPU Utilization on EC2

## Alert Condition
CPU utilization exceeds 80% for more than 5 minutes on an EC2 instance.

## Immediate Triage (First 5 Minutes)
1. Confirm the alert is not a false positive — check CloudWatch for the CPU trend graph.
2. Identify the affected instance ID and environment (prod/staging/dev).
3. Check if there are any ongoing deployments or scheduled jobs that could explain the spike.

## Investigation Steps
1. SSH into the instance and run `top` or `htop` to identify the process consuming CPU.
2. Check application logs for errors or unusual activity:
   - `/var/log/app/*.log`
   - `journalctl -u <service-name> --since "10 minutes ago"`
3. Check if the spike correlates with increased traffic:
   - Review load balancer request counts in CloudWatch.
4. Check memory utilization — high CPU + high memory often indicates a memory leak causing excessive GC.

## Remediation
| Finding | Action |
|---|---|
| Runaway process | Kill the process: `kill -9 <pid>` then restart the service |
| Memory leak | Reboot the instance to reclaim memory |
| Traffic spike | Scale out — add instances to the Auto Scaling Group |
| Scheduled job | Wait for job to complete, or kill if it has been running too long |
| Unknown cause | Reboot the instance and monitor for recurrence |

## Escalation
- If CPU remains above 80% after remediation → page the application team.
- If the instance is unresponsive via SSH → escalate to infrastructure team immediately.
- If multiple instances in the same ASG are affected → declare an incident.

## Related Runbooks
- `instance-stopped.md` — if the instance stops responding after reboot
- `rds-slow.md` — if high CPU is caused by slow database queries
