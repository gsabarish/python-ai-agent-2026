import boto3
from datetime import datetime, timezone, timedelta

# --- Understanding get_metric_statistics ---
#
# CloudWatch stores metrics as time-series data points.
# get_metric_statistics() lets you query a window of time
# and ask: "what was the average/max/min of this metric?"
#
# Think of it like: "give me the average CPU% for this instance
# over the last 5 minutes, sampled every 5 minutes"

cloudwatch = boto3.client("cloudwatch")

# The time window we're querying.
# end_time = now, start_time = 5 minutes ago.
# timezone.utc is required — CloudWatch always works in UTC.
end_time = datetime.now(timezone.utc)
start_time = end_time - timedelta(minutes=5)

response = cloudwatch.get_metric_statistics(
    Namespace="AWS/EC2",          # EC2 metrics live here
    MetricName="CPUUtilization",  # the specific metric
    Dimensions=[
        {
            "Name": "InstanceId",
            "Value": "i-0abc123",  # replace with real instance ID
        }
    ],
    StartTime=start_time,
    EndTime=end_time,
    Period=300,          # 300 seconds = 5 minutes per data point
    Statistics=["Average"],  # we want the average, not max/min/sum
)

# --- What the response looks like ---
#
# {
#     "Datapoints": [
#         {
#             "Timestamp": datetime(2026, 3, 10, 12, 0, tzinfo=utc),
#             "Average": 94.3,
#             "Unit": "Percent"
#         }
#     ],
#     "Label": "CPUUtilization"
# }
#
# "Datapoints" is a list — one entry per Period interval.
# With Period=300 and a 5-minute window, you get at most 1 datapoint.
# With a longer window (e.g. 15 minutes, Period=300), you'd get up to 3.

datapoints = response["Datapoints"]

# --- Why Datapoints can be empty ---
#
# If the instance was idle or no data was collected yet,
# CloudWatch simply returns an empty list — not an error.
# Always check before accessing datapoints[0].

if not datapoints:
    print("No CPU data available yet — wait a few minutes and retry.")
else:
    # Sort by Timestamp and take the most recent datapoint.
    # With a short window you usually get one, but sorting is defensive.
    latest = sorted(datapoints, key=lambda d: d["Timestamp"])[-1]
    cpu = latest["Average"]
    print(f"Average CPU: {cpu:.1f}%")

    # This is how the diagnostician will make its decision:
    if cpu > 80:
        print("Diagnosis: CPU high — recommend reboot")
    else:
        print("Diagnosis: CPU normal — no action needed")
