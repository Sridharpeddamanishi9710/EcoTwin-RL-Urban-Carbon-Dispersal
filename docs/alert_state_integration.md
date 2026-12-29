NLP-to-RL Alert State Integration



1\. Overview



This module prepares NLP-extracted environmental alerts for integration with the Reinforcement Learning (RL) component of the EcoTwin project.



It converts mapped Bengaluru environmental alerts into structured, zone-level features.



2\. Input Dataset



File: data/processed/mapped\_bengaluru\_test\_alerts.json



The dataset contains 13 synthetic Bengaluru test alerts mapped to 13 zones (Z01–Z13).



Each alert includes:



Alert ID



Location



Event type



Severity



Emission multiplier



Duration in hours



Zone ID



3\. Implementation



File: nlp/alert\_state\_adapter.py



The adapter:



Reads mapped environmental alerts.



Groups alerts using their zone IDs.



Calculates the number of alerts per zone.



Counts low, medium and high severity alerts.



Collects unique event types.



Calculates total alert duration.



Calculates average emission multiplier.



Exports the aggregated features as JSON.



4\. Output Dataset



File: data/processed/zone\_alert\_features.json



Each zone contains:



alert\_count



severity\_counts



event\_types



total\_duration\_hrs



average\_emission\_multiplier



5\. Validation Results



Validation



Result



Alerts processed



13



Zones covered



13



High severity alerts



4



Medium severity alerts



5



Low severity alerts



4



Total alert duration



26 hours



Automated validation



Passed



All 13 zones passed the automated validation checks.



6\. RL Integration



The generated zone-level features can be used as additional environmental inputs when constructing the RL state.



They provide information about alert frequency, severity, event types, duration and emission multipliers for each zone.



The output is prepared for integration; it does not itself modify or train the RL model.



7\. Limitations



The Bengaluru alerts are synthetic test data.



Emission multipliers are simulation inputs, not measured emission values.



The adapter aggregates the supplied alerts and does not predict future pollution.



Original Pune and Mumbai alerts remain separate because the current zone dataset represents Bengaluru.



8\. Conclusion



The NLP-to-RL alert state adapter successfully converts mapped environmental alerts into structured zone-level features for all 13 Bengaluru zones. The output passed automated validation and is ready for integration testing with the RL component.

