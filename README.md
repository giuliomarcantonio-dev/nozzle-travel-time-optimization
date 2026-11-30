
# Optimizing Nozzle Travel Time in Proton Therapy

## Overview

Bachelor's thesis project in Computer Science at the
University of L'Aquila, Italy.

This project addresses the Nozzle Travel Time Problem
(NTTP), a combinatorial optimization problem arising
in proton therapy treatment planning.

The objective is to optimize the sequence of nozzle
configurations in order to minimize the total movement
time between treatment fields.

## Project Objectives

- Refactoring and standardization of the existing
  optimization pipeline.
- Modular Python software architecture.
- Generation of valid treatment fields.
- Construction of optimization instances and graphs.
- Integration of external optimization solvers.
- Experimental analysis and performance evaluation.
- Standardized input and output formats.

## Technologies

![Python](https://img.shields.io/badge/Python-3.10-3776AB?style=for-the-badge&logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![NetworkX](https://img.shields.io/badge/NetworkX-Graph_Theory-00599C?style=for-the-badge)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-orange?style=for-the-badge)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)

## Problem Definition

The Nozzle Travel Time Problem aims to determine
an efficient sequence of nozzle configurations while
respecting the physical constraints of the system.

A nozzle configuration is represented by:

$$c = (\alpha, t_z, t_x, \beta)$$

The optimization problem involves graph theory,
combinatorial optimization and transformations related
to the Generalized Traveling Salesman Problem (GTSP)
and the Asymmetric Traveling Salesman Problem (ATSP).

## Software Pipeline

```mermaid
flowchart TD
    A[System Configuration] --> B[Field Generation]
    B --> C[Instance Construction]
    C --> D[Graph Construction]
    D --> E[Problem Transformation]
    E --> F[Solver Integration]
    F --> G[Solution Processing]
    G --> H[Experimental Analysis]
    H --> I[Report Generation]
```

## Optimization Solvers

The project explores the integration of three
external optimization solvers:

| Solver | Role |
|---|---|
| GLKH | Generalized traveling salesman optimization |
| Concorde | Symmetric traveling salesman optimization |
| VROOM | Routing optimization |

External solvers are not distributed with this
repository and must be obtained separately.

## Project Structure

| Module | Responsibility |
|---|---|
| field_generator.py | Treatment field generation |
| instance_builder.py | Optimization instance construction |
| graph_builder.py | Graph construction |
| transform_utils.py | Problem transformations |
| solver_runner.py | External solver execution |
| solver_io.py | Solver input and output management |
| experiment.py | Experimental workflow |
| session_solver.py | Optimization session management |
| io_utils.py | Data loading and storage |
| PTDPUtils.py | Mathematical utility functions |
| prof_optimize.py | Optimization utilities |
| analyze_result.py | Experimental result analysis |
| report_generator.py | Report generation |
| merge_reports.py | Experimental report aggregation |

## Installation

The original development environment uses Linux
and Python 3.10.

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

External solvers require separate installation
and configuration.

## System Configurations

The project considers three system configurations:

- PSF1
- PSF2
- PSF3

Their parameters define angular constraints,
translation limits and movement velocities.

## Experimental Analysis

The experimental framework is designed to evaluate:

- Solution quality.
- Nozzle travel time.
- Solver execution time.
- Scalability across different instance sizes.
- Performance comparison between solvers.

## My Contribution

My thesis work focused on refactoring and
standardizing the existing research software,
improving modularity, organizing the experimental
pipeline and integrating optimization workflows.

## Academic Context

**Degree:** Bachelor's Degree in Computer Science

**University:** University of L'Aquila, Italy

**Year:** 2026

**Thesis:** Optimizing Nozzle Travel Time in Proton Therapy

## Disclaimer

This software was developed for academic research
and experimental purposes. It is not intended
for clinical use.
