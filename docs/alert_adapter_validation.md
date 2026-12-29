NLP Alert Adapter – Validation and RL Integration



Date: 22 December 2026

Contributor: Sneha

Project: EcoTwin – RL Urban Carbon Dispersal



Objective



Improve the NLP-to-RL alert adapter with robust input validation and zone-level aggregation.



Implementation



Added CSV-based zone ID validation using zones.csv.



Added checks for required alert fields.



Validated severity, event type, duration, and emission multiplier.



Rejected alerts containing invalid or unknown zone IDs.



Aggregated multiple alerts by zone.



Included all 13 zones, including zones without alerts.



Generated a separate validation report.



Validation Results



Metric



Result



Total records



13



Valid records



13



Invalid records



0



Total zones



13



Zones with alerts



13



Zones without alerts



0



Generated Outputs



data/processed/zone\_alert\_features.json



data/processed/alert\_adapter\_validation.json



Testing



Automated verification passed. All 13 zones were loaded, and all 13 alert records passed validation.



Outcome



The adapter now produces validated zone-level alert features suitable for downstream RL integration.

