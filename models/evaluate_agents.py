from pathlib import Path
import sys

import numpy as np
from stable_baselines3 import PPO

project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from models.baseline_policy import evaluate_policy, rule_based_action


def _random_action_factory(seed: int):
    rng = np.random.default_rng(seed)
    return lambda _obs: int(rng.integers(0, 4))


if __name__ == "__main__":
    model_path = project_root / "models" / "ppo_ecotwin.zip"
    model = PPO.load(str(model_path))

    def ppo_action(obs: np.ndarray) -> int:
        action, _ = model.predict(obs, deterministic=True)
        return int(action)

    policies = (
        ("Random", _random_action_factory(42)),
        ("Rule-based", rule_based_action),
        ("PPO", ppo_action),
    )

    print("Policy evaluation (5 episodes, 24 steps each)")
    print(f"{'Policy':<12} {'Mean reward':>12} {'Mean CO2':>12} {'Max CO2':>12}")
    for name, policy in policies:
        mean_reward, mean_co2, max_co2 = evaluate_policy(
            policy,
            episodes=5,
            base_seed=42,
        )
        print(f"{name:<12} {mean_reward:>12.2f} {mean_co2:>12.2f} {max_co2:>12.2f}")
