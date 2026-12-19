import pandas as pd
import json
from pathlib import Path

zones_file = Path("data/processed/zones.csv")
alerts_file = Path("data/processed/bengaluru_test_alerts.json")
output_file = Path("data/processed/mapped_bengaluru_test_alerts.json")

# Load zone data
zones = pd.read_csv(zones_file)

required_columns = {"zone_id", "zone_name"}
if not required_columns.issubset(zones.columns):
    raise ValueError("zones.csv must contain zone_id and zone_name.")

# Normalize zone names
location_map = {
    str(row["zone_name"]).strip().lower(): row["zone_id"]
    for _, row in zones.iterrows()
}

# Load test alerts
with open(alerts_file, "r", encoding="utf-8") as file:
    alerts = json.load(file)

mapped_alerts = []

for alert in alerts:
    updated_alert = alert.copy()
    location = str(updated_alert.get("location", "")).strip().lower()
    updated_alert["zone_id"] = location_map.get(location)
    mapped_alerts.append(updated_alert)

# Save results separately
with open(output_file, "w", encoding="utf-8") as file:
    json.dump(mapped_alerts, file, indent=4)

mapped = sum(a["zone_id"] is not None for a in mapped_alerts)
unmapped = len(mapped_alerts) - mapped

print("Total test alerts:", len(mapped_alerts))
print("Mapped alerts:", mapped)
print("Unmapped alerts:", unmapped)
print("Output saved to:", output_file)