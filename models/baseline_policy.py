from collections.abc import Callable
from pathlib import Path
import sys

import numpy as np

project_root = str(Path(__file__).resolve().parents[1])
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from env.ecotwin_env import EcoTwinEnv


def rule_based_action(obs: np.ndarray, safe_threshold: float = 450.0) -> int:
    co2 = np.asarray(obs)[:5]
    highest_co2 = np.max(co2)

    if highest_co2 <= safe_threshold:
        return 0
    if co2[0] == highest_co2:
        return 2
    if co2[1] == highest_co2 or co2[2] == highest_co2:
        return 1
    return 3


def evaluate_policy(
    policy_fn: Callable[[np.ndarray], int],
    episodes: int = 5,
    base_seed: int = 42,
) -> tuple[float, float, float]:
    if episodes <= 0:
        raise ValueError("episodes must be greater than zero")

    episode_rewards = []
    episode_mean_co2 = []
    episode_max_co2 = []

    for episode in range(episodes):
        env = EcoTwinEnv()
        obs, _ = env.reset(seed=base_seed + episode)
        total_reward = 0.0
        step_mean_co2 = []
        step_max_co2 = []
        terminated = False
        truncated = False

        while not (terminated or truncated):
            action = policy_fn(obs)
            obs, reward, terminated, truncated, info = env.step(action)
            total_reward += reward
            step_mean_co2.append(info["mean_co2"])
            step_max_co2.append(info["max_co2"])

        episode_rewards.append(total_reward)
        episode_mean_co2.append(float(np.mean(step_mean_co2)))
        episode_max_co2.append(float(np.max(step_max_co2)))

    return (
        float(np.mean(episode_rewards)),
        float(np.mean(episode_mean_co2)),
        float(np.mean(episode_max_co2)),
    )


def _random_action_factory(seed: int) -> Callable[[np.ndarray], int]:
    rng = np.random.default_rng(seed)
    return lambda _obs: int(rng.integers(0, 4))


if __name__ == "__main__":
    policies = (
        ("Random", _random_action_factory(42)),
        ("Rule-based", rule_based_action),
    )

    print("Policy evaluation (5 episodes, 24 steps each)")
    print(f"{'Policy':<12} {'Mean reward':>12} {'Mean CO2':>12} {'Max CO2':>12}")
    for name, policy in policies:
        mean_reward, mean_co2, max_co2 = evaluate_policy(policy, episodes=5, base_seed=42)
        print(f"{name:<12} {mean_reward:>12.2f} {mean_co2:>12.2f} {max_co2:>12.2f}")
