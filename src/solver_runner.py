import json
import os
from datetime import datetime

from io_utils import load_system_by_name, load_fields
from prof_optimize import optimize


def save_solution(solution_data, folder="data/solutions", suffix=None):
    os.makedirs(folder, exist_ok=True)

    if suffix is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"solution_{solution_data['solver']}_{timestamp}.json"
    else:
        filename = f"solution_{solution_data['solver']}_{suffix}.json"

    path = os.path.join(folder, filename)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(solution_data, f, indent=4)

    print(f"Soluzione salvata in: {path}")
    return path


def extract_solver_result(opt_result, solver_name):
    """
    Estrae la soluzione del solver desiderato dal return
    """
    solver_name = solver_name.lower()

    solutions_dict = opt_result[0]

    if solver_name == "concorde":
        cost, edges, runtime = solutions_dict["CONCSOL"]
        solver_key = "concorde"

    elif solver_name == "vroom":
        cost, edges, runtime = solutions_dict["VRSOL"]
        solver_key = "vroom"

    elif solver_name == "lkh":
        cost, edges, runtime = solutions_dict["LKHSOL"]
        solver_key = "lkh"

    elif solver_name == "glkh":
        cost, edges, runtime = solutions_dict["GLKHSOL"]
        solver_key = "glkh"

    else:
        raise ValueError(f"Solver non supportato: {solver_name}")

    return solver_key, cost, edges, runtime


def convert_edges_to_tour(edges):
    """
    Converte una lista di archi del tipo:
    [((0,1),(1,4)), ((1,4),(4,6)), ...]
    in un tour semplice:
    [(0,1), (1,4), (4,6), ...]
    """
    if not edges:
        return []

    tour = [edges[0][0]]
    for edge in edges:
        tour.append(edge[1])

    return tour


def solve_fields_with_prof_code(fields_file: str,
                                system_name: str,
                                solver_name: str,
                                boost: bool = False,
                                metric: str = "Linf",
                                scale: int = 10,
                                system_path: str = "data/systems/system.json"):
    """
    Wrapper che usa direttamente la funzione optimize .
    """
    print("Caricamento sistema...")
    P = load_system_by_name(system_path, system_name)

    print("Caricamento fields...")
    fields = load_fields(fields_file)

    print("Chiamata a optimize(...")
    opt_result = optimize(P, fields, boost, metric=metric, scale=scale)

    # caso di errore 
    if isinstance(opt_result, tuple):
        raise ValueError(f"Optimize ha restituito errore: {opt_result}")

    # estrazione della soluzione del solver richiesto dal risultato di optimize
    solver_key, cost, edges, runtime = extract_solver_result(opt_result, solver_name)
    # conversione della soluzione da lista di archi a lista ordinata di nodi
    tour = convert_edges_to_tour(edges)

    solution_data = {
        "solver": solver_key,
        "system_name": system_name,
        "fields_file": fields_file,
        "tour": [list(node) for node in tour],
        "objective_value": float(cost),
        "runtime":float(runtime),
        "metric": metric,
        "scale": scale,
        "boost": boost,
        "status": "ok"
    }

    suffix = os.path.splitext(os.path.basename(fields_file))[0]
    save_solution(solution_data, suffix=suffix)

    return solution_data


if __name__ == "__main__":
    fields_file = "data/fields/fields_valid_prova1_20260407_112856_f10_t1.json"

    result = solve_fields_with_prof_code(
        fields_file=fields_file,
        system_name="PSF1",
        solver_name="glkh",
        boost=False,
        metric="Linf",
        scale=10
    )

    print("\nRISULTATO:")
    print(result)