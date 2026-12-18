import pandas as pd
import json
from pathlib import Path

zones_file = Path("data/raw/zones.csv")
alerts_file = Path("data/processed/active_alerts.json")

# Location aliases for matching
LOCATION_ALIASES = {
    "andheri": ["andheri", "andheri east", "andheri west"],
    "pune": ["pune"],
    "chakan": ["chakan"],
    "kurla": ["kurla"],
    "mahape": ["mahape"],
    "taloja": ["taloja"]
}

if not zones_file.exists():
    print("zones.csv is not available yet.")
    print("Mapping will run when the zone dataset is added.")
    raise SystemExit(0)

zones = pd.read_csv(zones_file)

required_columns = {"zone_id", "zone_name"}
if not required_columns.issubset(zones.columns):
    raise ValueError("zones.csv must contain zone_id and zone_name.")

with open(alerts_file, "r") as file:
    alerts = json.load(file)

# Create normalized zone lookup
location_map = {
    str(row["zone_name"]).strip().lower(): row["zone_id"]
    for _, row in zones.iterrows()
}

mapped_alerts = []

for alert in alerts:
    updated_alert = alert.copy()
    location = str(updated_alert.get("location", "")).strip().lower()

    zone_id = location_map.get(location)

    if zone_id is None:
        for canonical, aliases in LOCATION_ALIASES.items():
            if location in aliases:
                zone_id = location_map.get(canonical)
                break

    updated_alert["zone_id"] = zone_id
    mapped_alerts.append(updated_alert)

mapped = sum(a["zone_id"] is not None for a in mapped_alerts)
unmapped = len(mapped_alerts) - mapped

print("Total alerts:", len(mapped_alerts))
print("Mapped alerts:", mapped)
print("Unmapped alerts:", unmapped)
print("Original active_alerts.json remains unchanged.")