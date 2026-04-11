# Runbook: RDS Slow Query / High Latency

## Alert Condition
RDS read or write latency exceeds 20ms for more than 5 minutes, or slow query log reports
queries taking longer than 1 second.

## Immediate Triage (First 5 Minutes)
1. Confirm the alert in CloudWatch — check `ReadLatency` and `WriteLatency` metrics.
2. Check RDS instance status in the console — ensure it is Available, not in a failover state.
3. Identify the affected database, environment (prod/staging/dev), and downstream services impacted.
4. Check current connections:
   `SELECT count(*) FROM information_schema.processlist;`

## Investigation Steps
1. Check the slow query log for long-running queries:
   - Enable in RDS console if not already on: Parameter Group → `slow_query_log = 1`
   - Query CloudWatch Logs Insights on the slow query log group.
2. Check CPU and memory on the RDS instance in CloudWatch — sustained high CPU often means missing indexes.
3. Check `FreeStorageSpace` metric — low disk can cause write latency.
4. Check `DatabaseConnections` metric — connection exhaustion causes queuing and latency.
5. Run on the database to identify blocking queries:
   `SELECT * FROM information_schema.processlist WHERE time > 10 ORDER BY time DESC;`

## Remediation
| Finding | Action |
|---|---|
| Long-running query | Kill the query: `KILL QUERY <process_id>` |
| Missing index | Work with app team to add index — do not add indexes on prod without review |
| Connection exhaustion | Restart the application tier to release connections, review connection pool settings |
| Low disk space | Increase allocated storage in RDS console (can be done without downtime) |
| High CPU from queries | Scale up RDS instance class or add a read replica to offload reads |
| Failover in progress | Wait for failover to complete (typically 60-120 seconds), then verify connectivity |

## Escalation
- If latency does not improve within 15 minutes → page the database team.
- If the RDS instance is in a failed state → escalate to infrastructure team immediately.
- If application errors are propagating to customers → declare an incident.

## Related Runbooks
- `high-cpu.md` — if the EC2 application tier is also showing high CPU due to retry storms
- `instance-stopped.md` — if the application instance stopped due to a database connection storm
