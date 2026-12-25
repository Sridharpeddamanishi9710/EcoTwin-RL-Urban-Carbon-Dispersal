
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

        if not reader.fieldnames or "zone_id" not in reader.fieldnames:
            raise ValueError("zones.csv must contain a zone_id column.")

        zone_ids = {
            row["zone_id"].strip()
            for row in reader
            if row.get("zone_id") and row["zone_id"].strip()
        }

    if not zone_ids:
        raise ValueError("No valid zone IDs found in zones.csv.")

    return zone_ids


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
        value = alert.get(field)

        if value is None or (
            isinstance(value, str) and not value.strip()
        ):
            errors.append(f"Missing required field: {field}")

    alert_id = alert.get("alert_id")
    if alert_id is not None and (
        not isinstance(alert_id, str) or not alert_id.strip()
    ):
        errors.append("Alert ID must be a non-empty string.")

    zone_id = alert.get("zone_id")
    if isinstance(zone_id, str):
        zone_id = zone_id.strip()
        if zone_id and zone_id not in valid_zone_ids:
            errors.append(f"Unknown zone ID: {zone_id}")

    severity = alert.get("severity")
    if isinstance(severity, str):
        severity = severity.strip().lower()
        if severity and severity not in SEVERITY_LEVELS:
            errors.append(f"Invalid severity: {severity}")
    elif severity is not None:
        errors.append("Severity must be a string.")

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

    event_type = alert.get("event_type")
    if not isinstance(event_type, str) or not event_type.strip():
        errors.append("Event type must be a non-empty string.")

    return errors


def normalize_alert(alert):
    normalized = alert.copy()
    normalized["alert_id"] = normalized["alert_id"].strip()
    normalized["zone_id"] = normalized["zone_id"].strip()
    normalized["event_type"] = normalized["event_type"].strip()
    normalized["severity"] = normalized["severity"].strip().lower()
    normalized["duration_hrs"] = float(normalized["duration_hrs"])
    normalized["emission_multiplier"] = float(
        normalized["emission_multiplier"]
    )
    return normalized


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
        alert = normalize_alert(alert)
        zone_id = alert["zone_id"]
        feature = features[zone_id]

        feature["alert_count"] += 1
        feature["severity_counts"][alert["severity"]] += 1

        event_type = alert["event_type"]
        if event_type not in feature["event_types"]:
            feature["event_types"].append(event_type)

        feature["total_duration_hrs"] += alert["duration_hrs"]
        multiplier_totals[zone_id] += alert["emission_multiplier"]

    for zone_id, feature in features.items():
        count = feature["alert_count"]

        if count:
            feature["average_emission_multiplier"] = round(
                multiplier_totals[zone_id] / count, 2
            )

    return features


def main():
    try:
        with INPUT_FILE.open("r", encoding="utf-8") as file:
            alerts = json.load(file)

        if not isinstance(alerts, list):
            raise ValueError("Input JSON must contain a list of alerts.")

        valid_zone_ids = load_zone_ids()

        valid_alerts = []
        invalid_records = []
        seen_alert_ids = set()

        for index, alert in enumerate(alerts, start=1):
            errors = validate_alert(alert, valid_zone_ids, index)

            if isinstance(alert, dict):
                alert_id = alert.get("alert_id")

                if isinstance(alert_id, str) and alert_id.strip():
                    normalized_id = alert_id.strip()

                    if normalized_id in seen_alert_ids:
                        errors.append(
                            f"Duplicate alert ID: {normalized_id}"
                        )
                    else:
                        seen_alert_ids.add(normalized_id)
            else:
                alert_id = None

            if errors:
                invalid_records.append({
                    "record_number": index,
                    "alert_id": alert_id,
                    "errors": errors
                })
            else:
                valid_alerts.append(normalize_alert(alert))

        features = generate_zone_features(
            valid_alerts, valid_zone_ids
        )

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

    except (OSError, json.JSONDecodeError, ValueError) as error:
        print("Alert adapter error:", error)


if __name__ == "__main__":
    main()
