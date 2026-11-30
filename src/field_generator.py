import json
import os
from datetime import datetime
import numpy as np
from PTDPUtils import cover
from io_utils import load_system_by_name
import matplotlib as plt


def generate_valid_fields(P, n, verbose=False):
    """
    Genera n field copribili nel formato [V, T].

    V viene generato uniformemente sulla sfera.
    T viene generato random in un cubo e poi si impone T[1] = 0,
    """
    fields = []

    for k in range(n):
        ok = False

        while not ok:
            # Direzione uniforme sulla sfera
            V = np.random.normal(size=3)
            V = V / np.linalg.norm(V)

            # Posizione random
            T = np.random.uniform(-2, 2, size=3)
            T[1] = 0

            # Controllo copribilità
            if len(cover(P, [V, T], verbose)) > 0:
                ok = True
                fields.append([V.tolist(), T.tolist()])

        print(f"Field valido generato: {k + 1}/{n}")

    return fields


def save_fields(fields, folder="data/fields", suffix=None):
    os.makedirs(folder, exist_ok=True)

    if suffix is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"fields_valid_{timestamp}.json"
    else:
        filename = f"fields_valid_{suffix}.json"

    path = os.path.join(folder, filename)

    data = {
        "fields": fields
    }

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    print(f"Salvato in: {path}")
    return path


if __name__ == "__main__":
    system_path = "data/systems/system.json"
    P = load_system_by_name(system_path, "PSF1")

    n = 10

    fields = generate_valid_fields(P, n, verbose=False)

    print("\nEsempio field:")
    for field in fields[:3]:
        print(field)

    save_fields(fields)