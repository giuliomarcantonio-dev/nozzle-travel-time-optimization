import json
import numpy as np
import os

def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_all_systems(path: str):
    return load_json(path)["systems"]


def load_system_by_name(path: str, system_name: str):
    systems = load_all_systems(path)
    return systems[system_name]


def load_fields(path: str):
    raw_fields = load_json(path)["fields"]
    fields = []

    for field in raw_fields:
        V = np.array(field[0], dtype=float)
        T = np.array(field[1], dtype=float)
        fields.append([V, T])

    return fields


def get_latest_fields_file(folder: str):
    files = [
        os.path.join(folder, f)
        for f in os.listdir(folder)
        if f.startswith("fields_valid_") and f.endswith(".json")
    ]

    if not files:
        raise FileNotFoundError(f"Nessun file fields_valid_*.json trovato in {folder}")

    latest_file = max(files, key=os.path.getmtime)
    return latest_file
    

from instance_builder import build_cover_clusters
if __name__ == "__main__":

       # esempio test locale

    latest_file = get_latest_fields_file()
    F = load_fields(latest_file)
    P = load_system_by_name("PSF1")



    print("\n--- BUILD CONFIGURATIONS ---")

    D, clusters = build_cover_clusters(P, F)

    print("\nD (configurazioni):")
    print(D)

    print("\nClusters:")
    print(clusters)


    system_path = "data/systems/system.json"
    fields_folder = "data/fields"
    fields_path = get_latest_fields_file(fields_folder)

    print("Ultimo file fields trovato:")
    print(fields_path)
    print()

    systems = load_all_systems(system_path)
    print("Available systems:")
    print(systems.keys())
    print()

    P = load_system_by_name(system_path, "PSF1")
    print("Loaded system PSF1:")
    print(P)
    print()

    F = load_fields(fields_path)
    print("Fields loaded:")
    print(F)

   






