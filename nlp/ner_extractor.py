
import spacy
import json
import re

from pathlib import Path

# Load spaCy English model
nlp = spacy.load("en_core_web_sm")

# Add custom location and event patterns
ruler = nlp.add_pipe(
    "entity_ruler",
    before="ner",
    config={"phrase_matcher_attr": "LOWER"}
)

patterns = [
    {"label": "LOCATION", "pattern": "Shivajinagar"},
    {"label": "LOCATION", "pattern": "Pimpri"},
    {"label": "LOCATION", "pattern": "Hinjewadi"},
    {"label": "LOCATION", "pattern": "Chakan"},
    {"label": "LOCATION", "pattern": "Swargate"},
    {"label": "LOCATION", "pattern": "Wakad"},
    {"label": "LOCATION", "pattern": "Baner"},
    {"label": "LOCATION", "pattern": "Hadapsar"},
    {"label": "LOCATION", "pattern": "Bhosari"},
    {"label": "LOCATION", "pattern": "Kothrud"},
    {"label": "LOCATION", "pattern": "Taloja"},
    {"label": "LOCATION", "pattern": "Chinchwad"},
    {"label": "LOCATION", "pattern": "Aundh"},
    {"label": "LOCATION", "pattern": "Katraj"},
    {"label": "LOCATION", "pattern": "Pimple Saudagar"},
    {"label": "LOCATION", "pattern": "Camp"},
    {"label": "LOCATION", "pattern": "Ranjangaon"},
    {"label": "LOCATION", "pattern": "Viman Nagar"},
    {"label": "LOCATION", "pattern": "Deccan"},
    {"label": "LOCATION", "pattern": "Kurla"},
    {"label": "LOCATION", "pattern": "Andheri"},
    {"label": "LOCATION", "pattern": "Kharadi"},
    {"label": "LOCATION", "pattern": "Magarpatta"},
    {"label": "LOCATION", "pattern": "Talegaon"},
    {"label": "LOCATION", "pattern": "Pashan"},
    {"label": "LOCATION", "pattern": "Dapodi"},
    {"label": "LOCATION", "pattern": "Mahape"},
    {"label": "LOCATION", "pattern": "Bavdhan"},
    {"label": "LOCATION", "pattern": "Kurkumbh"},
    {"label": "LOCATION", "pattern": "railway station"},
    {"label": "LOCATION", "pattern": "Pune railway station"},
    {"label": "LOCATION", "pattern": "Pune"},

    {"label": "EVENT", "pattern": "traffic"},
    {"label": "EVENT", "pattern": "fire"},
    {"label": "EVENT", "pattern": "industrial smoke"},
    {"label": "EVENT", "pattern": "construction"},
    {"label": "EVENT", "pattern": "chemical leak"},
    {"label": "EVENT", "pattern": "vehicle emissions"},
    {"label": "EVENT", "pattern": "garbage fire"},
    {"label": "EVENT", "pattern": "industrial pollution"},
]

ruler.add_patterns(patterns)


def extract_event(text):
    doc = nlp(text)

    locations = [
        ent.text for ent in doc.ents
        if ent.label_ == "LOCATION"
    ]

    events = [
        ent.text for ent in doc.ents
        if ent.label_ == "EVENT"
    ]

    # Determine event type
    if "fire" in text:
        event_type = "fire"
    elif "chemical leak" in text:
        event_type = "chemical_leak"
    elif "industrial smoke" in text or "industrial pollution" in text:
        event_type = "industrial_emission"
    elif "construction" in text or "dust" in text:
        event_type = "construction_dust"
    elif "traffic" in text or "vehicle emissions" in text:
        event_type = "traffic_emission"
    else:
        event_type = "air_pollution"

    # Determine severity
    if "severity high" in text or "high" in text or "toxic" in text:
        severity = "high"
    elif "moderate" in text:
        severity = "med"
    else:
        severity = "low"

    # Assign emission multiplier (sample rule-based values)
    multipliers = {
        "high": 2.0,
        "med": 1.5,
        "low": 1.2
    }

    return {
        "location": (
            "Pune" if "pune" in [loc.lower() for loc in locations]
            else locations[0] if locations else "Unknown"
        ),
        "event_type": event_type,
        "severity": severity,
        "emission_multiplier": multipliers[severity],
        "entities": [
            {"text": ent.text, "label": ent.label_}
            for ent in doc.ents
        ]
    }


def main():
    input_file = Path("data/processed/cleaned_alerts.txt")
    output_file = Path("data/processed/active_alerts.json")

    alerts = []

    with open(input_file, "r", encoding="utf-8") as file:
        lines = file.readlines()

    for index, line in enumerate(lines, start=1):
        if line.strip():
            result = extract_event(line.strip())

            alerts.append({
                "alert_id": f"A{index:03d}",
                **result,
                "duration_hrs": 2
            })

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(alerts, file, indent=4)

    print(f"Successfully extracted {len(alerts)} alerts.")
    print(f"Output saved to: {output_file}")


if __name__ == "__main__":
    main()
