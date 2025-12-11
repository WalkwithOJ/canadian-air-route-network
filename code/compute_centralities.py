import pandas as pd
import networkx as nx
from pathlib import Path

base = Path(__file__).resolve().parent.parent
out_dir = base / "output"

# Load cleaned data
airports = pd.read_csv(out_dir / "canada_airports.csv")
edges = pd.read_csv(out_dir / "canada_routes_weighted.csv")

# Rebuild directed graph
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

# Giant Weakly Connected Component (GWCC)
components = list(nx.weakly_connected_components(G))
gwcc_nodes = max(components, key=len)
GWCC = G.subgraph(gwcc_nodes).copy()

print("GWCC nodes:", GWCC.number_of_nodes(), "GWCC edges:", GWCC.number_of_edges())

# Degree centrality (volume, directional prominence)
in_deg = dict(GWCC.in_degree())
out_deg = dict(GWCC.out_degree())
tot_deg = dict(GWCC.degree())

# Closeness (accessibility on GWCC)
closeness = nx.closeness_centrality(GWCC)

# Betweenness (brokerage along shortest paths)
betweenness = nx.betweenness_centrality(GWCC, normalized=True)

# Eigenvector (influence; use undirected view for stability)
UG = GWCC.to_undirected()
eigenvector = nx.eigenvector_centrality(UG, max_iter=1000)

# Build DataFrame of metrics
rows = []
for n in GWCC.nodes():
    rows.append({
        "code": n,
        "name": GWCC.nodes[n]["name"],
        "city": GWCC.nodes[n]["city"],
        "in_degree": in_deg.get(n, 0),
        "out_degree": out_deg.get(n, 0),
        "total_degree": tot_deg.get(n, 0),
        "closeness": closeness.get(n, 0.0),
        "betweenness": betweenness.get(n, 0.0),
        "eigenvector": eigenvector.get(n, 0.0),
    })

df = pd.DataFrame(rows)
df.to_csv(out_dir / "centralities_gwcc.csv", index=False)

# Also save top-10 tables (for quick use in report/slides)
top_deg = df.sort_values("total_degree", ascending=False).head(10)
top_clo = df.sort_values("closeness", ascending=False).head(10)
top_bet = df.sort_values("betweenness", ascending=False).head(10)
top_eig = df.sort_values("eigenvector", ascending=False).head(10)

top_deg.to_csv(out_dir / "top10_degree.csv", index=False)
top_clo.to_csv(out_dir / "top10_closeness.csv", index=False)
top_bet.to_csv(out_dir / "top10_betweenness.csv", index=False)
top_eig.to_csv(out_dir / "top10_eigenvector.csv", index=False)

print("Saved centralities_gwcc.csv and top-10 tables.")