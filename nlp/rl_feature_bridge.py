
import json
from pathlib import Path


ALERT_FEATURES_FILE = Path(
    "data/processed/zone_alert_features.json"
)

OUTPUT_FILE = Path(
    "data/processed/rl_zone_features.json"
)


def load_alert_features(file_path=ALERT_FEATURES_FILE):
    """Load zone-level alert features from the NLP adapter."""

    with file_path.open("r", encoding="utf-8") as file:
        features = json.load(file)

    if not isinstance(features, dict):
        raise ValueError("Alert features must be a JSON object.")

    return features


def default_alert_features():
    """Return default features for a zone without alerts."""

    return {
        "alert_count": 0,
        "severity_counts": {
            "low": 0,
            "med": 0,
            "high": 0
        },
        "event_types": [],
        "total_duration_hrs": 0.0,
        "average_emission_multiplier": 0.0
    }


def build_rl_features(rl_states, alert_features):
    """
    Merge RL state information with NLP alert features
    using zone_id as the common key.
    """

    combined_features = []

    for state in rl_states:
        if not isinstance(state, dict):
            raise ValueError("Each RL state must be a dictionary.")

        zone_id = state.get("zone_id")

        if not isinstance(zone_id, str) or not zone_id.strip():
            raise ValueError("Every RL state must have a valid zone_id.")

        zone_id = zone_id.strip()

        combined = state.copy()
        alerts = alert_features.get(
            zone_id,
            default_alert_features()
        )

        combined["alert_count"] = alerts["alert_count"]
        combined["severity_counts"] = alerts["severity_counts"]
        combined["event_types"] = alerts["event_types"]
        combined["total_duration_hrs"] = alerts["total_duration_hrs"]
        combined["average_emission_multiplier"] = (
            alerts["average_emission_multiplier"]
        )

        combined_features.append(combined)

    return combined_features


def main():
    try:
        alert_features = load_alert_features()

        # Example RL states matching UrbanCarbonEnv._get_state().
        # Replace these examples with actual states from the RL environment
        # when integration is performed.
        rl_states = [
            {
                "co2_ppm": 452.0,
                "wind_speed": 6.6,
                "zone_id": "Z01",
                "emission_rate": 25.0,
                "green_capacity": 0.2
            }
        ]

        combined = build_rl_features(
            rl_states,
            alert_features
        )

        OUTPUT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with OUTPUT_FILE.open("w", encoding="utf-8") as file:
            json.dump(combined, file, indent=4)

        print("NLP-to-RL feature bridge completed.")
        print("RL states processed:", len(combined))
        print("Output:", OUTPUT_FILE)

    except (OSError, json.JSONDecodeError, ValueError, KeyError) as error:
        print("RL feature bridge error:", error)


if __name__ == "__main__":
    main()
