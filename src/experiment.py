import json
import os
from datetime import datetime

from io_utils import load_system_by_name, load_fields
from field_generator import generate_valid_fields, save_fields
from instance_builder import build_cover_clusters
from graph_builder import build_graph, save_graph


def load_session_config(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_experiment_session(
    session_config_path: str,
    system_path: str = "data/systems/system.json"
):
    # 1. Legge il file di configurazione della sessione
    session = load_session_config(session_config_path)

    session_name = session["session_name"]
    system_names = session["system_names"]
    experiments = session["experiments"]

    # Lista delle metriche da utilizzare
    metrics = session.get("metrics", ["Linf"])

    print(f"Metriche utilizzate: {metrics}")

    # 2. Timestamp unico per tutta la sessione
    session_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_id = f"{session_name}_{session_timestamp}"

    # 3. Carica lista di sistemi
    P_list = {
        system_name: load_system_by_name(system_path, system_name)
        for system_name in system_names
    }

    # 4. Dizionario finale della sessione
    session_output = {
        "session_name": session_name,
        "session_id": session_id,
        "metrics": metrics,
        "system_names": system_names,
        "timestamp": session_timestamp,
        "experiments": []
    }

    # 5. Ciclo sui blocchi sperimentali
    for exp in experiments:
        num_fields = exp["num_fields"]
        num_trials = exp["num_trials"]

        exp_record = {
            "num_fields": num_fields,
            "num_trials": num_trials,
            "trials": []
        }

        # 6. Ciclo sulle prove
        for trial_id in range(1, num_trials + 1):
            print(f"\nSessione {session_id} | fields={num_fields} | trial={trial_id}")

            # Genero i field una sola volta usando il primo sistema come riferimento
            reference_system_name = system_names[0]
            P_ref = P_list[reference_system_name].copy()

            fields = generate_valid_fields(P_ref, num_fields, verbose=False)

            # Salvo i field una sola volta per trial
            fields_suffix = f"{session_id}_f{num_fields}_t{trial_id}"
            fields_path = save_fields(fields, suffix=fields_suffix)

            # Ricarico i field convertendoli in numpy array
            fields_loaded = load_fields(fields_path)

            trial_record = {
                "trial_id": trial_id,
                "num_fields": num_fields,
                "fields_file": fields_path,
                "systems": []
            }

            # Ciclo su tutti i sistemi
            for system_name, P in P_list.items():

                # Ciclo su tutte le metriche
                for metric in metrics:

                    print(f"  Sistema: {system_name} | Metrica: {metric}")

                    # Copia dei parametri del sistema
                    P_metric = P.copy()
                    P_metric["metric"] = metric

                    D, clusters = build_cover_clusters(P_metric, fields_loaded)
                    G = build_graph(P_metric, D, clusters)

                    G.graph["metric"] = metric

                    graph_suffix = (
                        f"{session_id}_{system_name}_"
                        f"metric{metric}_"
                        f"f{num_fields}_t{trial_id}"
                    )

                    graph_path = save_graph(G, suffix=graph_suffix)

                    system_record = {
                        "system_name": system_name,
                        "metric": metric,
                        "graph_file": graph_path,
                        "num_nodes": G.number_of_nodes(),
                        "num_edges": G.number_of_edges()
                    }

                    trial_record["systems"].append(system_record)

            exp_record["trials"].append(trial_record)

        session_output["experiments"].append(exp_record)

    # 7. Salva il file JSON finale della sessione
    output_folder = "data/sessions_output"
    os.makedirs(output_folder, exist_ok=True)

    output_path = os.path.join(output_folder, f"{session_id}.json")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(session_output, f, indent=4)

    print(f"\nSessione salvata in: {output_path}")
    return output_path

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        session_config_path = sys.argv[1]
    else:
        session_config_path = "data/sessions/prova1.json"

    run_experiment_session(session_config_path)