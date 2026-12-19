"""Build the EcoTwin spatial network (zones.csv, corridors.csv).

Owner: Krish Mangal (dev-krish)

Run from the repo root:
    python scripts/build_zone_network.py

Outputs (shared data contract, see Week 1 plan):
    data/processed/zones.csv
    data/processed/corridors.csv

Distances and wind-alignment angles are computed from zone coordinates
(haversine + initial bearing), so they stay consistent if lat/lon change.
Emission / CO2 / green-capacity values are calibrated baseline estimates
(see docs/data_sources.md) and can be replaced with real station aggregates.
"""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed"

# zone_id, zone_name, zone_type, lat, lon, base_co2_ppm, emission_rate, green_capacity
# emission_rate and green_capacity: simulation units, tCO2 per hour.
ZONES = [
    ("Z01", "Peenya Industrial Estate",   "Industrial",  13.0285, 77.5197, 468.0, 25.0, 0.2),
    ("Z02", "Yeshwanthpur Industrial Belt", "Industrial", 13.0239, 77.5509, 458.0, 18.0, 0.3),
    ("Z03", "Majestic Transit Hub",       "Transit Hub", 12.9774, 77.5726, 455.0, 14.0, 0.3),
    ("Z04", "MG Road Commercial District", "Commercial", 12.9756, 77.6068, 446.0, 10.5, 0.5),
    ("Z05", "Whitefield Tech Corridor",   "Commercial",  12.9698, 77.7500, 442.0,  9.0, 0.6),
    ("Z06", "Electronic City",            "Industrial",  12.8452, 77.6602, 462.0, 22.0, 0.4),
    ("Z07", "Silk Board Junction",        "Transit Hub", 12.9172, 77.6228, 458.0, 13.0, 0.3),
    ("Z08", "Koramangala",                "Residential", 12.9352, 77.6245, 434.0,  5.5, 1.0),
    ("Z09", "Jayanagar",                  "Residential", 12.9250, 77.5938, 432.0,  4.8, 1.2),
    ("Z10", "Hebbal",                     "Residential", 13.0358, 77.5970, 436.0,  5.0, 1.0),
    ("Z11", "Cubbon Park",                "Green Park",  12.9763, 77.5929, 421.0,  0.6, 7.5),
    ("Z12", "Lalbagh Botanical Garden",   "Green Park",  12.9507, 77.5848, 420.0,  0.5, 6.5),
    ("Z13", "Indiranagar",                "Residential", 12.9784, 77.6408, 438.0,  6.0, 0.9),
]

# Undirected adjacency links: (a, b, traffic_weight 0-1 = relative congestion/flow)
LINKS = [
    ("Z01", "Z02", 0.70), ("Z02", "Z03", 0.85), ("Z02", "Z10", 0.60),
    ("Z10", "Z03", 0.65), ("Z10", "Z11", 0.55), ("Z03", "Z04", 0.90),
    ("Z03", "Z11", 0.50), ("Z03", "Z12", 0.45), ("Z04", "Z11", 0.40),
    ("Z04", "Z13", 0.80), ("Z13", "Z05", 0.75), ("Z04", "Z08", 0.70),
    ("Z13", "Z08", 0.65), ("Z08", "Z07", 0.95), ("Z07", "Z06", 0.85),
    ("Z07", "Z09", 0.60), ("Z09", "Z12", 0.40), ("Z09", "Z08", 0.55),
    ("Z11", "Z12", 0.30), ("Z05", "Z08", 0.50),
]


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def bearing_deg(lat1, lon1, lat2, lon2):
    """Compass bearing source->target, 0=N, 90=E. Wind blowing FROM this
    direction's opposite carries CO2 along the corridor; the RL env compares
    this angle with wind direction to scale transfer."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    by_id = {z[0]: z for z in ZONES}

    with open(OUT / "zones.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["zone_id", "zone_name", "zone_type", "lat", "lon",
                    "base_co2_ppm", "emission_rate", "green_capacity"])
        w.writerows(ZONES)

    rows = []
    for a, b, tw in LINKS:
        za, zb = by_id[a], by_id[b]
        d = round(haversine_km(za[3], za[4], zb[3], zb[4]), 2)
        rows.append((a, b, d, tw, round(bearing_deg(za[3], za[4], zb[3], zb[4]), 1)))
        rows.append((b, a, d, tw, round(bearing_deg(zb[3], zb[4], za[3], za[4]), 1)))

    with open(OUT / "corridors.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_zone", "target_zone", "distance_km",
                    "traffic_weight", "wind_alignment_angle"])
        w.writerows(rows)

    print(f"zones.csv: {len(ZONES)} rows | corridors.csv: {len(rows)} directed rows")


if __name__ == "__main__":
    main()
