
import csv
import json
import math
from collections import defaultdict
from pathlib import Path


INPUT_FILE = Path("data/processed/mapped_bengaluru_test_alerts.json")
ZONES_FILE = Path("data/processed/zones.csv")
OUTPUT_FILE = Path("data/processed/zone_alert_features.json")
REPORT_FILE = Path("data/processed/alert_adapter_validation.json")

SEVERITY_LEVELS = ["low", "med", "high"]


def load_zone_ids():
    with ZONES_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return {
            row["zone_id"].strip()
            for row in reader
            if row.get("zone_id") and row["zone_id"].strip()
        }


def validate_alert(alert, valid_zone_ids, index):
    errors = []

    if not isinstance(alert, dict):
        return ["Alert must be a JSON object."]

    required_fields = [
        "alert_id",
        "zone_id",
        "event_type",
        "severity",
        "duration_hrs",
        "emission_multiplier"
    ]

    for field in required_fields:
        if field not in alert or alert[field] is None or alert[field] == "":
            errors.append(f"Missing required field: {field}")

    zone_id = alert.get("zone_id")
    if zone_id and zone_id not in valid_zone_ids:
        errors.append(f"Unknown zone ID: {zone_id}")

    severity = alert.get("severity")
    if severity and str(severity).lower() not in SEVERITY_LEVELS:
        errors.append(f"Invalid severity: {severity}")

    for field in ["duration_hrs", "emission_multiplier"]:
        value = alert.get(field)

        if isinstance(value, bool):
            errors.append(f"{field} must be a positive number.")
            continue

        try:
            number = float(value)
            if not math.isfinite(number) or number <= 0:
                errors.append(f"{field} must be a positive number.")
        except (TypeError, ValueError):
            errors.append(f"{field} must be a valid number.")

    if not isinstance(alert.get("event_type"), str) or not alert.get("event_type", "").strip():
        errors.append("Event type must be a non-empty string.")

    return errors


def generate_zone_features(alerts, zone_ids):
    features = {
        zone_id: {
            "alert_count": 0,
            "severity_counts": {
                "low": 0,
                "med": 0,
                "high": 0
            },
            "event_types": [],
            "total_duration_hrs": 0,
            "average_emission_multiplier": 0.0
        }
        for zone_id in sorted(zone_ids)
    }

    multiplier_totals = defaultdict(float)

    for alert in alerts:
        zone_id = alert["zone_id"]
        feature = features[zone_id]

        feature["alert_count"] += 1

        severity = alert["severity"].lower()
        feature["severity_counts"][severity] += 1

        event_type = alert["event_type"].strip()
        if event_type not in feature["event_types"]:
            feature["event_types"].append(event_type)

        feature["total_duration_hrs"] += float(alert["duration_hrs"])
        multiplier_totals[zone_id] += float(alert["emission_multiplier"])

    for zone_id, feature in features.items():
        count = feature["alert_count"]

        if count:
            feature["average_emission_multiplier"] = round(
                multiplier_totals[zone_id] / count, 2
            )

    return features


def main():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        alerts = json.load(file)

    if not isinstance(alerts, list):
        raise ValueError("Input JSON must contain a list of alerts.")

    valid_zone_ids = load_zone_ids()
    valid_alerts = []
    invalid_records = []

    for index, alert in enumerate(alerts, start=1):
        errors = validate_alert(alert, valid_zone_ids, index)

        if errors:
            invalid_records.append({
                "record_number": index,
                "alert_id": alert.get("alert_id") if isinstance(alert, dict) else None,
                "errors": errors
            })
        else:
            valid_alerts.append(alert)

    features = generate_zone_features(valid_alerts, valid_zone_ids)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(features, file, indent=4)

    report = {
        "total_records": len(alerts),
        "valid_records": len(valid_alerts),
        "invalid_records": len(invalid_records),
        "zones_covered": len(valid_zone_ids),
        "zones_with_alerts": sum(
            1 for feature in features.values()
            if feature["alert_count"] > 0
        ),
        "zones_without_alerts": [
            zone_id for zone_id, feature in features.items()
            if feature["alert_count"] == 0
        ],
        "validation_errors": invalid_records
    }

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("Alert adapter processing completed.")
    print("Total records:", len(alerts))
    print("Valid records:", len(valid_alerts))
    print("Invalid records:", len(invalid_records))
    print("Total zones:", len(valid_zone_ids))
    print("Zones with alerts:", report["zones_with_alerts"])
    print("Zones without alerts:", len(report["zones_without_alerts"]))
    print("Output:", OUTPUT_FILE)
    print("Validation report:", REPORT_FILE)


if __name__ == "__main__":
    main()
