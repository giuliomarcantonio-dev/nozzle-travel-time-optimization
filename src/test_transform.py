import json
from networkx.readwrite import json_graph
from solver_io import write_glkh_gtsp_file

from transform_utils import graph_to_gtsp_data, gtsp_to_atsp, atsp_to_stsp

import matplotlib.pyplot as plt
import networkx as nx



def load_graph_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return json_graph.node_link_graph(data, edges="links")


if __name__ == "__main__":
    graph_file = "data/graphs/graph_prova1_20260407_112856_f5_t1.json"

    G = load_graph_json(graph_file)

    gtsp_vertices, gtsp_distances, clusters, node_to_index, index_to_node = graph_to_gtsp_data(G)

    print("Numero vertici GTSP:", len(gtsp_vertices))
    print("Cluster trovati:", sorted(clusters.keys()))
    print("Shape GTSP matrix:", gtsp_distances.shape)

    atsp_distances, M = gtsp_to_atsp(gtsp_vertices, gtsp_distances)
    print("Shape ATSP matrix:", atsp_distances.shape)
    print("M:", M)

    stsp_distances = atsp_to_stsp(atsp_distances, M, scale=10)
    print("Shape STSP matrix:", stsp_distances.shape)

    write_glkh_gtsp_file(
    "test.gtsp",
    gtsp_vertices,
    gtsp_distances,
    clusters)

print("File GTSP scritto!")

pos = nx.spring_layout(G)

nx.draw(G, pos, with_labels=True)

plt.show()
