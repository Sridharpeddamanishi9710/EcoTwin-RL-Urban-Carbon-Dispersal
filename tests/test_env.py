import numpy as np
from gymnasium.utils.env_checker import check_env

from env.ecotwin_env import EcoTwinEnv


def test_gymnasium_check_env():
    check_env(EcoTwinEnv(), skip_render_check=True)


def test_reset_and_step_contract():
    env = EcoTwinEnv()
    obs, _ = env.reset(seed=42)

    assert obs.shape == (9,)
    assert obs.dtype == np.float32

    for step in range(1, 25):
        obs, _, terminated, truncated, info = env.step(0)

        assert obs.shape == (9,)
        assert terminated is False
        assert {"mean_co2", "max_co2", "action_cost"} <= info.keys()
        assert truncated is (step == 24)


def test_seed_reproducibility():
    actions = [0, 1, 2, 3] * 6
    first_env = EcoTwinEnv()
    second_env = EcoTwinEnv()

    first_obs, _ = first_env.reset(seed=42)
    second_obs, _ = second_env.reset(seed=42)
    np.testing.assert_array_equal(first_obs, second_obs)

    for action in actions:
        first_obs, first_reward, _, _, _ = first_env.step(action)
        second_obs, second_reward, _, _, _ = second_env.step(action)
        np.testing.assert_array_equal(first_obs, second_obs)
        assert first_reward == second_reward
