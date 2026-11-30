import json
import os
from networkx.readwrite import json_graph
from transform_utils import graph_to_gtsp_data
from solver_io import (
    write_glkh_gtsp_file,
    write_glkh_par_file,
    read_glkh_tour_file,
)


def load_graph_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return json_graph.node_link_graph(data, edges="links")



if __name__ == "__main__":
    graph_file = "data/graphs/graph_prova1_20260427_145707_PSF1_f5_t1.json"

    G = load_graph_json(graph_file)

    print("\n--- CHECK PESI NEL GRAFO ---")
    for i, (u, v, data) in enumerate(G.edges(data=True)):
        if i >= 5:
            break
    print(u, "->", v, data["weight"], type(data["weight"]))
    
    

    gtsp_vertices, gtsp_distances, clusters, node_to_index, index_to_node = graph_to_gtsp_data(G)
    # file temporanei
    gtsp_file = "test.gtsp"
    glkh_dir = "GLKH-1.1"
    par_file = os.path.join(glkh_dir, "test_auto.par")
    tour_file = os.path.join(glkh_dir, "output_auto.tour")

    # 1. scrivo gtsp
    write_glkh_gtsp_file(
        gtsp_file,
        gtsp_vertices,
        gtsp_distances,
        clusters,
        scale=1000
    )
    print("GTSP scritto:", gtsp_file)

    print("\n--- CHECK MATRICE NEL FILE GTSP ---")
with open(gtsp_file, "r", encoding="utf-8") as f:
    lines = f.readlines()

inside_matrix = False
printed = 0

for line in lines:
    line = line.strip()

    if line == "EDGE_WEIGHT_SECTION":
        inside_matrix = True
        continue

    if line == "GTSP_SET_SECTION":
        break

    if inside_matrix and line:
        print(line)
        printed += 1

    if printed >= 5:
        break

    # 2. scrivo par
    write_glkh_par_file(
        par_file,
        "../test.gtsp",
        "output_auto.tour",
        runs=1
    )
    print("PAR scritto:", par_file)

    # 3. lancio GLKH
    old_cwd = os.getcwd()
    os.chdir(glkh_dir)
    os.system("./GLKH test_auto.par")
    os.chdir(old_cwd)

    # 4. leggo tour
    order = read_glkh_tour_file(tour_file)
    print("Ordine GLKH (0-based):", order)

    # 5. riconversione indici -> nodi
    node_tour = [index_to_node[i] for i in order]
    print("Tour nodi GTSP:", node_tour)