import json
import os
from networkx.readwrite import json_graph
import subprocess
import json
from transform_utils import (
    graph_to_gtsp_data,
    gtsp_to_atsp,
    atsp_to_stsp,
    stsp_tour_to_gtsp_tour,
    stsp_tour_to_atsp_tour,
    atsp_tour_to_gtsp_tour,
    
)
from solver_io import (
    write_glkh_gtsp_file,
    write_glkh_par_file,
    read_glkh_tour_file,
    write_lkh_tsp_file,
    write_lkh_par_file,
    read_lkh_tour_file,
    read_concorde_sol_file,
    write_vroom_input_file,
    read_vroom_output_file,
    write_lkh_initial_tour_file
)


def load_graph_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    G = json_graph.node_link_graph(data, edges="links")

    # Ripristina i metadati del grafo
    G.graph["metric"] = data.get("metric", "Linf")

    return G

def load_solve_instance(instance_path: str):
    with open(instance_path, "r", encoding="utf-8") as f:
        return json.load(f)

def solve_instance(instance_path: str):
    instance = load_solve_instance(instance_path)

    session_output_path = instance["session_output_path"]
    solvers = instance["solvers"]

    print("Istanza:", instance["instance_name"])
    print("Session output:", session_output_path)
    print("Solvers:", solvers)

    solve_session(
        session_output_path=session_output_path,
        solvers=solvers
    )

