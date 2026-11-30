import csv
import glob
import json
import os
import sys


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_scale(sol):
    scale = sol.get("scale")

    if scale is not None:
        return int(scale)

    file = sol.get("file", "")

    if "scale1000" in file:
        return 1000

    if "scale10" in file:
        return 10

    return None


def make_key(sol):
    return (
        sol.get("system_name"),
        int(sol.get("num_fields")),
        int(sol.get("trial_id")),
        sol.get("metric"),
        get_scale(sol)
    )


def analyze_instance(instance_path: str):
    instance = load_json(instance_path)
    session_output_path = instance["session_output_path"]

    session = load_json(session_output_path)
    session_id = session["session_id"]

    pattern = os.path.join(
        "data",
        "solutions",
        f"solution_{session_id}_*.json"
    )

    solution_files = glob.glob(pattern)

    print(f"Sessione: {session_id}")
    print(f"Soluzioni trovate: {len(solution_files)}")

    solutions = []

    for path in solution_files:
        sol = load_json(path)
        sol["file"] = path
        solutions.append(sol)

    # Riferimento ottimo: SOLO Concorde
    concorde_values = {}

    for sol in solutions:
        if sol.get("status") != "ok":
            continue

        if sol.get("solver") != "concorde":
            continue

        objective = sol.get("objective_value")

        if objective is None:
            continue

        key = make_key(sol)
        concorde_values[key] = objective

    rows = []

    for sol in solutions:
        key = make_key(sol)

        objective_value = sol.get("objective_value")
        best_objective_concorde = concorde_values.get(key)

        if best_objective_concorde is not None and objective_value is not None:
            gap_from_concorde = objective_value - best_objective_concorde

            if best_objective_concorde != 0:
                gap_percent = (gap_from_concorde / best_objective_concorde) * 100
            else:
                gap_percent = 0.0
        else:
            gap_from_concorde = None
            gap_percent = None

        row = {
            "file": sol.get("file"),
            "solver": sol.get("solver"),
            "scale": get_scale(sol),
            "system_name": sol.get("system_name"),
            "num_fields": sol.get("num_fields"),
            "trial_id": sol.get("trial_id"),
            "objective_value": objective_value,
            "best_objective_concorde": best_objective_concorde,
            "gap_from_concorde": gap_from_concorde,
            "gap_percent": gap_percent,
            "solve_time": sol.get("solve_time"),
            "metric": sol.get("metric"),
            "status": sol.get("status")
        }

        rows.append(row)

    rows.sort(
        key=lambda r: (
            int(r["num_fields"]),
            int(r["trial_id"]),
            r["system_name"],
            int(r["scale"]) if r["scale"] is not None else -1,
            r["solver"]
        )
    )

    for r in rows:
        print(r)

    os.makedirs("data/results", exist_ok=True)

    results_path = os.path.join(
        "data",
        "results",
        f"results_{session_id}.csv"
    )

    fieldnames = [
        "solver",
        "scale",
        "system_name",
        "num_fields",
        "trial_id",
        "objective_value",
        "best_objective_concorde",
        "gap_from_concorde",
        "gap_percent",
        "solve_time",
        "status",
        "metric",
        "file"
    ]

    with open(results_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for r in rows:
            writer.writerow(r)

    print(f"\nCSV salvato in: {results_path}")
    print("Righe CSV da salvare:", len(rows))

    return rows


if __name__ == "__main__":
    if len(sys.argv) > 1:
        instance_path = sys.argv[1]
    else:
        instance_path = "data/instances/solve_prova1.json"

    analyze_instance(instance_path)