# Canadian Air Route Network – Project README

Author: Oseimobor Abumere Joshua  
Student ID: 202492785  
Course: COMP 6917 – Complex Networks  

## 1. Project Overview

This project models Canada’s domestic air transport system as a complex network.  
Nodes are Canadian airports and directed edges are Canada–Canada routes from the
OpenFlights dataset. Edge weights count how many distinct airlines operate each
ordered airport pair.

The analysis follows the 6‑step workflow:

1. Identify a dataset of interest.
2. Construct a proper graph model.
3. Determine a set of metrics.
4. Implement algorithms to compute the metrics.
5. Discover knowledge from the metrics.
6. Generate understanding of the problem.

The final report is `project_report.pdf` (compiled from `project_report.tex`).

## 2. Directory Structure

canadian_air_route/
├── README.md # This file
├── project_report.tex # LaTeX source of final report
├── project_report.pdf # Compiled report (for submission)
├── data/
│ ├── airports.csv
│ ├── airlines.csv
│ └── routes.csv
├── code/
│ ├── prepare_canada_graph.py
│ ├── compute_metrics.py
│ ├── compute_centralities.py
│ └── compute_communities.py
├── output/
│ ├── canada_airports.csv
│ ├── canada_routes_weighted.csv
│ ├── core_structure_summary.csv
│ ├── centralities_gwcc.csv
│ ├── top10_degree.csv
│ ├── top10_betweenness.csv
│ ├── communities_louvain.csv
│ ├── community_sizes_unweighted.csv
│ └── community_sizes_weighted.csv
└── figures/
└── fig_canadian_network.jpg

## 3. Environment and Dependencies

- Python 3.x  
- Required packages:
  - `pandas`
  - `networkx`
  - `python-louvain` (imported as `community`)
  - Cytoscape (for interactive visualization, not needed to rerun analysis)
- LaTeX distribution to compile the report

Install Python dependencies with:
python -m pip install pandas networkx python-louvain


## 4. How to Reproduce the Analysis

From the `canadian_air_route/` folder:


1. **Prepare the Canadian graph**
python code/prepare_canada_graph.py

- Loads `data/airports.csv` and `data/routes.csv`
- Filters to Canadian airports and Canada–Canada routes
- Removes self-loops
- Aggregates parallel edges; `weight` = distinct airline count
- Writes:
  - `output/canada_airports.csv`
  - `output/canada_routes_weighted.csv`


2. **Compute core structural metrics**
python code/compute_metrics.py

- Rebuilds the directed graph
- Extracts the giant weakly connected component (GWCC)
- Computes:
  - node/edge counts
  - number of weak components and GWCC size
  - directed density
  - reciprocity
  - average shortest path length on undirected GWCC
- Writes `output/core_structure_summary.csv`.


3. **Compute centralities**
python code/compute_centralities.py

- On the GWCC computes in/out/total degree, closeness, betweenness,
  and eigenvector centralities.
- Writes:
  - `output/centralities_gwcc.csv`
  - `output/top10_degree.csv`
  - `output/top10_betweenness.csv`
  - (and other top‑10 tables as configured).


4. **Compute communities**
python code/compute_communities.py

- Runs Louvain modularity on the undirected GWCC:
  - unweighted
  - weighted by edge `weight` (airline count)
- Writes:
  - `output/communities_louvain.csv`
  - `output/community_sizes_unweighted.csv`
  - `output/community_sizes_weighted.csv`.


5. **Compile the LaTeX report**
From `canadian_air_route/`:
pdflatex project_report.tex
The main output is `project_report.pdf`.

How to Regenerate the Network Figure
1. Open Cytoscape.  
2. Import network from file:
- `output/canada_routes_weighted.csv` (source = `source_code`,
  target = `target_code`, directed, weight = `weight`).
3. Import node table:
- `output/canada_airports.csv` as node attributes (key = `code`).
4. Apply a force‑directed layout.
5. Optionally, map:
- Node size → degree
- Edge width → `weight`
6. Export the view as PNG/JPEG and save as
`figures/fig_canadian_network.jpg`.


## 6. Notes and Limitations
- OpenFlights provides a static historical snapshot of routes; results
describe structural connectivity, not current schedules.
- Many small components exist; path‑based metrics are reported on the GWCC.
- Edge weights use airline counts only and do not encode flight frequency
or passenger volume.
