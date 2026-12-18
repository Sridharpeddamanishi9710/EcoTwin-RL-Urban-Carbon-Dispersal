
import pandas as pd


CO2_THRESHOLD = 500
HIGH_CO2_THRESHOLD = 600
LOW_WIND_THRESHOLD = 5


def baseline_policy(co2_ppm, wind_speed):
    """
    Select a simple environmental action using CO2 and wind speed.
    """

    if co2_ppm >= HIGH_CO2_THRESHOLD and wind_speed < LOW_WIND_THRESHOLD:
        return "strong_emission_reduction"

    elif co2_ppm >= CO2_THRESHOLD:
        return "emission_reduction"

    else:
        return "maintain_current_state"


def evaluate_policy(data):
    """
    Apply the baseline policy to every telemetry record.
    """

    data["recommended_action"] = data.apply(
        lambda row: baseline_policy(
            row["co2_ppm"],
            row["wind_speed"]
        ),
        axis=1
    )

    return data


if __name__ == "__main__":

    file_path = "data/processed/urban_telemetry.csv"

    telemetry = pd.read_csv(file_path)

    results = evaluate_policy(telemetry)

    print("\nBaseline Policy Results")
    print(results.to_string(index=False))

    print("\nAction Distribution")
    print(results["recommended_action"].value_counts())
