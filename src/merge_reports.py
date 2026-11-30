import csv
import glob
import os
from collections import defaultdict


RESULTS_DIR = "data/results"


def load_csv(path):
    rows = []

    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            row["source_csv"] = path
            rows.append(row)

    return rows


def to_float(value):
    if value is None or value == "":
        return None

    return float(value)


def merge_reports():
    csv_files = glob.glob(os.path.join(RESULTS_DIR, "results_*.csv"))

    all_rows = []

    for path in csv_files:
        rows = load_csv(path)
        all_rows.extend(rows)

    if not all_rows:
        print("Nessun CSV trovato in data/results.")
        return

    master_path = os.path.join(RESULTS_DIR, "master_results.csv")

    fieldnames = list(all_rows[0].keys())

    with open(master_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Master CSV salvato in: {master_path}")
    print(f"Righe totali: {len(all_rows)}")

    build_summary(all_rows)


def build_summary(rows):
    grouped = defaultdict(list)

    for r in rows:
        key = (
            r["solver"],
            r["metric"],
            r["scale"],
            r["system_name"],
            r["num_fields"]
        )
        grouped[key].append(r)

    summary_rows = []

    for (solver, metric, scale, system_name, num_fields), items in grouped.items():

        valid_items = [
            r for r in items
            if r.get("status") == "ok"
            and r.get("objective_value") not in (None, "", "None")
        ]

        items_with_gap = [
            r for r in valid_items
            if r.get("gap_percent") not in (None, "", "None")
        ]

        solve_times = [
            to_float(r.get("solve_time"))
            for r in valid_items
            if to_float(r.get("solve_time")) is not None
        ]

        gaps = [
            to_float(r.get("gap_percent"))
            for r in items_with_gap
            if to_float(r.get("gap_percent")) is not None
        ]

        objectives = [
            to_float(r.get("objective_value"))
            for r in valid_items
            if to_float(r.get("objective_value")) is not None
        ]

        summary_rows.append({
            "solver": solver,
            "metric": metric,
            "scale": scale,
            "system_name": system_name,
            "num_fields": num_fields,
            "num_runs": len(valid_items),
            "num_runs_with_gap": len(items_with_gap),
            "avg_objective_value": sum(objectives) / len(objectives) if objectives else None,
            "avg_solve_time": sum(solve_times) / len(solve_times) if solve_times else None,
            "min_solve_time": min(solve_times) if solve_times else None,
            "max_solve_time": max(solve_times) if solve_times else None,
            "avg_gap_percent": sum(gaps) / len(gaps) if gaps else None,
            "max_gap_percent": max(gaps) if gaps else None
        })

    summary_rows.sort(
        key=lambda r: (
            int(r["num_fields"]),
            r["system_name"],
            r["metric"],
            r["solver"]
        )
    )

    summary_path = os.path.join(RESULTS_DIR, "summary_by_solver.csv")

    fieldnames = [
        "solver",
        "metric",
        "scale",
        "system_name",
        "num_fields",
        "num_runs",
        "num_runs_with_gap",
        "avg_objective_value",
        "avg_solve_time",
        "min_solve_time",
        "max_solve_time",
        "avg_gap_percent",
        "max_gap_percent"
    ]

    with open(summary_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(summary_rows)

    print(f"Summary CSV salvato in: {summary_path}")


if __name__ == "__main__":
    merge_reports()