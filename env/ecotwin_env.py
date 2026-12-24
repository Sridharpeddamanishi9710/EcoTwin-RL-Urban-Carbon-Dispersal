import gymnasium as gym
import numpy as np
from gymnasium import spaces


class EcoTwinEnv(gym.Env):
    """Urban carbon dispersal environment with five controllable zones."""

    metadata = {"render_modes": []}

    num_zones = 5
    base_ppm = np.array([435.0, 425.0, 420.0, 410.0, 398.0], dtype=np.float32)
    emit_rates = np.array([18.5, 16.0, 13.5, 8.0, 2.0], dtype=np.float32)
    green_cap = np.array([0.08, 0.12, 0.15, 0.25, 0.55], dtype=np.float32)
    safe_threshold = 450.0
    max_steps = 24

    def __init__(self):
        super().__init__()
        self.action_space = spaces.Discrete(4)
        self.observation_space = spaces.Box(
            low=np.array([350.0] * self.num_zones + [0.0, -1.0, -1.0, 0.0], dtype=np.float32),
            high=np.array([700.0] * self.num_zones + [15.0, 1.0, 1.0, 1.0], dtype=np.float32),
            dtype=np.float32,
        )
        self.co2 = self.base_ppm.copy()
        self.wind_speed = 0.0
        self.wind_direction = 0.0
        self._step_count = 0

    def _get_obs(self):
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
        self.wind_speed = float(self.np_random.uniform(2.0, 10.0))
        self.wind_direction = float(self.np_random.uniform(-np.pi, np.pi))
        self._step_count = 0
        return self._get_obs(), {}

    def step(self, action):
        if not self.action_space.contains(action):
            raise ValueError(f"Invalid action: {action!r}")

        action_cost = (0.0, 2.5, 4.0, 3.0)[int(action)]
        mitigation = np.zeros(self.num_zones, dtype=np.float32)
        if action == 1:
            mitigation[1] = 10.0
            mitigation[2] = 7.0
        elif action == 2:
            mitigation[0] = 14.0
        elif action == 3:
            mitigation = 4.5 + 3.0 * self.green_cap

        hour = self._step_count % 24
        morning_peak = np.exp(-0.5 * ((hour - 9.0) / 2.0) ** 2)
        evening_peak = np.exp(-0.5 * ((hour - 18.0) / 2.0) ** 2)
        traffic_factor = 1.0 + 0.35 * morning_peak + 0.30 * evening_peak
        industrial_activity = 1.0 if 7 <= hour < 20 else 0.35
        activity = np.array(
            [industrial_activity, traffic_factor, traffic_factor, 1.0, 0.6],
            dtype=np.float32,
        )
        emissions = self.emit_rates * activity

        self.wind_speed = float(np.clip(self.wind_speed + self.np_random.normal(0.0, 0.6), 0.0, 15.0))
        self.wind_direction = float(
            (self.wind_direction + self.np_random.normal(0.0, 0.15) + np.pi) % (2.0 * np.pi) - np.pi
        )
        dispersion = self.wind_speed * 2.4 * (1.0 + 0.25 * self.green_cap)
        noise = self.np_random.normal(0.0, 0.8, size=self.num_zones)
        delta = 0.6 * (emissions - mitigation) - 0.35 * dispersion + noise
        self.co2 = np.clip(self.co2 + delta, 380.0, 680.0).astype(np.float32)

        self._step_count += 1
        mean_co2 = float(np.mean(self.co2))
        max_co2 = float(np.max(self.co2))
        reward = -float(np.sum(np.maximum(0.0, self.co2 - self.safe_threshold)) * 0.1 + action_cost)
        terminated = False
        truncated = self._step_count >= self.max_steps
        info = {
            "mean_co2": mean_co2,
            "max_co2": max_co2,
            "action_cost": action_cost,
        }
        return self._get_obs(), reward, terminated, truncated, info
