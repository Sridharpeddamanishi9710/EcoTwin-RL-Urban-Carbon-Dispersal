from pathlib import Path
import sys

from stable_baselines3 import PPO

project_root = Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from env.ecotwin_env import EcoTwinEnv


def train_ppo(
    total_timesteps: int = 20000,
    model_path: str = "models/ppo_ecotwin.zip",
    seed: int = 42,
) -> None:
    env = EcoTwinEnv()
    env.reset(seed=seed)
    model = PPO("MlpPolicy", env, verbose=0, seed=seed)
    model.learn(total_timesteps=total_timesteps)

    saved_path = Path(model_path)
    if not saved_path.is_absolute():
        saved_path = project_root / saved_path
    model.save(str(saved_path))


if __name__ == "__main__":
    train_ppo()
    print("Training complete: saved models/ppo_ecotwin.zip after 20000 timesteps.")
