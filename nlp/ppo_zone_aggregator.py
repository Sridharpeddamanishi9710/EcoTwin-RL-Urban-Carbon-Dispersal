import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = BASE_DIR / "data/processed/rl_zone_features.json"
MAPPING_FILE = BASE_DIR / "nlp/ppo_zone_mapping.json"
OUTPUT_FILE = BASE_DIR / "data/processed/ppo_zone_features.json"


def aggregate_ppo_zone_features(zone_features, mapping):
    """Aggregate 13 source-zone NLP features into five PPO zones."""

    if not isinstance(zone_features, list):
        raise ValueError("Zone features must be a list.")

    if not isinstance(mapping, dict) or len(mapping) != 5:
        raise ValueError("Mapping must contain exactly five PPO zones.")

    source_lookup = {}

    for record in zone_features:
        if not isinstance(record, dict):
            raise ValueError("Every zone feature must be a dictionary.")

        zone_id = record.get("zone_id")

        if not isinstance(zone_id, str) or not zone_id.strip():
            raise ValueError("Every source record needs a valid zone_id.")

        if zone_id in source_lookup:
            raise ValueError(f"Duplicate source zone: {zone_id}")

        source_lookup[zone_id] = record

    assigned_zones = [
        zone_id
        for config in mapping.values()
        for zone_id in config["source_zones"]
    ]

    if len(assigned_zones) != len(set(assigned_zones)):
        raise ValueError("A source zone is assigned more than once.")

    if set(assigned_zones) != set(source_lookup):
        raise ValueError("Mapping and source data zones do not match.")

    aggregated = []

    for ppo_zone, config in mapping.items():
        records = [
            source_lookup[zone_id]
            for zone_id in config["source_zones"]
        ]

        severity = {"low": 0, "med": 0, "high": 0}
        event_types = set()
        alert_count = 0
        total_duration = 0.0
        weighted_multiplier = 0.0

        for record in records:
            count = record["alert_count"]
            alert_count += count

            for level in severity:
                severity[level] += record["severity_counts"][level]

            event_types.update(record["event_types"])
            total_duration += record["total_duration_hrs"]
            weighted_multiplier += (
                count * record["average_emission_multiplier"]
            )

        average_multiplier = (
            weighted_multiplier / alert_count
            if alert_count > 0 else 1.0
        )

        aggregated.append({
            "ppo_zone": ppo_zone,
            "zone_type": config["zone_type"],
            "source_zones": config["source_zones"],
            "alert_count": alert_count,
            "severity_counts": severity,
            "event_types": sorted(event_types),
            "total_duration_hrs": total_duration,
            "average_emission_multiplier": round(average_multiplier, 4)
        })

    return aggregated


def main():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        zone_features = json.load(file)

    with MAPPING_FILE.open("r", encoding="utf-8-sig") as file:
        mapping = json.load(file)

    result = aggregate_ppo_zone_features(zone_features, mapping)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    print("Five-zone NLP aggregation completed.")
    print("Source zones:", len(zone_features))
    print("PPO zones:", len(result))
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

