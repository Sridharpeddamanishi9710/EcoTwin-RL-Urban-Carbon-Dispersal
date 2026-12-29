import unittest
from unittest.mock import patch

from nlp.live_rl_integration import collect_rl_states
from nlp.rl_feature_bridge import build_rl_features


class TestLiveRLIntegration(unittest.TestCase):

    @patch("nlp.live_rl_integration.UrbanCarbonEnv")
    def test_collects_actual_environment_states(self, mock_env):
        instance = mock_env.return_value

        instance.reset.return_value = {
            "zone_id": "Z01",
            "co2_ppm": 452.0
        }

        instance.step.side_effect = [
            (
                {"zone_id": "Z02", "co2_ppm": 620.0},
                0,
                False,
                {}
            ),
            (
                None,
                0,
                True,
                {}
            )
        ]

        states = collect_rl_states()

        self.assertEqual(len(states), 2)
        self.assertEqual(
            [state["zone_id"] for state in states],
            ["Z01", "Z02"]
        )
        self.assertEqual(instance.step.call_count, 2)

    def test_combines_rl_states_with_nlp_features(self):
        rl_states = [
            {
                "zone_id": "Z01",
                "co2_ppm": 452.0,
                "wind_speed": 6.6
            }
        ]

        alert_features = {
            "Z01": {
                "alert_count": 1,
                "severity_counts": {
                    "low": 0,
                    "med": 0,
                    "high": 1
                },
                "event_types": ["industrial_emission"],
                "total_duration_hrs": 3.0,
                "average_emission_multiplier": 2.0
            }
        }

        result = build_rl_features(rl_states, alert_features)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["zone_id"], "Z01")
        self.assertEqual(result[0]["alert_count"], 1)
        self.assertEqual(result[0]["severity_counts"]["high"], 1)
        self.assertEqual(
            result[0]["event_types"],
            ["industrial_emission"]
        )


if __name__ == "__main__":
    unittest.main()