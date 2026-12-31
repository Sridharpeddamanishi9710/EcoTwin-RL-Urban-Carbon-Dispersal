
import json
from pathlib import Path

import gymnasium as gym
import numpy as np
from gymnasium import spaces


class EcoTwinEnv(gym.Env):
    """Urban carbon environment with NLP-derived emission multipliers."""

    metadata = {"render_modes": []}

    num_zones = 5

    base_ppm = np.array(
        [435.0, 425.0, 420.0, 410.0, 398.0],
        dtype=np.float32,
    )

    emit_rates = np.array(
        [18.5, 16.0, 13.5, 8.0, 2.0],
        dtype=np.float32,
    )

    green_cap = np.array(
        [0.08, 0.12, 0.15, 0.25, 0.55],
        dtype=np.float32,
    )

    safe_threshold = 450.0
    max_steps = 24

    expected_zones = [
        "PPO_Zone_1",
        "PPO_Zone_2",
        "PPO_Zone_3",
        "PPO_Zone_4",
        "PPO_Zone_5",
    ]

    def __init__(self, nlp_features_path=None):
        super().__init__()

        # Locate the NLP-generated five-zone feature file.
        default_path = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "processed"
            / "ppo_zone_features.json"
        )

        self.nlp_features_path = (
            Path(nlp_features_path)
            if nlp_features_path is not None
            else default_path
        )

        # Load NLP-derived emission multipliers.
        self.emission_multipliers = (
            self._load_emission_multipliers()
        )

        # Preserve the existing four-action space.
        self.action_space = spaces.Discrete(4)

        # Preserve the existing nine-dimensional observation space.
        self.observation_space = spaces.Box(
            low=np.array(
                [350.0] * self.num_zones
                + [0.0, -1.0, -1.0, 0.0],
                dtype=np.float32,
            ),
            high=np.array(
                [700.0] * self.num_zones
                + [15.0, 1.0, 1.0, 1.0],
                dtype=np.float32,
            ),
            dtype=np.float32,
        )

        self.co2 = self.base_ppm.copy()
        self.wind_speed = 0.0
        self.wind_direction = 0.0
        self._step_count = 0

    def _load_emission_multipliers(self):
        """Load and validate NLP-derived emission multipliers."""

        # Use neutral multipliers if the feature file is unavailable.
        if not self.nlp_features_path.exists():
            return np.ones(
                self.num_zones,
                dtype=np.float32,
            )

        try:
            with self.nlp_features_path.open(
                "r",
                encoding="utf-8",
            ) as file:
                features = json.load(file)

            if not isinstance(features, list):
                raise ValueError(
                    "NLP features must be a JSON list."
                )

            if len(features) != self.num_zones:
                raise ValueError(
                    "Expected exactly five PPO zone records."
                )

            multipliers = []

            for expected_zone, record in zip(
                self.expected_zones,
                features,
            ):
                if not isinstance(record, dict):
                    raise ValueError(
                        "Each PPO zone record must be a JSON object."
                    )

                actual_zone = record.get("ppo_zone")

                if actual_zone != expected_zone:
                    raise ValueError(
                        f"Expected {expected_zone}, "
                        f"got {actual_zone!r}."
                    )

                multiplier = float(
                    record["average_emission_multiplier"]
                )

                if (
                    not np.isfinite(multiplier)
                    or multiplier <= 0
                ):
                    raise ValueError(
                        f"Invalid emission multiplier "
                        f"for {expected_zone}."
                    )

                multipliers.append(multiplier)

            return np.array(
                multipliers,
                dtype=np.float32,
            )

        except (json.JSONDecodeError, KeyError, TypeError) as error:
            raise ValueError(
                f"Invalid NLP feature file: "
                f"{self.nlp_features_path}"
            ) from error

    def _get_obs(self):
        """Construct the existing nine-dimensional observation."""

        return np.concatenate(
            (
                self.co2,
                np.array(
                    [
                        self.wind_speed,
                        np.sin(self.wind_direction),
                        np.cos(self.wind_direction),
                        (self._step_count % 24) / 24.0,
                    ],
                    dtype=np.float32,
                ),
            )
        ).astype(np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)

        self.co2 = self.base_ppm.copy()

        self.wind_speed = float(
            self.np_random.uniform(2.0, 10.0)
        )

        self.wind_direction = float(
            self.np_random.uniform(-np.pi, np.pi)
        )

        self._step_count = 0

        return self._get_obs(), {}

    def step(self, action):
        if not self.action_space.contains(action):
            raise ValueError(f"Invalid action: {action!r}")

        action_cost = (0.0, 2.5, 4.0, 3.0)[int(action)]

        mitigation = np.zeros(
            self.num_zones,
            dtype=np.float32,
        )

        if action == 1:
            mitigation[1] = 10.0
            mitigation[2] = 7.0

        elif action == 2:
            mitigation[0] = 14.0

        elif action == 3:
            mitigation = 4.5 + 3.0 * self.green_cap

        # Calculate zone activity.
        hour = self._step_count % 24

        morning_peak = np.exp(
            -0.5 * ((hour - 9.0) / 2.0) ** 2
        )

        evening_peak = np.exp(
            -0.5 * ((hour - 18.0) / 2.0) ** 2
        )

        traffic_factor = (
            1.0
            + 0.35 * morning_peak
            + 0.30 * evening_peak
        )

        industrial_activity = (
            1.0 if 7 <= hour < 20 else 0.35
        )

        activity = np.array(
            [
                industrial_activity,
                traffic_factor,
                traffic_factor,
                1.0,
                0.6,
            ],
            dtype=np.float32,
        )

        # Apply NLP-derived emission multipliers to all five zones.
        emissions = (
            self.emit_rates
            * activity
            * self.emission_multipliers
        )

        # Update wind conditions.
        self.wind_speed = float(
            np.clip(
                self.wind_speed
                + self.np_random.normal(0.0, 0.6),
                0.0,
                15.0,
            )
        )

        self.wind_direction = float(
            (
                self.wind_direction
                + self.np_random.normal(0.0, 0.15)
                + np.pi
            )
            % (2.0 * np.pi)
            - np.pi
        )

        # Calculate atmospheric dispersion.
        dispersion = (
            self.wind_speed
            * 2.4
            * (1.0 + 0.25 * self.green_cap)
        )

        noise = self.np_random.normal(
            0.0,
            0.8,
            size=self.num_zones,
        )

        delta = (
            0.6 * (emissions - mitigation)
            - 0.35 * dispersion
            + noise
        )

        # Update CO2 concentration.
        self.co2 = np.clip(
            self.co2 + delta,
            380.0,
            680.0,
        ).astype(np.float32)

        self._step_count += 1

        mean_co2 = float(np.mean(self.co2))
        max_co2 = float(np.max(self.co2))

        # Preserve the original reward formula.
        reward = -float(
            np.sum(
                np.maximum(
                    0.0,
                    self.co2 - self.safe_threshold,
                )
            ) * 0.1
            + action_cost
        )

        terminated = False
        truncated = self._step_count >= self.max_steps

        info = {
            "mean_co2": mean_co2,
            "max_co2": max_co2,
            "action_cost": action_cost,
        }

        return (
            self._get_obs(),
            reward,
            terminated,
            truncated,
            info,
        )
