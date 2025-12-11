import pandas as pd
import networkx as nx
from pathlib import Path

base = Path(__file__).resolve().parent.parent
out_dir = base / "output"

# Load cleaned data
airports = pd.read_csv(out_dir / "canada_airports.csv")
edges = pd.read_csv(out_dir / "canada_routes_weighted.csv")

# Build directed graph again from CSVs
G = nx.DiGraph()
for _, row in airports.iterrows():
    code = row["code"]
    G.add_node(
        code,
        name=row["Name"],
        city=row["City"],
        country=row["Country"],
        latitude=row["Latitude"],
        longitude=row["Longitude"],
    )

for _, row in edges.iterrows():
    G.add_edge(row["source_code"], row["target_code"], weight=row["weight"])

print("Total nodes:", G.number_of_nodes())
print("Total edges:", G.number_of_edges())

# Giant Weakly Connected Component (GWCC)
components = list(nx.weakly_connected_components(G))
components_sizes = [len(c) for c in components]
gwcc_nodes = max(components, key=len)
GWCC = G.subgraph(gwcc_nodes).copy()

print("Number of weak components:", len(components))
print("Largest component size (GWCC nodes):", GWCC.number_of_nodes())
print("GWCC edges:", GWCC.number_of_edges())

# Density and reciprocity (on full directed graph)
density = nx.density(G)
reciprocity = nx.reciprocity(G)

print("Density (directed):", density)
print("Reciprocity:", reciprocity)

# Average shortest path length on GWCC (treat as undirected for robustness)
UG = GWCC.to_undirected()
if nx.is_connected(UG):
    avg_path = nx.average_shortest_path_length(UG)
else:
    avg_path = None

print("Average shortest path length on GWCC (undirected):", avg_path)

# Save a small summary table
summary = {
    "total_nodes": [G.number_of_nodes()],
    "total_edges": [G.number_of_edges()],
    "num_weak_components": [len(components)],
    "gwcc_nodes": [GWCC.number_of_nodes()],
    "gwcc_edges": [GWCC.number_of_edges()],
    "density_directed": [density],
    "reciprocity": [reciprocity],
    "avg_shortest_path_gwcc_undirected": [avg_path],
}
pd.DataFrame(summary).to_csv(out_dir / "core_structure_summary.csv", index=False)
print("Saved core_structure_summary.csv")