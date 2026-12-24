from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
from stable_baselines3 import PPO

project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from models.baseline_policy import evaluate_policy, rule_based_action


def _random_action_factory(seed: int):
    rng = np.random.default_rng(seed)
    return lambda _obs: int(rng.integers(0, 4))


def main() -> None:
    model_path = project_root / "models" / "ppo_ecotwin.zip"
    model = PPO.load(str(model_path))

    def ppo_action(obs: np.ndarray) -> int:
        action, _ = model.predict(obs, deterministic=True)
        return int(action)

    policies = (
        ("Random", _random_action_factory(42)),
        ("Rule-based", rule_based_action),
        ("PPO (100k)", ppo_action),
    )
    results = []

    for name, policy in policies:
        metrics = evaluate_policy(policy, episodes=5, base_seed=42)
        results.append((name, *metrics))

    print("Policy evaluation (5 episodes, 24 steps each)")
    print(f"{'Policy':<12} {'Mean reward':>12} {'Mean CO2':>12} {'Max CO2':>12}")
    for name, mean_reward, mean_co2, max_co2 in results:
        print(f"{name:<12} {mean_reward:>12.2f} {mean_co2:>12.2f} {max_co2:>12.2f}")

    policy_names = [row[0] for row in results]
    metric_specs = (
        ("Mean Reward", 1),
        ("Mean CO2", 2),
        ("Max CO2", 3),
    )
    colors = ("#4C78A8", "#F58518", "#54A24B")
    figure, axes = plt.subplots(1, 3, figsize=(13, 4.5))

    for axis, (title, metric_index) in zip(axes, metric_specs):
        values = [row[metric_index] for row in results]
        axis.bar(policy_names, values, color=colors)
        axis.set_title(title)
        axis.set_ylabel(title)
        axis.grid(axis="y", linestyle="--", alpha=0.3)
        axis.set_axisbelow(True)
        axis.tick_params(axis="x", rotation=15)

    figure.suptitle("Week 2 Policy Benchmarks")
    figure.tight_layout()

    chart_path = project_root / "docs" / "week2_benchmark.png"
    chart_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(chart_path, dpi=180, bbox_inches="tight")
    plt.close(figure)
    print(f"Saved benchmark chart to {chart_path.relative_to(project_root)}")


if __name__ == "__main__":
    main()
