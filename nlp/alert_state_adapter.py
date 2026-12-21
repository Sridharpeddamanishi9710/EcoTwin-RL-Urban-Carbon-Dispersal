import json
from collections import defaultdict
from pathlib import Path


INPUT_FILE = Path("data/processed/mapped_bengaluru_test_alerts.json")
OUTPUT_FILE = Path("data/processed/zone_alert_features.json")

SEVERITY_LEVELS = ["low", "med", "high"]


def generate_zone_features(alerts):
    zone_features = defaultdict(
        lambda: {
            "alert_count": 0,
            "severity_counts": {
                "low": 0,
                "med": 0,
                "high": 0
            },
            "event_types": [],
            "total_duration_hrs": 0,
            "average_emission_multiplier": 0.0,
            "emission_multiplier_sum": 0.0
        }
    )

    for alert in alerts:
        zone_id = alert.get("zone_id")

        if not zone_id:
            continue

        feature = zone_features[zone_id]

        feature["alert_count"] += 1

        severity = alert.get("severity", "").lower()
        if severity in SEVERITY_LEVELS:
            feature["severity_counts"][severity] += 1

        event_type = alert.get("event_type")
        if event_type and event_type not in feature["event_types"]:
            feature["event_types"].append(event_type)

        feature["total_duration_hrs"] += alert.get("duration_hrs", 0)
        feature["emission_multiplier_sum"] += alert.get(
            "emission_multiplier", 0
        )

    for feature in zone_features.values():
        count = feature["alert_count"]

        if count:
            feature["average_emission_multiplier"] = round(
                feature["emission_multiplier_sum"] / count, 2
            )

        del feature["emission_multiplier_sum"]

    return dict(sorted(zone_features.items()))


def main():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        alerts = json.load(file)

    features = generate_zone_features(alerts)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(features, file, indent=4)

    print("Zone alert features generated successfully.")
    print("Total alerts processed:", len(alerts))
    print("Total zones covered:", len(features))
    print("Output file:", OUTPUT_FILE)


if __name__ == "__main__":
    main()