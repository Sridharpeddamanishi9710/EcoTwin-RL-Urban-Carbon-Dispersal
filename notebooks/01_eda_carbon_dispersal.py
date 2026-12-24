
import pandas as pd
import numpy as np
import os

# Create sample urban CO2 and wind data
np.random.seed(42)

hours = list(range(24))

data = {
    "hour": hours,
    "co2_ppm": np.random.randint(350, 650, 24),
    "wind_speed": np.round(np.random.uniform(1, 15, 24), 2),
    "wind_direction": np.random.choice(
        ["North", "South", "East", "West"], 24
    )
}

df = pd.DataFrame(data)

# Create output folder
os.makedirs("data/processed", exist_ok=True)

# Save generated data
df.to_csv("data/processed/urban_telemetry.csv", index=False)

# Basic EDA
print("\n===== URBAN CO2 AND WIND ANALYSIS =====")

print("\nFirst 5 records:")
print(df.head())

print("\nCO2 Statistics:")
print(df["co2_ppm"].describe())

# Find peak CO2 hour
peak_index = df["co2_ppm"].idxmax()
peak_hour = df.loc[peak_index, "hour"]
peak_co2 = df.loc[peak_index, "co2_ppm"]

print("\nPeak CO2:")
print("Hour:", peak_hour)
print("CO2 Level:", peak_co2, "ppm")

# Average wind speed
avg_wind = df["wind_speed"].mean()
print("\nAverage Wind Speed:", round(avg_wind, 2), "km/h")

# Analyze relationship between CO2 and wind
correlation = df["co2_ppm"].corr(df["wind_speed"])

print("\nCO2 and Wind Correlation:", round(correlation, 2))

if correlation < 0:
    print("Higher wind speed is associated with lower CO2 levels.")
else:
    print("No negative CO2-wind relationship observed in this sample.")

print("\nData saved to data/processed/urban_telemetry.csv")
