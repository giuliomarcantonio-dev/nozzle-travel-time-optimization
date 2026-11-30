import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages


RESULTS_PATH = "data/results/summary_by_solver.csv"
OUTPUT_DIR = "data/reports"
PDF_PATH = os.path.join(OUTPUT_DIR, "experimental_report.pdf")


def clean_data(df):
    numeric_cols = [
        "scale",
        "num_fields",
        "num_runs",
        "num_runs_with_gap",
        "avg_objective_value",
        "avg_solve_time",
        "min_solve_time",
        "max_solve_time",
        "avg_gap_percent",
        "max_gap_percent",
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def plot_solve_time(df, system_name, pdf):
    data = df[
        (df["system_name"] == system_name)
        & (df["num_runs"] > 0)
        & (df["avg_solve_time"].notna())
    ]

    plt.figure(figsize=(9, 5))

    for solver in sorted(data["solver"].unique()):
        sdata = data[data["solver"] == solver].sort_values("num_fields")
        plt.plot(
            sdata["num_fields"],
            sdata["avg_solve_time"],
            marker="o",
            label=solver
        )

    plt.xlabel("Numero di field")
    plt.ylabel("Tempo medio di risoluzione (s)")
    plt.title(f"Andamento del tempo di risoluzione - {system_name}")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    pdf.savefig()
    plt.close()


def plot_gap(df, system_name, pdf):
    data = df[
        (df["system_name"] == system_name)
        & (df["solver"] != "concorde")
        & (df["num_runs_with_gap"] > 0)
        & (df["avg_gap_percent"].notna())
    ]

    plt.figure(figsize=(9, 5))

    for solver in sorted(data["solver"].unique()):
        sdata = data[data["solver"] == solver].sort_values("num_fields")
        plt.plot(
            sdata["num_fields"],
            sdata["avg_gap_percent"],
            marker="o",
            label=solver
        )

    plt.xlabel("Numero di field")
    plt.ylabel("Gap medio rispetto a Concorde (%)")
    plt.title(f"Qualità delle soluzioni euristiche - {system_name}")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    pdf.savefig()
    plt.close()


def plot_objective(df, system_name, pdf):
    data = df[
        (df["system_name"] == system_name)
        & (df["num_runs"] > 0)
        & (df["avg_objective_value"].notna())
    ]

    plt.figure(figsize=(9, 5))

    for solver in sorted(data["solver"].unique()):
        sdata = data[data["solver"] == solver].sort_values("num_fields")
        plt.plot(
            sdata["num_fields"],
            sdata["avg_objective_value"],
            marker="o",
            label=solver
        )

    plt.xlabel("Numero di field")
    plt.ylabel("Objective value medio")
    plt.title(f"Andamento del valore obiettivo - {system_name}")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    pdf.savefig()
    plt.close()


def build_report():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    df = pd.read_csv(RESULTS_PATH)
    df = clean_data(df)

    systems = sorted(df["system_name"].dropna().unique())

    with PdfPages(PDF_PATH) as pdf:
        for system_name in systems:
            plot_solve_time(df, system_name, pdf)
            plot_gap(df, system_name, pdf)
            plot_objective(df, system_name, pdf)

    print(f"Report PDF salvato in: {PDF_PATH}")


if __name__ == "__main__":
    build_report()