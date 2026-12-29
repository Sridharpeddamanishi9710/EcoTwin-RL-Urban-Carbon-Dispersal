
import csv
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import nlp.alert_state_adapter as adapter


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
        errors = adapter.validate_alert(
            self.valid_alert, self.valid_zones, 1
        )
        self.assertEqual(errors, [])

    def test_unknown_zone(self):
        alert = self.valid_alert.copy()
        alert["zone_id"] = "Z99"
        errors = adapter.validate_alert(alert, self.valid_zones, 1)
        self.assertTrue(any("Unknown zone ID" in e for e in errors))

    def test_invalid_severity(self):
        alert = self.valid_alert.copy()
        alert["severity"] = "extreme"
        errors = adapter.validate_alert(alert, self.valid_zones, 1)
        self.assertTrue(any("Invalid severity" in e for e in errors))

    def test_missing_alert_id(self):
        alert = self.valid_alert.copy()
        del alert["alert_id"]
        errors = adapter.validate_alert(alert, self.valid_zones, 1)
        self.assertTrue(any("alert_id" in e for e in errors))

    def test_invalid_duration(self):
        alert = self.valid_alert.copy()
        alert["duration_hrs"] = -2
        errors = adapter.validate_alert(alert, self.valid_zones, 1)
        self.assertTrue(any("duration_hrs" in e for e in errors))

    def test_multiple_alerts_same_zone(self):
        second_alert = self.valid_alert.copy()
        second_alert["alert_id"] = "A002"
        second_alert["severity"] = "low"
        second_alert["duration_hrs"] = 3
        second_alert["emission_multiplier"] = 2.5

        features = adapter.generate_zone_features(
            [self.valid_alert, second_alert], self.valid_zones
        )

        self.assertEqual(features["Z01"]["alert_count"], 2)
        self.assertEqual(features["Z01"]["total_duration_hrs"], 5)
        self.assertEqual(
            features["Z01"]["average_emission_multiplier"], 2.0
        )

    def test_zone_without_alerts(self):
        features = adapter.generate_zone_features(
            [self.valid_alert], self.valid_zones
        )
        self.assertEqual(features["Z02"]["alert_count"], 0)
        self.assertEqual(features["Z03"]["alert_count"], 0)

    def test_non_object_alert(self):
        errors = adapter.validate_alert(
            "invalid alert", self.valid_zones, 1
        )
        self.assertTrue(errors)

    def test_whitespace_normalization(self):
        alert = self.valid_alert.copy()
        alert["zone_id"] = " Z01 "
        alert["severity"] = " HIGH "
        alert["event_type"] = " industrial_emission "

        errors = adapter.validate_alert(alert, self.valid_zones, 1)
        self.assertEqual(errors, [])

        normalized = adapter.normalize_alert(alert)
        self.assertEqual(normalized["zone_id"], "Z01")
        self.assertEqual(normalized["severity"], "high")
        self.assertEqual(
            normalized["event_type"], "industrial_emission"
        )

    def test_nan_duration_rejected(self):
        alert = self.valid_alert.copy()
        alert["duration_hrs"] = float("nan")
        errors = adapter.validate_alert(alert, self.valid_zones, 1)
        self.assertTrue(any("duration_hrs" in e for e in errors))

    def test_infinite_multiplier_rejected(self):
        alert = self.valid_alert.copy()
        alert["emission_multiplier"] = float("inf")
        errors = adapter.validate_alert(alert, self.valid_zones, 1)
        self.assertTrue(any("emission_multiplier" in e for e in errors))

    def test_duplicate_alert_ids_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)

            input_file = folder / "alerts.json"
            zones_file = folder / "zones.csv"
            output_file = folder / "features.json"
            report_file = folder / "report.json"

            duplicate_alert = self.valid_alert.copy()
            alerts = [self.valid_alert, duplicate_alert]

            input_file.write_text(
                json.dumps(alerts), encoding="utf-8"
            )

            with zones_file.open(
                "w", newline="", encoding="utf-8"
            ) as file:
                writer = csv.DictWriter(file, fieldnames=["zone_id"])
                writer.writeheader()
                writer.writerow({"zone_id": "Z01"})

            with (
                patch.object(adapter, "INPUT_FILE", input_file),
                patch.object(adapter, "ZONES_FILE", zones_file),
                patch.object(adapter, "OUTPUT_FILE", output_file),
                patch.object(adapter, "REPORT_FILE", report_file),
            ):
                with redirect_stdout(StringIO()):
                    adapter.main()

            report = json.loads(report_file.read_text(encoding="utf-8"))

            self.assertEqual(report["valid_records"], 1)
            self.assertEqual(report["invalid_records"], 1)
            self.assertTrue(
                any(
                    "Duplicate alert ID" in error
                    for error in report["validation_errors"][0]["errors"]
                )
            )

    def test_malformed_json_handled(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_file = Path(temp_dir) / "alerts.json"
            input_file.write_text("{invalid json", encoding="utf-8")

            with patch.object(adapter, "INPUT_FILE", input_file):
                output = StringIO()
                with redirect_stdout(output):
                    adapter.main()

            self.assertIn("Alert adapter error:", output.getvalue())


if __name__ == "__main__":
    unittest.main()
