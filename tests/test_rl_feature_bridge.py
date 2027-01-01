
import unittest

from nlp.rl_feature_bridge import (
    build_rl_features,
    default_alert_features
)


class TestRLFeatureBridge(unittest.TestCase):

    def setUp(self):
        self.rl_states = [
            {
                "co2_ppm": 452.0,
                "wind_speed": 6.6,
                "zone_id": "Z01",
                "emission_rate": 25.0,
                "green_capacity": 0.2
            },
            {
                "co2_ppm": 480.0,
                "wind_speed": 5.5,
                "zone_id": "Z02",
                "emission_rate": 20.0,
                "green_capacity": 0.5
            }
        ]

        self.alert_features = {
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

    def test_rl_state_fields_are_preserved(self):
        result = build_rl_features(
            self.rl_states,
            self.alert_features
        )

        self.assertEqual(result[0]["co2_ppm"], 452.0)
        self.assertEqual(result[0]["zone_id"], "Z01")
        self.assertEqual(result[0]["emission_rate"], 25.0)

    def test_alert_features_are_added(self):
        result = build_rl_features(
            self.rl_states,
            self.alert_features
        )

        self.assertEqual(result[0]["alert_count"], 1)
        self.assertEqual(
            result[0]["severity_counts"]["high"], 1
        )
        self.assertEqual(
            result[0]["event_types"],
            ["industrial_emission"]
        )

    def test_zone_without_alerts_gets_default_values(self):
        result = build_rl_features(
            self.rl_states,
            self.alert_features
        )

        self.assertEqual(result[1]["alert_count"], 0)
        self.assertEqual(
            result[1]["severity_counts"],
            {"low": 0, "med": 0, "high": 0}
        )
        self.assertEqual(result[1]["event_types"], [])

    def test_all_rl_states_are_processed(self):
        result = build_rl_features(
            self.rl_states,
            self.alert_features
        )

        self.assertEqual(len(result), 2)

    def test_invalid_rl_state_is_rejected(self):
        with self.assertRaises(ValueError):
            build_rl_features(
                [{"co2_ppm": 450}],
                self.alert_features
            )

    def test_empty_zone_id_is_rejected(self):
        with self.assertRaises(ValueError):
            build_rl_features(
                [{"zone_id": " "}],
                self.alert_features
            )

    def test_empty_rl_states(self):
        result = build_rl_features(
            [],
            self.alert_features
        )

        self.assertEqual(result, [])

    def test_default_alert_features(self):
        defaults = default_alert_features()

        self.assertEqual(defaults["alert_count"], 0)
        self.assertEqual(defaults["total_duration_hrs"], 0.0)
        self.assertEqual(defaults["average_emission_multiplier"], 1.0)

if __name__ == "__main__":
    unittest.main()
