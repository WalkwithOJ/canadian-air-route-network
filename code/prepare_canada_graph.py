import pandas as pd
import networkx as nx
from pathlib import Path

base = Path(__file__).resolve().parent.parent
data_dir = base / "data"
out_dir = base / "output"
out_dir.mkdir(exist_ok=True)

# Load data
airports = pd.read_csv(data_dir / "airports.csv")
routes = pd.read_csv(data_dir / "routes.csv")

# 1) Keep only Canadian airports
ca_airports = airports[airports["Country"] == "Canada"].copy()

# Use IATA if present, otherwise ICAO, as the airport code
def pick_code(row):
    if isinstance(row["IATA"], str) and row["IATA"] != "":
        return row["IATA"]
    return row["ICAO"]

ca_airports["code"] = ca_airports.apply(pick_code, axis=1)

# 2) Keep routes where both endpoints are Canadian airports (by IATA/ICAO code)
ca_codes = set(ca_airports["code"])

ca_routes = routes[
    routes["Source Airport"].isin(ca_codes)
    & routes["Destination Airport"].isin(ca_codes)
].copy()

# Remove self-loops
ca_routes = ca_routes[ca_routes["Source Airport"] != ca_routes["Destination Airport"]]

# 3) Aggregate parallel edges: count distinct airlines per pair as weight
edge_weights = (
    ca_routes.groupby(["Source Airport", "Destination Airport"])["Airline"]
    .nunique()
    .reset_index()
)
edge_weights.columns = ["source_code", "target_code", "weight"]

# 4) Save clean node and edge tables
ca_airports.to_csv(out_dir / "canada_airports.csv", index=False)
edge_weights.to_csv(out_dir / "canada_routes_weighted.csv", index=False)

print("Canadian airports:", ca_airports.shape)
print("Canadian routes (aggregated):", edge_weights.shape)

# 5) Build directed graph
G = nx.DiGraph()

for _, row in ca_airports.iterrows():
    G.add_node(
        row["code"],
        name=row["Name"],
        city=row["City"],
        country=row["Country"],
        latitude=row["Latitude"],
        longitude=row["Longitude"],
    )

for _, row in edge_weights.iterrows():
    G.add_edge(row["source_code"], row["target_code"], weight=row["weight"])

print("Graph nodes:", G.number_of_nodes())
print("Graph edges:", G.number_of_edges())

# nx.write_gpickle(G, out_dir / "canada_routes_graph.gpickle")
