
import re

def clean_text(text):
    # Convert text to lowercase
    text = text.lower()

    # Remove special characters and numbers
    text = re.sub(r'[^a-zA-Z\s]', '', text)

    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()

    return text


def preprocess_alerts(input_file, output_file):
    with open(input_file, "r", encoding="utf-8") as file:
        alerts = file.readlines()

    cleaned_alerts = []

    for alert in alerts:
        if alert.strip():
            cleaned_alerts.append(clean_text(alert))

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("\n".join(cleaned_alerts))

    print(f"Successfully processed {len(cleaned_alerts)} alerts.")


if __name__ == "__main__":
    preprocess_alerts(
        "data/raw/sample_alerts.txt",
        "data/processed/cleaned_alerts.txt"
    )
