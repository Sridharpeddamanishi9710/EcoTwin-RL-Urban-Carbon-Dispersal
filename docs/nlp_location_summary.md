
# NLP Location Extraction Summary

## 1. Overview
This report summarizes location extraction from 30 environmental alerts using the NLP pipeline.

## 2. Extraction Results
- Total alerts processed: 30
- Unique locations identified: 6
- Unknown locations: 0
- Missing locations: 0

## 3. Location-wise Alert Distribution

| Location | Number of Alerts |
|---|---:|
| Pune | 25 |
| Chakan | 1 |
| Taloja | 1 |
| Kurla | 1 |
| Andheri | 1 |
| Mahape | 1 |
| Total | 30 |

## 4. Key Observations
- Pune has the highest number of alerts.
- Five other locations were identified.
- All 30 alerts contain a location.
- No alerts have an Unknown location.

## 5. Pending Integration
Mapping alerts to zone IDs requires the zones.csv dataset.
This integration will be completed after the zone dataset becomes available.

## 6. Conclusion
The NLP pipeline successfully extracted locations from all 30 sample environmental alerts and generated structured data for further spatial integration.
Get-Content nlp/map_alerts_to_zones.py