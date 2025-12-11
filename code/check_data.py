import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent  # goes up to canadian_air_route
data_dir = base / "data"

airports = pd.read_csv(data_dir / "airports.csv")
airlines = pd.read_csv(data_dir / "airlines.csv")
routes = pd.read_csv(data_dir / "routes.csv")

print("Airports shape:", airports.shape)
print("Airlines shape:", airlines.shape)
print("Routes shape:", routes.shape)
print("\nFirst 5 airports rows:")
print(airports.head())
print("\nFirst 5 routes rows:")
print(routes.head())