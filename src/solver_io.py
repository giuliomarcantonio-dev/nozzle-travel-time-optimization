def write_glkh_gtsp_file(
    filepath,
    gtsp_vertices,
    gtsp_distances,
    clusters,
    scale
):
    """
    Scrive file .gtsp per GLKH
    """

    n = len(gtsp_vertices)

    # mapping indice → cluster
    index_to_cluster = []
    for node in gtsp_vertices:
        index_to_cluster.append(node[0])  # field_id

    with open(filepath, "w") as f:
        f.write("NAME: problem\n")
        f.write("TYPE: GTSP\n")
        f.write(f"DIMENSION: {n}\n")
        f.write(f"GTSP_SETS: {len(clusters)}\n")
        f.write("EDGE_WEIGHT_TYPE: EXPLICIT\n")
        f.write("EDGE_WEIGHT_FORMAT: FULL_MATRIX\n\n")

        # matrice USIAMO I FLOAT
        f.write("EDGE_WEIGHT_SECTION\n")
        for i in range(n):
            row = " ".join(
                str(int(round(gtsp_distances[i, j] * scale)))
                for j in range(n)
)
            f.write(row + "\n")

        f.write("\n")

        # cluster
        f.write("GTSP_SET_SECTION\n")

        cluster_map = {}
        for idx, node in enumerate(gtsp_vertices):
            c = node[0]
            if c not in cluster_map:
                cluster_map[c] = []
            cluster_map[c].append(idx + 1)  # 1-based

        set_id = 1
        for c in sorted(cluster_map.keys()):
            nodes = " ".join(map(str, cluster_map[c]))
            f.write(f"{set_id} {nodes} -1\n")
            set_id += 1

        f.write("EOF\n")


def write_glkh_par_file(par_path, problem_file, output_tour_file, runs=1):
    """
    Scrive il file .par per GLKH.
    """
    with open(par_path, "w") as f:
        f.write(f"PROBLEM_FILE = {problem_file}\n")
        f.write(f"OUTPUT_TOUR_FILE = {output_tour_file}\n")
        f.write(f"RUNS = {runs}\n")


def read_glkh_tour_file(tour_path):
    """
    Legge il file .tour prodotto da GLKH e restituisce
    una lista di indici 0-based.
    """
    order = []

    with open(tour_path, "r") as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()
        if line.isdigit():
            order.append(int(line) - 1)

    return order

def write_lkh_tsp_file(filepath, matrix, scale):
    n = matrix.shape[0]

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("NAME: problem\n")
        f.write("TYPE: TSP\n")
        f.write(f"DIMENSION: {n}\n")
        f.write("EDGE_WEIGHT_TYPE: EXPLICIT\n")
        f.write("EDGE_WEIGHT_FORMAT: FULL_MATRIX\n")
        f.write("EDGE_WEIGHT_SECTION\n")

        for i in range(n):
            row = " ".join(
                str(int(round(matrix[i, j] * scale)))
                for j in range(n)
            )
            f.write(row + "\n")

        f.write("EOF\n")

def write_lkh_par_file(par_path, problem_file, output_tour_file,initial_tour_file=None):
    with open(par_path, "w", encoding="utf-8") as f:
        f.write(f"PROBLEM_FILE = {problem_file}\n")
        if initial_tour_file is not None:
            f.write(f"INITIAL_TOUR_FILE = {initial_tour_file}\n")
        f.write(f"OUTPUT_TOUR_FILE = {output_tour_file}\n")
        f.write("RUNS = 1\n")
        f.write("TRACE_LEVEL = 1\n")

def read_lkh_tour_file(filepath):
    tour = []

    inside_tour = False

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if line == "TOUR_SECTION":
                inside_tour = True
                continue

            if not inside_tour:
                continue

            if line == "-1" or line == "EOF":
                break

            node = int(line) - 1
            tour.append(node)

    return tour

def read_concorde_sol_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        numbers = []

        for line in f:
            numbers.extend([int(x) for x in line.split()])

    n = numbers[0]
    tour = numbers[1:]

    if len(tour) != n:
        print(f"WARNING: tour Concorde lungo {len(tour)}, atteso {n}")

    return tour

def write_vroom_input_file(filepath, distances, scale=1000):
    import json
    import numpy as np

    int_distances = np.round(distances * scale).astype(int).tolist()
    n = len(int_distances)

    data = {
        "matrices": {
            "car": {
                "durations": int_distances
            }
        },
        "vehicles": [
            {
                "id": 0,
                "start_index": 0,
                "end_index": 0
            }
        ],
        "jobs": []
    }

    for i in range(n):
        data["jobs"].append({
            "id": i,
            "location_index": i
        })

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def read_vroom_output_file(filepath):
    import json

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    if data.get("code") != 0:
        raise RuntimeError(f"VROOM error: {data}")

    steps = data["routes"][0]["steps"]

    tour = []

    for step in steps:
        if step["type"] == "job":
            tour.append(step["id"])

    return tour

def write_lkh_initial_tour_file(filepath, stsp_tour):
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("NAME : InitialTour\n")
        f.write("TYPE : TOUR\n")
        f.write(f"DIMENSION : {len(stsp_tour)}\n")
        f.write("TOUR_SECTION\n")

        for node in stsp_tour:
            # LKH usa numerazione 1-based
            f.write(f"{node + 1}\n")

        f.write("-1\n")
        f.write("EOF\n")