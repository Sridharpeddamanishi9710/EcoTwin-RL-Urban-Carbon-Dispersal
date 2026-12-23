
import unittest

from nlp.alert_state_adapter import (
    validate_alert,
    generate_zone_features
)


class TestAlertStateAdapter(unittest.TestCase):

    def setUp(self):
        self.valid_zones = {"Z01", "Z02", "Z03"}

        self.valid_alert = {
            "alert_id": "A001",
            "zone_id": "Z01",
            "event_type": "industrial_emission",
            "severity": "high",
            "duration_hrs": 2,
            "emission_multiplier": 1.5
        }

    def test_valid_alert(self):
        errors = validate_alert(
            self.valid_alert, self.valid_zones, 1
        )
        self.assertEqual(errors, [])

    def test_unknown_zone(self):
        alert = self.valid_alert.copy()
        alert["zone_id"] = "Z99"

        errors = validate_alert(alert, self.valid_zones, 1)
        self.assertTrue(any("Unknown zone ID" in e for e in errors))

    def test_invalid_severity(self):
        alert = self.valid_alert.copy()
        alert["severity"] = "extreme"

        errors = validate_alert(alert, self.valid_zones, 1)
        self.assertTrue(any("Invalid severity" in e for e in errors))

    def test_missing_alert_id(self):
        alert = self.valid_alert.copy()
        del alert["alert_id"]

        errors = validate_alert(alert, self.valid_zones, 1)
        self.assertTrue(any("alert_id" in e for e in errors))

    def test_invalid_duration(self):
        alert = self.valid_alert.copy()
        alert["duration_hrs"] = -2

        errors = validate_alert(alert, self.valid_zones, 1)
        self.assertTrue(any("duration_hrs" in e for e in errors))

    def test_multiple_alerts_same_zone(self):
        second_alert = self.valid_alert.copy()
        second_alert["alert_id"] = "A002"
        second_alert["severity"] = "low"
        second_alert["duration_hrs"] = 3
        second_alert["emission_multiplier"] = 2.5

        features = generate_zone_features(
            [self.valid_alert, second_alert],
            self.valid_zones
        )

        self.assertEqual(features["Z01"]["alert_count"], 2)
        self.assertEqual(features["Z01"]["total_duration_hrs"], 5)
        self.assertEqual(
            features["Z01"]["average_emission_multiplier"], 2.0
        )

    def test_zone_without_alerts(self):
        features = generate_zone_features(
            [self.valid_alert], self.valid_zones
        )

        self.assertEqual(features["Z02"]["alert_count"], 0)
        self.assertEqual(features["Z03"]["alert_count"], 0)

    def test_non_object_alert(self):
        errors = validate_alert(
            "invalid alert", self.valid_zones, 1
        )
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
