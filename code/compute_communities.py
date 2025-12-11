import pandas as pd
import networkx as nx
from pathlib import Path
import community as community_louvain  # python-louvain

base = Path(__file__).resolve().parent.parent
out_dir = base / "output"

# Load cleaned data
airports = pd.read_csv(out_dir / "canada_airports.csv")
edges = pd.read_csv(out_dir / "canada_routes_weighted.csv")

# Build directed graph then GWCC
G = nx.DiGraph()
for _, row in airports.iterrows():
    code = row["code"]
    G.add_node(code, name=row["Name"], city=row["City"], country=row["Country"])

for _, row in edges.iterrows():
    G.add_edge(row["source_code"], row["target_code"], weight=row["weight"])

components = list(nx.weakly_connected_components(G))
gwcc_nodes = max(components, key=len)
GWCC = G.subgraph(gwcc_nodes).copy()
print("GWCC nodes:", GWCC.number_of_nodes(), "GWCC edges:", GWCC.number_of_edges())

# Unweighted Louvain on undirected GWCC (ignore weights)
UG = GWCC.to_undirected()
part_unw = community_louvain.best_partition(UG)  # no weight argument
Q_unw = community_louvain.modularity(part_unw, UG)  # no weight argument

# Weighted Louvain (airline-count weights) – pass the edge attribute name as a string
part_w = community_louvain.best_partition(UG, weight="weight")
Q_w = community_louvain.modularity(part_w, UG, weight="weight")

print("Unweighted modularity Q:", Q_unw)
print("Weighted modularity Q:", Q_w)

# Save node -> community labels
rows = []
for n in UG.nodes():
    rows.append({
        "code": n,
        "name": UG.nodes[n]["name"],
        "city": UG.nodes[n]["city"],
        "community_unweighted": part_unw[n],
        "community_weighted": part_w[n],
    })

df = pd.DataFrame(rows)
df.to_csv(out_dir / "communities_louvain.csv", index=False)

# Summary: community sizes
size_unw = pd.Series(part_unw).value_counts().rename_axis("community").reset_index(name="size_unweighted")
size_w = pd.Series(part_w).value_counts().rename_axis("community").reset_index(name="size_weighted")

size_unw.to_csv(out_dir / "community_sizes_unweighted.csv", index=False)
size_w.to_csv(out_dir / "community_sizes_weighted.csv", index=False)

print("Saved communities_louvain.csv and size summaries.")