import pandas as pd


class UrbanCarbonEnv:
    """
    Custom simulation environment for urban carbon management.
    """

    ACTIONS = {
        0: "maintain_current_state",
        1: "emission_reduction",
        2: "strong_emission_reduction"
    }

    def __init__(self, telemetry_path, zones_path):
        self.telemetry = pd.read_csv(telemetry_path)
        self.zones = pd.read_csv(zones_path)

        self.max_steps = min(len(self.telemetry), len(self.zones))
        self.current_step = 0
        self.current_co2 = None

    def _get_state(self):
        reading = self.telemetry.iloc[self.current_step]
        zone = self.zones.iloc[self.current_step]

        return {
            "co2_ppm": round(float(self.current_co2), 2),
            "wind_speed": float(reading["wind_speed"]),
            "zone_id": zone["zone_id"],
            "emission_rate": float(zone["emission_rate"]),
            "green_capacity": float(zone["green_capacity"])
        }

    def reset(self):
        self.current_step = 0
        self.current_co2 = float(self.telemetry.iloc[0]["co2_ppm"])

        return self._get_state()

    def step(self, action):
        if action not in self.ACTIONS:
            raise ValueError("Invalid action. Choose 0, 1, or 2.")

        state = self._get_state()

        reductions = {
            0: 0,
            1: 5,
            2: 10
        }

        reduction = reductions[action] * (
            1 + state["green_capacity"] / 10
        )

        old_co2 = self.current_co2
        new_co2 = max(0, old_co2 - reduction)

        reward = (old_co2 - new_co2) - (action * 0.5)

        self.current_step += 1
        done = self.current_step >= self.max_steps

        if not done:
            self.current_co2 = max(
                0,
                float(self.telemetry.iloc[self.current_step]["co2_ppm"])
                - reduction
            )
            next_state = self._get_state()
        else:
            next_state = None

        info = {
            "action": self.ACTIONS[action],
            "previous_co2": round(old_co2, 2),
            "simulated_co2_after_action": round(new_co2, 2)
        }

        return next_state, reward, done, info


if __name__ == "__main__":
    env = UrbanCarbonEnv(
        "data/processed/urban_telemetry.csv",
        "data/processed/zones.csv"
    )

    state = env.reset()
    print("Initial State:", state)

    next_state, reward, done, info = env.step(1)

    print("\nNext State:", next_state)
    print("Reward:", reward)
    print("Done:", done)
    print("Info:", info)