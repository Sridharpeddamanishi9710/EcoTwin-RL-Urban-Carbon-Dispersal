
# Schema Integration – EcoTwin

## 1. Introduction
This document explains how zone information and environmental alerts are integrated into the EcoTwin Reinforcement Learning system.

## 2. Zone Data
The zones.csv dataset stores information about different urban zones.

Important fields:
- zone_id: Unique identifier of each zone.
- zone_type: Type of urban area.
- base_co2_ppm: Initial CO2 concentration.
- emission_rate: Pollution emission rate.
- green_capacity: Available green capacity.

## 3. Environmental Alert Data
The active_alerts.json file stores environmental events extracted using NLP.

Important fields:
- alert_id: Unique alert identifier.
- zone_id: Associated urban zone.
- event_type: Type of pollution event.
- severity: Low, medium or high.
- emission_multiplier: Pollution impact factor.
- duration_hrs: Duration of the event.

## 4. Integration with Reinforcement Learning
The zone information provides the environmental state of the city.

Environmental alerts provide additional information about pollution events and their impact.

These inputs can be used by the RL environment to represent current urban conditions and evaluate possible actions.

## 5. Expected Outcome
Integration of zone data and environmental alerts provides structured input for the EcoTwin Reinforcement Learning model.

## 6. Pending Dependencies
Final integration requires the latest zones.csv and mapped active_alerts.json from the respective team members.