def solve_graph_with_glkh(graph_file: str, scale: int):
    import time
    import subprocess

    G = load_graph_json(graph_file)
    metric = G.graph.get("metric", "Linf")

    gtsp_vertices, gtsp_distances, clusters, node_to_index, index_to_node = graph_to_gtsp_data(G)

    glkh_dir = "GLKH-1.1"
    temp_dir = os.path.join(glkh_dir, "TMP")
    os.makedirs(temp_dir, exist_ok=True)

    gtsp_file = os.path.join(temp_dir, "test.gtsp")
    par_file = os.path.join(temp_dir, "test.par")
    tour_file = os.path.join(temp_dir, "output.tour")

    write_glkh_gtsp_file(
        gtsp_file,
        gtsp_vertices,
        gtsp_distances,
        clusters,
        scale
    )

    write_glkh_par_file(
        par_file,
        "TMP/test.gtsp",
        "TMP/output.tour"
    )

    old_cwd = os.getcwd()
    os.chdir(glkh_dir)

    start = time.time()

    try:

        if os.name == "nt":
            cmd = ["GLKH.exe", "TMP/test.par"]
        else:
            cmd = ["./GLKH", "TMP/test.par"]

        subprocess.run(
            cmd,
            timeout=300,
            check=True
        )

    except Exception as e:

        solve_time = time.time() - start
        os.chdir(old_cwd)

        print("ERRORE GLKH:", e)

        return {
            "tour": [],
            "objective_value": None,
            "solve_time": solve_time,
            "solver": "glkh",
            "status": f"error: {e}",
            "scale": scale,
            "metric": metric

        }

    solve_time = time.time() - start

    os.chdir(old_cwd)

    if not os.path.exists(tour_file):
        return {
            "tour": [],
            "objective_value": None,
            "solve_time": solve_time,
            "solver": "glkh",
            "status": "error: output.tour not found",
            "scale": scale,
            "metric": metric

        }

    order = read_glkh_tour_file(tour_file)

    node_tour = [
        index_to_node[i]
        for i in order
    ]

    gtsp_tour = [
        node_to_index[node]
        for node in node_tour
    ]

    objective_value = 0.0

    for i in range(len(node_tour)):
        u = node_tour[i]
        v = node_tour[(i + 1) % len(node_tour)]

        if G.has_edge(u, v):
            objective_value += G[u][v]["weight"]
        elif G.has_edge(v, u):
            objective_value += G[v][u]["weight"]
        else:
            raise ValueError(f"Arco mancante tra {u} e {v}")

    print("\n--- CHECK GLKH TOUR ---")
    print("GTSP tour:", node_tour)
    print("Lunghezza GTSP tour:", len(node_tour))
    print("Costo GTSP ricalcolato:", objective_value)

    tmp_dir = os.path.join("GLKH-1.1", "TMP")

    for filename in os.listdir(tmp_dir):
        file_path = os.path.join(tmp_dir, filename)

        try:
            if os.path.isfile(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Errore cancellando {file_path}: {e}")

    return {
        "tour": [list(node) for node in node_tour],
        "objective_value": objective_value,
        "solve_time": solve_time,
        "solver": "glkh",
        "status": "ok",
        "scale": scale,
        "metric": metric

    }

def solve_graph_with_lkh(graph_file: str, scale: int, initial_stsp_tour=None):
    import time

    G = load_graph_json(graph_file)
    metric = G.graph.get("metric", "Linf")

    gtsp_vertices, gtsp_distances, *rest = graph_to_gtsp_data(G)
    atsp_distances, M = gtsp_to_atsp(
    gtsp_vertices,
    gtsp_distances
)

    stsp_distances = atsp_to_stsp(
        atsp_distances,
        M,
        scale=scale
)

    lkh_dir = os.path.join("GLKH-1.1", "LKH-2.0.9")
    temp_dir = os.path.join(lkh_dir, "TMP")
    os.makedirs(temp_dir, exist_ok=True)

    tsp_file = os.path.join(temp_dir, "test.tsp")
    par_file = os.path.join(temp_dir, "test.par")
    tour_file = os.path.join(temp_dir, "output.tour")
    initial_tour_file = os.path.join(temp_dir, "initial.tour")

    write_lkh_tsp_file(
        tsp_file,
        stsp_distances,
        scale=1
    )

    if initial_stsp_tour is not None:

            write_lkh_initial_tour_file(
                initial_tour_file,
                initial_stsp_tour
            )

            write_lkh_par_file(
                par_file,
                "TMP/test.tsp",
                "TMP/output.tour",
                initial_tour_file="TMP/initial.tour"
            )

    else:

        write_lkh_par_file(
                par_file,
                "TMP/test.tsp",
                "TMP/output.tour"
            )
    

    old_cwd = os.getcwd()
    os.chdir(lkh_dir)

    start = time.time()
    os.system("./LKH TMP/test.par")
    solve_time = time.time() - start

    os.chdir(old_cwd)

    tour = read_lkh_tour_file(tour_file)

    stsp_tour = tour

    atsp_tour = stsp_tour_to_atsp_tour(
        stsp_tour,
        len(gtsp_vertices)
    )

    gtsp_tour = atsp_tour_to_gtsp_tour(atsp_tour, gtsp_vertices)

    gtsp_tour_nodes = [
    gtsp_vertices[i]
    for i in gtsp_tour
    ]

    print("GTSP nodes:", gtsp_tour_nodes)
    print("\n--- CHECK LKH TOUR ---")
    print("STSP tour:", stsp_tour)
    print("ATSP tour:", atsp_tour)
    print("GTSP tour:", gtsp_tour_nodes)
    print("Lunghezza GTSP tour:", len(gtsp_tour))

    objective_check = 0.0

    for i in range(len(gtsp_tour)):
        u = gtsp_tour[i]
        v = gtsp_tour[(i + 1) % len(gtsp_tour)]
        objective_check += gtsp_distances[u, v]

    print("Costo GTSP ricalcolato:", objective_check)

    objective_value = 0.0

    for i in range(len(gtsp_tour)):
        u = gtsp_tour[i]
        v = gtsp_tour[(i + 1) % len(gtsp_tour)]

        objective_value += gtsp_distances[u, v]



    return {
    "tour": gtsp_tour_nodes,
    "objective_value": objective_value,
    "solve_time": solve_time,
    "status": "ok",
    "scale": scale,
    "metric": metric
    }

def solve_graph_with_concorde(graph_file: str, scale: int):

    print("\n========================")
    print("CONCORDE")
    print("graph_file =", graph_file)
    print("scale =", scale)
    print("========================")

    import time

    G = load_graph_json(graph_file)
    metric = G.graph.get("metric", "Linf")

    gtsp_vertices, gtsp_distances, *rest = graph_to_gtsp_data(G)

    atsp_distances, M = gtsp_to_atsp(
        gtsp_vertices,
        gtsp_distances
    )

    stsp_distances = atsp_to_stsp(
        atsp_distances,
        M,
        scale=scale
    )

    if stsp_distances.shape[0] >= 200:
        print(f"SKIP Concorde: istanza troppo grande, dimensione STSP = {stsp_distances.shape[0]}")

        return {
            "tour": [],
            "objective_value": None,
            "solve_time": 0.0,
            "status": f"skipped: STSP dimension {stsp_distances.shape[0]} too large for Concorde",
            "scale": scale,
            "metric": metric
        }

    concorde_dir = os.path.join("concorde", "TSP")
    temp_dir = os.path.join(concorde_dir, "TMP")
    os.makedirs(temp_dir, exist_ok=True)

    tsp_file = os.path.join(temp_dir, "test.tsp")
    sol_file = os.path.join(temp_dir, "solution.sol")

    write_lkh_tsp_file(
        tsp_file,
        stsp_distances,
        scale=1
    )

    old_cwd = os.getcwd()
    os.chdir(concorde_dir)

    start = time.time()

    try:
        subprocess.run(
            ["./concorde", "-o", "TMP/solution.sol", "TMP/test.tsp"],
            timeout=300,
            check=True
        )

    except Exception as e:
        solve_time = time.time() - start
        os.chdir(old_cwd)

        print("ERRORE CONCORDE:", e)

        return {
            "tour": [],
            "objective_value": None,
            "solve_time": solve_time,
            "status": f"error: {e}",
            "scale": scale,
            "metric": metric
        }

    solve_time = time.time() - start

    os.chdir(old_cwd)

    stsp_tour = read_concorde_sol_file(sol_file)

    def compute_gtsp_cost(gtsp_tour, gtsp_distances):
        cost = 0.0

        for i in range(len(gtsp_tour)):
            u = gtsp_tour[i]
            v = gtsp_tour[(i + 1) % len(gtsp_tour)]
            cost += gtsp_distances[u, v]

        return cost

    # ================================
    # Ricostruzione tour: verso normale
    # ================================
    atsp_tour_1 = stsp_tour_to_atsp_tour(
        stsp_tour,
        len(gtsp_vertices)
    )

    gtsp_tour_1 = atsp_tour_to_gtsp_tour(
        atsp_tour_1,
        gtsp_vertices
    )

    cost_1 = compute_gtsp_cost(
        gtsp_tour_1,
        gtsp_distances
    )

    # ================================
    # Ricostruzione tour: verso inverso
    # ================================
    atsp_tour_2 = stsp_tour_to_atsp_tour(
        list(reversed(stsp_tour)),
        len(gtsp_vertices)
    )

    gtsp_tour_2 = atsp_tour_to_gtsp_tour(
        atsp_tour_2,
        gtsp_vertices
    )

    cost_2 = compute_gtsp_cost(
        gtsp_tour_2,
        gtsp_distances
    )

    # Tengo la ricostruzione migliore
    if cost_1 <= cost_2:
        atsp_tour = atsp_tour_1
        gtsp_tour = gtsp_tour_1
        objective_value = cost_1
        chosen_direction = "normal"
    else:
        atsp_tour = atsp_tour_2
        gtsp_tour = gtsp_tour_2
        objective_value = cost_2
        chosen_direction = "reversed"

    gtsp_tour_nodes = [
        gtsp_vertices[i]
        for i in gtsp_tour
    ]

    expected_clusters = len(set(v[0] for v in gtsp_vertices))
    visited_clusters = len(set(gtsp_vertices[i][0] for i in gtsp_tour))

    print("\n--- CHECK CONCORDE ---")
    print("STSP len:", len(stsp_tour))
    print("ATSP len:", len(atsp_tour))
    print("GTSP len:", len(gtsp_tour))
    print("Expected clusters:", expected_clusters)
    print("Visited clusters:", visited_clusters)
    print("Chosen direction:", chosen_direction)
    print("Cost normal:", cost_1)
    print("Cost reversed:", cost_2)
    print("GTSP tour:", gtsp_tour_nodes)
    print("Costo GTSP ricalcolato:", objective_value)

    if visited_clusters != expected_clusters:
        print("WARNING: tour GTSP non visita tutti i cluster!")

    return {
        "tour": gtsp_tour_nodes,
        "objective_value": objective_value,
        "solve_time": solve_time,
        "status": "ok",
        "scale": scale,
        "metric": metric
    }

def solve_graph_with_vroom_lkh(graph_file: str, scale: int):

    vroom_result = solve_graph_with_vroom(
        graph_file,
        scale
    )

    print("VROOM terminato.")
    print(vroom_result.keys())

    return vroom_result

    
def solve_graph_with_vroom(graph_file: str, scale: int):
    import time

    G = load_graph_json(graph_file)
    metric = G.graph.get("metric", "Linf")

    gtsp_vertices, gtsp_distances, *rest = graph_to_gtsp_data(G)

    atsp_distances, M = gtsp_to_atsp(
        gtsp_vertices,
        gtsp_distances
    )

    vroom_dir = "vroom"

    temp_dir = os.path.join(vroom_dir, "TMP")
    os.makedirs(temp_dir, exist_ok=True)

    input_file = os.path.join(temp_dir, "input.json")
    output_file = os.path.join(temp_dir, "output.json")

    write_vroom_input_file(
        input_file,
        atsp_distances,
        scale=scale
    )

    start = time.time()
    os.system(f"./vroom/bin/vroom -i {input_file} -o {output_file}")
    solve_time = time.time() - start

    atsp_tour = read_vroom_output_file(output_file)

    gtsp_tour = atsp_tour_to_gtsp_tour(
    gtsp_tour,
    gtsp_vertices
)

    gtsp_tour_nodes = [
        gtsp_vertices[i]
        for i in gtsp_tour
    ]

    objective_value = 0.0

    for i in range(len(gtsp_tour)):
        u = gtsp_tour[i]
        v = gtsp_tour[(i + 1) % len(gtsp_tour)]

        objective_value += gtsp_distances[u, v]

    print("\n--- CHECK VROOM TOUR ---")
    print("GTSP tour:", gtsp_tour_nodes)
    print("Lunghezza GTSP tour:", len(gtsp_tour_nodes))
    print("Costo GTSP ricalcolato:", objective_value)

    return {
        "tour": gtsp_tour_nodes,
        "atsp_tour": atsp_tour,
        "objective_value": objective_value,
        "solve_time": solve_time,
        "status": "ok",
        "scale": scale,
        "metric": metric

    }

SOLVER_MAP = {
    "glkh": solve_graph_with_glkh,
    "lkh": solve_graph_with_lkh,
    "concorde": solve_graph_with_concorde,
    "vroom": solve_graph_with_vroom,
    #"vroom_lkh": solve_graph_with_vroom_lkh,


}


def save_solution(
    solution,
    solver_name,
    session_id,
    system_name,
    metric,
    num_fields,
    trial_id
):
    os.makedirs("data/solutions", exist_ok=True)

    scale = solution.get("scale", "default")

    filename = (
        f"solution_{session_id}_"
        f"{system_name}_"
        f"metric{metric}_"
        f"f{num_fields}_"
        f"t{trial_id}_"
        f"{solver_name}_"
        f"scale{scale}.json"
    )

    path = os.path.join("data/solutions", filename)

    output = {
        "solver": solver_name,
        "scale": scale,
        "session_id": session_id,
        "system_name": system_name,
        "metric": metric,
        "num_fields": num_fields,
        "trial_id": trial_id,
        "tour": solution["tour"],
        "objective_value": solution["objective_value"],
        "solve_time": solution["solve_time"],
        "status": solution["status"]
    }

    with open(path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=4)

    print(f"Soluzione salvata in: {path}")

def get_solution_path(
    session_id,
    system_name,
    metric,
    num_fields,
    trial_id,
    solver_name,
    params
):
    os.makedirs("data/solutions", exist_ok=True)

    scale = params.get("scale")

    if scale is not None:
        filename = (
            f"solution_{session_id}_"
            f"{system_name}_"
            f"metric{metric}_"
            f"f{num_fields}_"
            f"t{trial_id}_"
            f"{solver_name}_"
            f"scale{scale}.json"
        )
    else:
        filename = (
            f"solution_{session_id}_"
            f"{system_name}_"
            f"metric{metric}_"
            f"f{num_fields}_"
            f"t{trial_id}_"
            f"{solver_name}.json"
        )

    return os.path.join("data/solutions", filename)
   
def solve_session(session_output_path: str, solvers: list):

    with open(session_output_path, "r", encoding="utf-8") as f:
        session = json.load(f)

    session_id = session["session_id"]

    for exp in session["experiments"]:
        num_fields = exp["num_fields"]

        for trial in exp["trials"]:
            trial_id = trial["trial_id"]

            for system in trial["systems"]:
                system_name = system["system_name"]
                metric = system["metric"]
                graph_file = system["graph_file"]

                for solver_info in solvers:
                    solver_name = solver_info["name"]
                    params = solver_info.get("params", {})

                    solution_path = get_solution_path(
                        session_id,
                        system_name,
                        metric,
                        num_fields,
                        trial_id,
                        solver_name,
                        params
                    )

                    if os.path.exists(solution_path):
                        print(f"\nSKIP già risolta: {solution_path}")
                        continue

                    print(f"\nRisolvo {graph_file} con {solver_name}")

                    solver_fn = SOLVER_MAP[solver_name]
                    solution = solver_fn(graph_file, **params)

                    save_solution(
                        solution,
                        solver_name,
                        session_id,
                        system_name,
                        metric,
                        num_fields,
                        trial_id
                    )


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        solve_instance(sys.argv[1])
    else:
        solve_instance("data/instances/solve_prova1.json")