import unittest

from nlp.ppo_zone_aggregator import aggregate_ppo_zone_features


class TestPPOZoneAggregator(unittest.TestCase):

    def setUp(self):
        self.mapping = {
            "PPO_Zone_1": {
                "zone_type": "Industrial",
                "source_zones": ["Z01", "Z02"]
            },
            "PPO_Zone_2": {
                "zone_type": "Transit Hub",
                "source_zones": ["Z03"]
            },
            "PPO_Zone_3": {
                "zone_type": "Commercial",
                "source_zones": ["Z04"]
            },
            "PPO_Zone_4": {
                "zone_type": "Residential",
                "source_zones": ["Z05"]
            },
            "PPO_Zone_5": {
                "zone_type": "Green Park",
                "source_zones": ["Z06"]
            }
        }

        self.features = [
            self.make_record("Z01", 2, {"low": 0, "med": 1, "high": 1}, ["industrial_emission"], 3, 2.0),
            self.make_record("Z02", 1, {"low": 1, "med": 0, "high": 0}, ["air_pollution"], 2, 1.5),
            self.make_record("Z03", 1, {"low": 0, "med": 1, "high": 0}, ["traffic_congestion"], 2, 1.4),
            self.make_record("Z04", 1, {"low": 1, "med": 0, "high": 0}, ["air_pollution"], 1, 1.2),
            self.make_record("Z05", 1, {"low": 0, "med": 0, "high": 1}, ["traffic_pollution"], 4, 1.8),
            self.make_record("Z06", 0, {"low": 0, "med": 0, "high": 0}, [], 0, 0.0)
        ]

    @staticmethod
    def make_record(zone_id, count, severity, events, duration, multiplier):
        return {
            "zone_id": zone_id,
            "alert_count": count,
            "severity_counts": severity,
            "event_types": events,
            "total_duration_hrs": duration,
            "average_emission_multiplier": multiplier
        }

    def test_aggregates_into_five_ppo_zones(self):
        result = aggregate_ppo_zone_features(self.features, self.mapping)
        self.assertEqual(len(result), 5)

    def test_alert_and_severity_totals(self):
        result = aggregate_ppo_zone_features(self.features, self.mapping)
        industrial = result[0]

        self.assertEqual(industrial["alert_count"], 3)
        self.assertEqual(
            industrial["severity_counts"],
            {"low": 1, "med": 1, "high": 1}
        )

    def test_weighted_emission_multiplier(self):
        result = aggregate_ppo_zone_features(self.features, self.mapping)
        self.assertEqual(
            result[0]["average_emission_multiplier"], 1.8333
        )

    def test_event_types_are_unique_and_sorted(self):
        result = aggregate_ppo_zone_features(self.features, self.mapping)
        self.assertEqual(
            result[0]["event_types"],
            ["air_pollution", "industrial_emission"]
        )

    def test_total_duration(self):
        result = aggregate_ppo_zone_features(self.features, self.mapping)
        self.assertEqual(result[0]["total_duration_hrs"], 5.0)

    def test_zero_alert_zone_uses_neutral_multiplier(self):
        result = aggregate_ppo_zone_features(self.features, self.mapping)
        self.assertEqual(
            result[4]["average_emission_multiplier"], 1.0
        )

    def test_duplicate_source_zone_rejected(self):
        duplicate = self.features + [self.features[0]]
        with self.assertRaises(ValueError):
            aggregate_ppo_zone_features(duplicate, self.mapping)

    def test_missing_source_zone_rejected(self):
        incomplete = self.features[:-1]
        with self.assertRaises(ValueError):
            aggregate_ppo_zone_features(incomplete, self.mapping)

    def test_extra_source_zone_rejected(self):
        extra = self.features + [
            self.make_record("Z07", 0, {"low": 0, "med": 0, "high": 0}, [], 0, 0.0)
        ]
        with self.assertRaises(ValueError):
            aggregate_ppo_zone_features(extra, self.mapping)

    def test_duplicate_mapping_assignment_rejected(self):
        duplicate_mapping = {
            key: dict(value) for key, value in self.mapping.items()
        }
        duplicate_mapping["PPO_Zone_2"]["source_zones"] = ["Z01"]

        with self.assertRaises(ValueError):
            aggregate_ppo_zone_features(self.features, duplicate_mapping)


if __name__ == "__main__":
    unittest.main()
