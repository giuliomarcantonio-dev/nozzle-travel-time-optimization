import networkx as nx
from PTDPUtils import dist
import os
from datetime import datetime
import pickle
import json
from networkx.readwrite import json_graph


def build_graph(P, D, ):
    G = nx.Graph()

    # aggiungi nodi
    for node_id, cfg in D.items():
        cluster_id = node_id[0]

        G.add_node(
            node_id,
            config=cfg,
            cluster=cluster_id
        )
        

    # lista nodi
    nodes = list(D.keys())

    # aggiungi archi (completo)
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            n1 = nodes[i]
            n2 = nodes[j]

            c1 = D[n1]
            c2 = D[n2]

            w = dist(P, c1, c2) #metrica

            G.add_edge(n1, n2, weight=w)

    return G





def save_graph(G, folder="data/graphs", suffix=None):
    os.makedirs(folder, exist_ok=True)

    if suffix is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"graph_{timestamp}.json"
    else:
        filename = f"graph_{suffix}.json"

    path = os.path.join(folder, filename)

    data = json_graph.node_link_data(G)

    # Salva anche i metadati del grafo
    data["metric"] = G.graph.get("metric", "Linf")

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    print(f"Grafo salvato in: {path}")
    return path



if __name__ == "__main__":

    from io_utils import load_system_by_name, load_fields, get_latest_fields_file
    from instance_builder import build_cover_clusters

    system_path = "data/systems/system.json"
    fields_folder = "data/fields"

    fields_path = get_latest_fields_file(fields_folder)

    P = load_system_by_name(system_path, "PSF1")
    F = load_fields(fields_path)

    D, clusters = build_cover_clusters(P, F)

    G = build_graph(P, D, clusters)

    print("Numero nodi:", G.number_of_nodes())
    print("Numero archi:", G.number_of_edges())


print("/n--- SALVATAGGIO GRAFO ---")

#save_graph(G)