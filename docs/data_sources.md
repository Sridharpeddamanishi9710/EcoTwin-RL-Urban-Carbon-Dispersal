# Data Sources & Schema Documentation

**Owner:** Krish Mangal (`dev-krish`) | **Project:** EcoTwin | **Week 1**

This document records where every number in `data/processed/zones.csv` and
`data/processed/corridors.csv` comes from, its units, and licensing.

> **Honesty note (please read):** The two processed tables are a *baseline
> schema* for the digital twin. Zone coordinates are real Bengaluru locations.
> CO2 baselines, emission rates, green capacity, and traffic weights are
> **calibrated estimates** informed by the public sources below, not raw
> downloaded measurements. Replace them with real station aggregates
> (Section 3) before presenting any figure as measured data.

## 1. Candidate public datasets

| Domain | Source | What it provides | Access | Licence / terms |
|---|---|---|---|---|
| Air quality (PM2.5, PM10, NO2, CO, CO2-proxy) | **OpenAQ** (openaq.org) | Station-level pollutant time series, incl. Bengaluru CPCB/KSPCB stations | Free API / S3 archive | CC BY 4.0 (check per-provider terms) |
| Air quality (India official) | **CPCB CAAQMS** (airquality.cpcb.gov.in) and **data.gov.in** | Hourly AQI and pollutants from Indian continuous monitoring stations | Free download | Government Open Data Licence – India (GODL) |
| Global CO2 background | **NOAA GML Mauna Loa / global means** (gml.noaa.gov/ccgg) | Atmospheric CO2 ppm background (about 420-425 ppm) | Free download | Public domain (US Gov) |
| Gridded emissions | **EDGAR** (JRC, edgar.jrc.ec.europa.eu) | Sector-wise CO2 emissions per grid cell (industry, transport, residential) | Free download | CC BY 4.0 |
| Traffic flow | **Bengaluru Traffic Police / OpenCity.in** datasets; **Kaggle** urban traffic sets; **OpenStreetMap** road network | Congestion levels, road graph and distances | Free | ODbL (OSM); per-dataset licence otherwise |
| Wind speed/direction | **Open-Meteo** (open-meteo.com) or **NASA POWER** (power.larc.nasa.gov) | Hourly wind speed and direction at 10 m | Free API, no key | CC BY 4.0 (Open-Meteo); NASA open data |

Raw multi-MB downloads are **kept local** and not committed (repo rule).

## 2. How `zones.csv` was built

13 zones across Bengaluru: Industrial (Peenya, Yeshwanthpur, Electronic City),
Transit Hub (Majestic, Silk Board), Commercial (MG Road, Whitefield),
Residential (Koramangala, Jayanagar, Hebbal, Indiranagar), Green Park
(Cubbon Park, Lalbagh).

| Column | Type | Unit | Meaning / how derived |
|---|---|---|---|
| `zone_id` | str | – | Unique key `Z01..Z13` (joined by `active_alerts.json`) |
| `zone_name` | str | – | Real locality name |
| `zone_type` | str | – | Industrial / Commercial / Residential / Transit Hub / Green Park |
| `lat`, `lon` | float | degrees (WGS84) | Approximate zone centroid |
| `base_co2_ppm` | float | ppm | Urban baseline: ~420 ppm background (NOAA) plus an urban excess by land use (industrial/transit highest, parks lowest) |
| `emission_rate` | float | simulation tCO2/hour | Relative source strength by land use (industrial > transit > commercial > residential > park) |
| `green_capacity` | float | simulation tCO2/hour | Natural absorption (vegetation sink); highest in Green Park zones |

## 3. How `corridors.csv` was built

Each undirected link between adjacent zones is stored as **two directed rows**
(A->B and B->A), 20 links = 40 rows.

| Column | Type | Unit | Derivation |
|---|---|---|---|
| `source_zone`, `target_zone` | str | – | Zone ids |
| `distance_km` | float | km | Haversine distance between zone centroids (computed by script) |
| `traffic_weight` | float | 0-1 | Relative congestion/flow of the corridor (estimate; refine from traffic data) |
| `wind_alignment_angle` | float | degrees, 0=N, 90=E | Compass bearing from source to target. The RL environment compares it with wind direction: the closer the wind blows along this bearing, the more CO2 moves from source to target |

## 4. Reproducibility and next steps

- Regenerate both tables: `python scripts/build_zone_network.py`
- To replace estimates with measured data: pull OpenAQ/CPCB station values for
  the nearest station to each zone, take the mean over a chosen period, and
  write it into `base_co2_ppm` (note: stations rarely measure CO2 directly, so
  document any proxy used).
- Schema matches the shared data contract in the Week 1 plan; no column
  names or order were changed.

## 5. Known limitations

1. Values are calibrated estimates, not direct measurements (see note above).
2. `emission_rate` and `green_capacity` are in simulation units, not
   regulatory inventory units.
3. Zone centroids are approximate; distances are straight-line, not road
   distance.
