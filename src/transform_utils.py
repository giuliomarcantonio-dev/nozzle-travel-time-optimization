import numpy as np


def graph_to_gtsp_data(G):
    """
    Converte il grafo GTSP NetworkX nel formato dati base del progetto.

    Input:
        G = grafo NetworkX
            - nodi: tuple tipo (field_id, config_id)
            - attributi nodo:
                * cluster
                * config
            - archi con attributo:
                * weight

    Output:
        gtsp_vertices   = lista ordinata dei nodi
        gtsp_distances  = matrice distanze GTSP
        clusters        = dizionario cluster_id -> lista di nodi
        node_to_index   = mapping nodo -> indice nella matrice
        index_to_node   = mapping indice -> nodo
    """
    gtsp_vertices = list(G.nodes())

    node_to_index = {node: idx for idx, node in enumerate(gtsp_vertices)}
    index_to_node = {idx: node for idx, node in enumerate(gtsp_vertices)}

    n = len(gtsp_vertices)
    gtsp_distances = np.zeros((n, n))

    # Cluster
    clusters = {}
    for node in gtsp_vertices:
        cluster_id = G.nodes[node]["cluster"]
        if cluster_id not in clusters:
            clusters[cluster_id] = []
        clusters[cluster_id].append(node)

    # Matrice distanze dal grafo
    for i, node_i in enumerate(gtsp_vertices):
        for j, node_j in enumerate(gtsp_vertices):
            if i == j:
                continue

            if G.has_edge(node_i, node_j):
                gtsp_distances[i, j] = G[node_i][node_j]["weight"]
            else:
                gtsp_distances[i, j] = 1e6

    return gtsp_vertices, gtsp_distances, clusters, node_to_index, index_to_node




def gtsp_to_atsp(gtsp_vertices, gtsp_distances):
    """

    Input:
        gtsp_vertices   = lista dei nodi GTSP nel formato (field_id, config_id)
        gtsp_distances  = matrice distanze GTSP

        Trasformazione GTSP -> ATSP secondo Noon-Bean.

    si converte il GTSP in un problema TSP asimmetrico equivalente mantenendo i cluster.

    - archi interni al cluster a costo 0
    - archi proibiti a costo grande (2M)
    - archi tra cluster come M + costo originale

    La soluzione ATSP risultante permette di ricostruire un tour valido del GTSP originale.

    
        atsp_distances  = matrice distanze ATSP
        M               = costante grande usata nella trasformazione
    """
    n = len(gtsp_vertices)

    # Massima distanza GTSP
    M = np.max(gtsp_distances)
    M = M * n

    atsp_distances = np.zeros((n, n))

    for i, conf1 in enumerate(gtsp_vertices):
        for j, conf2 in enumerate(gtsp_vertices):
            # stesso cluster
            if conf1[0] == conf2[0]:
                # arco "naturale" interno al cluster a costo 0
                if (conf2[1] == conf1[1] + 1) or (
                    conf2[1] == 1 and not ((conf1[0], conf1[1] + 1) in gtsp_vertices)
                ):
                    atsp_distances[i, j] = 0
                else:
                    atsp_distances[i, j] = 2 * M

            # cluster diversi
            else:
                # configurazione successiva nel cluster di conf1
                if (conf1[0], conf1[1] + 1) in gtsp_vertices:
                    conf3 = (conf1[0], conf1[1] + 1)
                else:
                    conf3 = (conf1[0], 1)

                conf3_idx = gtsp_vertices.index(conf3)
                atsp_distances[i, j] = M + gtsp_distances[conf3_idx, j]

    return atsp_distances, M


def atsp_to_stsp(atsp_distances, M, scale=10):
   
    n = atsp_distances.shape[0]

    stsp_distances = np.zeros((2 * n, 2 * n))

    # blocchi U
    stsp_distances[:n, :n] = 2 * M
    stsp_distances[n:, n:] = 2 * M

    # blocchi C e C'
    stsp_distances2 = atsp_distances.copy()
    for i in range(n):
        stsp_distances2[i, i] = -2 * M

    stsp_distances[:n, n:] = np.transpose(stsp_distances2)
    stsp_distances[n:, :n] = stsp_distances2

    # shift per avere tutto non negativo
    stsp_distances = stsp_distances - np.min(stsp_distances)

    # scala + interi
    stsp_distances = np.round(stsp_distances * scale).astype(int)

    return stsp_distances

def stsp_tour_to_atsp_tour(stsp_tour, n):
    """

    Ricostruzione del tour ATSP a partire dal tour STSP.

    La trasformazione Jonker-Volgenant raddoppia i nodi,
    quindi il tour STSP contiene sia nodi originali
    sia nodi duplicati.

    rimuovo i duplicati e ricostruisco
    il tour sulla matrice ATSP originale.


    Conversione di un tour sulla matrice STSP raddoppiata
    in un tour sugli indici ATSP originali.

    stsp_tour: tour restituito da LKH sulla matrice 2n x 2n
    n: numero di nodi ATSP originali
    """

    atsp_tour = []

    for node in stsp_tour:
        original_node = node % n

        if len(atsp_tour) == 0 or atsp_tour[-1] != original_node:
            atsp_tour.append(original_node)

    if len(atsp_tour) > 1 and atsp_tour[0] == atsp_tour[-1]:
        atsp_tour.pop()

    return atsp_tour

def atsp_tour_to_gtsp_tour(atsp_tour, gtsp_vertices):
    gtsp_tour = []
    last_cluster = None

    for idx in atsp_tour:
        node = gtsp_vertices[idx]
        cluster = node[0]   # field_id

        if cluster != last_cluster:
            gtsp_tour.append(idx)
            last_cluster = cluster

    if len(gtsp_tour) > 1:
        first_cluster = gtsp_vertices[gtsp_tour[0]][0]
        last_cluster = gtsp_vertices[gtsp_tour[-1]][0]

        if first_cluster == last_cluster:
            gtsp_tour.pop()

    return gtsp_tour

def stsp_tour_to_gtsp_tour(stsp_tour, n):
    """
    Wrapper che ricostruisce direttamente il tour GTSP
    a partire dal tour STSP.

    Internamente applica:
    STSP -> ATSP -> GTSP
    """

    atsp_tour = stsp_tour_to_atsp_tour(
        stsp_tour,
        n
    )

    gtsp_tour = atsp_tour_to_gtsp_tour(
        atsp_tour
    )

    return gtsp_tour


def atsp_tour_to_stsp_tour(atsp_tour, n):
    """
    Costruisce un tour STSP iniziale a partire da un tour ATSP.

    Ogni nodo ATSP i viene rappresentato dal nodo i della
    matrice STSP. LKH completerà automaticamente il tour
    durante la ricerca locale.
    """

    return atsp_tour.copy()