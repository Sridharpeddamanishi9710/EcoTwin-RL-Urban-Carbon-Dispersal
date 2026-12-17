
import pandas as pd
import json
from pathlib import Path

zones_file = Path("data/raw/zones.csv")
alerts_file = Path("data/processed/active_alerts.json")

# Check whether zone data is available
if not zones_file.exists():
    print("zones.csv is not available yet.")
    print("Please wait for the zone dataset before mapping.")
    raise SystemExit(0)

# Load zone data
zones = pd.read_csv(zones_file)

required_columns = {"zone_id", "zone_name"}
if not required_columns.issubset(zones.columns):
    raise ValueError("zones.csv must contain zone_id and zone_name.")

# Load alerts
with open(alerts_file, "r") as file:
    alerts = json.load(file)

# Build location mapping
location_map = {
    str(row["zone_name"]).strip().lower(): row["zone_id"]
    for _, row in zones.iterrows()
}

# Match alerts without overwriting the original file
mapped_alerts = []
for alert in alerts:
    updated_alert = alert.copy()
    location = updated_alert.get("location", "").strip().lower()
    updated_alert["zone_id"] = location_map.get(location)
    mapped_alerts.append(updated_alert)

mapped = sum(a["zone_id"] is not None for a in mapped_alerts)
unmapped = len(mapped_alerts) - mapped

print("Total alerts:", len(mapped_alerts))
print("Mapped alerts:", mapped)
print("Unmapped alerts:", unmapped)
print("Original active_alerts.json remains unchanged.")
