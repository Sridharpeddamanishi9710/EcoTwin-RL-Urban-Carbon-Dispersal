import json

import numpy as np
import pytest
from gymnasium.utils.env_checker import check_env

from env.ecotwin_env import EcoTwinEnv


def create_ppo_features(multipliers):
    """Create five PPO zone feature records for testing."""

    return [
        {
            "ppo_zone": f"PPO_Zone_{index + 1}",
            "average_emission_multiplier": multiplier,
        }
        for index, multiplier in enumerate(multipliers)
    ]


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


def test_nlp_multipliers_load_correctly(tmp_path):
    """Verify all five NLP multipliers are loaded in the correct order."""

    multipliers = [1.5, 1.6, 1.7, 1.8, 1.9]

    feature_path = tmp_path / "ppo_zone_features.json"

    feature_path.write_text(
        json.dumps(create_ppo_features(multipliers)),
        encoding="utf-8",
    )

    env = EcoTwinEnv(nlp_features_path=feature_path)

    np.testing.assert_allclose(
        env.emission_multipliers,
        multipliers,
    )


def test_nlp_multipliers_affect_emissions(tmp_path):
    """Verify NLP multipliers actually change CO2 concentrations."""

    neutral_path = tmp_path / "neutral_features.json"
    nlp_path = tmp_path / "nlp_features.json"

    neutral_path.write_text(
        json.dumps(create_ppo_features([1.0] * 5)),
        encoding="utf-8",
    )

    nlp_multipliers = [1.5, 1.6, 1.7, 1.8, 1.9]

    nlp_path.write_text(
        json.dumps(create_ppo_features(nlp_multipliers)),
        encoding="utf-8",
    )

    neutral_env = EcoTwinEnv(nlp_features_path=neutral_path)
    nlp_env = EcoTwinEnv(nlp_features_path=nlp_path)

    neutral_env.reset(seed=42)
    nlp_env.reset(seed=42)

    neutral_env.step(0)
    nlp_env.step(0)

    # Both environments use identical random conditions.
    # Higher NLP multipliers should produce higher CO2 values.
    assert np.all(nlp_env.co2 > neutral_env.co2)


def test_missing_nlp_file_uses_neutral_multipliers(tmp_path):
    """Verify a missing feature file defaults to multiplier 1.0."""

    missing_path = tmp_path / "missing_features.json"

    env = EcoTwinEnv(nlp_features_path=missing_path)

    np.testing.assert_array_equal(
        env.emission_multipliers,
        np.ones(5, dtype=np.float32),
    )


def test_observation_and_action_spaces_remain_unchanged():
    """Verify the original RL observation and action spaces."""

    env = EcoTwinEnv()

    assert env.observation_space.shape == (9,)
    assert env.action_space.n == 4
def test_invalid_multiplier_string_raises_error(tmp_path):
    """Reject non-numeric emission multipliers."""

    features = create_ppo_features([1.0] * 5)
    features[0]["average_emission_multiplier"] = "invalid"

    feature_path = tmp_path / "invalid_string.json"
    feature_path.write_text(json.dumps(features), encoding="utf-8")

    with pytest.raises(ValueError):
        EcoTwinEnv(nlp_features_path=feature_path)


def test_missing_multiplier_key_raises_error(tmp_path):
    """Reject records without an emission multiplier."""

    features = create_ppo_features([1.0] * 5)
    del features[0]["average_emission_multiplier"]

    feature_path = tmp_path / "missing_multiplier.json"
    feature_path.write_text(json.dumps(features), encoding="utf-8")

    with pytest.raises(ValueError):
        EcoTwinEnv(nlp_features_path=feature_path)


def test_duplicate_zone_raises_error(tmp_path):
    """Reject duplicate PPO zone identifiers."""

    features = create_ppo_features([1.0] * 5)
    features[1]["ppo_zone"] = "PPO_Zone_1"

    feature_path = tmp_path / "duplicate_zone.json"
    feature_path.write_text(json.dumps(features), encoding="utf-8")

    with pytest.raises(ValueError):
        EcoTwinEnv(nlp_features_path=feature_path)


def test_nan_multiplier_raises_error(tmp_path):
    """Reject NaN emission multipliers."""

    features = create_ppo_features([1.0] * 5)
    features[0]["average_emission_multiplier"] = float("nan")

    feature_path = tmp_path / "nan_multiplier.json"
    feature_path.write_text(json.dumps(features), encoding="utf-8")

    with pytest.raises(ValueError):
        EcoTwinEnv(nlp_features_path=feature_path)


def test_infinite_multiplier_raises_error(tmp_path):
    """Reject infinite emission multipliers."""

    features = create_ppo_features([1.0] * 5)
    features[0]["average_emission_multiplier"] = float("inf")

    feature_path = tmp_path / "infinite_multiplier.json"
    feature_path.write_text(json.dumps(features), encoding="utf-8")

    with pytest.raises(ValueError):
        EcoTwinEnv(nlp_features_path=feature_path)


def test_zero_multiplier_raises_error(tmp_path):
    """Reject zero emission multipliers."""

    features = create_ppo_features([1.0] * 5)
    features[0]["average_emission_multiplier"] = 0

    feature_path = tmp_path / "zero_multiplier.json"
    feature_path.write_text(json.dumps(features), encoding="utf-8")

    with pytest.raises(ValueError):
        EcoTwinEnv(nlp_features_path=feature_path)


def test_negative_multiplier_raises_error(tmp_path):
    """Reject negative emission multipliers."""

    features = create_ppo_features([1.0] * 5)
    features[0]["average_emission_multiplier"] = -1.0

    feature_path = tmp_path / "negative_multiplier.json"
    feature_path.write_text(json.dumps(features), encoding="utf-8")

    with pytest.raises(ValueError):
        EcoTwinEnv(nlp_features_path=feature_path)