
from pathlib import Path
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from scipy.sparse import diags
from scipy.sparse.linalg import spsolve


# ==========================================================
# CONFIGURATION
# ==========================================================

PROJECT = Path(__file__).resolve().parents[1]

INPUT = PROJECT / "outputs/phase03"
OUTPUT = PROJECT / "outputs/phase04"
FIGURES = PROJECT / "figures/phase04"

OUTPUT.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

MD_TO_M2 = 9.869233e-16

PARAMETERS = json.loads(
    (INPUT / "model_assumptions.json")
    .read_text(encoding="utf-8")
)

RW = PARAMETERS["well_radius_m"]
RE = PARAMETERS["reservoir_radius_m"]
H = PARAMETERS["reservoir_thickness_m"]
MU = PARAMETERS["viscosity_Pa_s"]
DP = PARAMETERS["drawdown_Pa"]

K0 = (
    PARAMETERS["reference_permeability_mD"]
    * MD_TO_M2
)

RS = PARAMETERS["reference_altered_radius_m"]

# Pressure relative to the well boundary.
# These are not absolute reservoir pressures.

PW = 0.0
PE = DP

GRID_LEVELS = [20, 40, 80, 160, 320, 640]

METHODS = [
    "standard",
    "log_integrated",
]


# ==========================================================
# RADIAL MESH
# ==========================================================

def create_radial_mesh(n_cells, rs):

    if n_cells < 4:
        raise ValueError("Insufficient cells.")

    if not RW < rs < RE:
        raise ValueError("Invalid interface radius.")

    fraction = (
        np.log(rs / RW)
        / np.log(RE / RW)
    )

    n_inner = int(
        round(n_cells * fraction)
    )

    n_inner = max(
        1, min(n_cells - 1, n_inner)
    )

    n_outer = n_cells - n_inner

    inner_faces = np.geomspace(
        RW, rs, n_inner + 1
    )

    outer_faces = np.geomspace(
        rs, RE, n_outer + 1
    )

    faces = np.concatenate([
        inner_faces,
        outer_faces[1:],
    ])

    centers = np.sqrt(
        faces[:-1] * faces[1:]
    )

    assert len(centers) == n_cells

    assert np.all(
        np.diff(faces) > 0
    )

    assert np.isclose(
        faces[n_inner], rs
    )

    return faces, centers


# ==========================================================
# ANALYTICAL BENCHMARK
# ==========================================================

def analytical_solution(
    radii,
    k_altered,
    rs,
):

    radii = np.asarray(
        radii, dtype=float
    )

    total_resistance = (
        np.log(rs / RW) / k_altered
        + np.log(RE / rs) / K0
    )

    q = (
        2.0 * np.pi * H * DP
        / (MU * total_resistance)
    )

    resistance = np.where(
        radii <= rs,
        np.log(radii / RW) / k_altered,
        np.log(rs / RW) / k_altered
        + np.log(radii / rs) / K0,
    )

    pressure = (
        PW
        + q * MU * resistance
        / (2.0 * np.pi * H)
    )

    return pressure, float(q)


# ==========================================================
# FACE TRANSMISSIBILITY
# ==========================================================

def face_transmissibility(
    faces,
    centers,
    permeability,
    method,
):

    n = len(centers)

    resistance = np.zeros(n + 1)

    if method == "standard":

        resistance[0] = (
            (centers[0] - faces[0])
            / (faces[0] * permeability[0])
        )

        resistance[-1] = (
            (faces[-1] - centers[-1])
            / (faces[-1] * permeability[-1])
        )

        for i in range(1, n):

            rf = faces[i]

            resistance[i] = (
                (rf - centers[i - 1])
                / (rf * permeability[i - 1])
                + (centers[i] - rf)
                / (rf * permeability[i])
            )

    elif method == "log_integrated":

        resistance[0] = (
            np.log(centers[0] / faces[0])
            / permeability[0]
        )

        resistance[-1] = (
            np.log(faces[-1] / centers[-1])
            / permeability[-1]
        )

        for i in range(1, n):

            rf = faces[i]

            resistance[i] = (
                np.log(rf / centers[i - 1])
                / permeability[i - 1]
                + np.log(centers[i] / rf)
                / permeability[i]
            )

    else:

        raise ValueError(
            f"Unknown method: {method}"
        )

    if np.any(resistance <= 0):
        raise ValueError(
            "Nonpositive flow resistance."
        )

    return (
        2.0 * np.pi * H
        / (MU * resistance)
    )


# ==========================================================
# FINITE VOLUME SOLVER
# ==========================================================

def solve_radial_fvm(
    n_cells,
    k_altered,
    rs,
    method,
):

    faces, centers = create_radial_mesh(
        n_cells, rs
    )

    permeability = np.where(
        centers < rs,
        k_altered,
        K0,
    )

    T = face_transmissibility(
        faces,
        centers,
        permeability,
        method,
    )

    main_diagonal = (
        T[:-1] + T[1:]
    )

    off_diagonal = -T[1:-1]

    matrix = diags(
        [
            off_diagonal,
            main_diagonal,
            off_diagonal,
        ],
        offsets=[-1, 0, 1],
        format="csr",
    )

    rhs = np.zeros(n_cells)

    rhs[0] += T[0] * PW
    rhs[-1] += T[-1] * PE

    pressure = spsolve(
        matrix, rhs
    )

    # Positive flow is directed toward the well.

    extended_pressure = np.concatenate([
        [PW],
        pressure,
        [PE],
    ])

    face_flux = (
        T * np.diff(extended_pressure)
    )

    q_well = float(face_flux[0])
    q_outer = float(face_flux[-1])

    cell_residual = np.diff(face_flux)

    analytical_pressure, q_exact = (
        analytical_solution(
            centers,
            k_altered,
            rs,
        )
    )

    relative_flow_error = (
        abs(q_well - q_exact)
        / abs(q_exact)
    )

    pressure_error = (
        pressure - analytical_pressure
    )

    pressure_rmse = np.sqrt(
        np.mean(pressure_error**2)
    )

    pressure_relative_l2 = (
        np.linalg.norm(pressure_error)
        / np.linalg.norm(
            analytical_pressure
        )
    )

    mass_balance_error = (
        abs(q_well - q_outer)
        / abs(q_well)
    )

    max_local_residual = (
        np.max(np.abs(cell_residual))
        / abs(q_well)
    )

    monotonic_pressure = bool(
        np.all(
            np.diff(extended_pressure) > 0
        )
    )

    return {
        "faces": faces,
        "centers": centers,
        "pressure": pressure,
        "analytical_pressure": (
            analytical_pressure
        ),
        "permeability": permeability,
        "face_flux": face_flux,
        "q_well_m3_s": q_well,
        "q_outer_m3_s": q_outer,
        "q_exact_m3_s": q_exact,
        "relative_flow_error": (
            relative_flow_error
        ),
        "pressure_rmse_Pa": pressure_rmse,
        "pressure_relative_l2": (
            pressure_relative_l2
        ),
        "mass_balance_error": (
            mass_balance_error
        ),
        "max_local_residual": (
            max_local_residual
        ),
        "monotonic_pressure": (
            monotonic_pressure
        ),
    }


# ==========================================================
# VERIFICATION AND CONVERGENCE
# ==========================================================

def run_verification(scenarios):

    records = []

    for row in scenarios.itertuples(
        index=False
    ):

        k_altered = (
            row.k_altered_mD * MD_TO_M2
        )

        for method in METHODS:

            for n in GRID_LEVELS:

                solution = solve_radial_fvm(
                    n,
                    k_altered,
                    RS,
                    method,
                )

                records.append({
                    "scenario": row.scenario,
                    "scenario_type": (
                        row.scenario_type
                    ),
                    "method": method,
                    "n_cells": n,
                    "k_ratio": row.k_ratio,
                    "altered_radius_m": RS,
                    "numerical_flow_m3_day": (
                        solution["q_well_m3_s"]
                        * 86400
                    ),
                    "analytical_flow_m3_day": (
                        solution["q_exact_m3_s"]
                        * 86400
                    ),
                    "relative_flow_error": (
                        solution[
                            "relative_flow_error"
                        ]
                    ),
                    "pressure_rmse_Pa": (
                        solution[
                            "pressure_rmse_Pa"
                        ]
                    ),
                    "pressure_relative_l2": (
                        solution[
                            "pressure_relative_l2"
                        ]
                    ),
                    "mass_balance_error": (
                        solution[
                            "mass_balance_error"
                        ]
                    ),
                    "max_local_residual": (
                        solution[
                            "max_local_residual"
                        ]
                    ),
                    "monotonic_pressure": (
                        solution[
                            "monotonic_pressure"
                        ]
                    ),
                })

    return pd.DataFrame(records)


# ==========================================================
# CONVERGENCE ORDER
# ==========================================================

def calculate_convergence_order(results):

    records = []

    standard = results.loc[
        results["method"] == "standard"
    ]

    for scenario, group in standard.groupby(
        "scenario"
    ):

        group = group.sort_values(
            "n_cells"
        )

        # Use the finest four grid levels.

        fine = group.tail(4)

        x = np.log(
            fine["n_cells"].to_numpy()
        )

        y = np.log(
            np.maximum(
                fine[
                    "relative_flow_error"
                ].to_numpy(),
                1e-16,
            )
        )

        slope, intercept = np.polyfit(
            x, y, 1
        )

        records.append({
            "scenario": scenario,
            "estimated_convergence_order": (
                -float(slope)
            ),
            "coarse_grid_error": float(
                group[
                    "relative_flow_error"
                ].iloc[0]
            ),
            "fine_grid_error": float(
                group[
                    "relative_flow_error"
                ].iloc[-1]
            ),
        })

    return pd.DataFrame(records)


# ==========================================================
# FIGURES
# ==========================================================

def generate_figures(results, scenarios):

    selected = [
        "initial_loading_0h",
        "7000psi_loading_0h",
        "rest_after_7000psi_730h",
        "hypothetical_stimulation_5x",
    ]

    # ------------------------------------------------------
    # Figure 1: Pressure profiles
    # ------------------------------------------------------

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    profiles = []

    for name in selected:

        row = scenarios.loc[
            scenarios["scenario"] == name
        ].iloc[0]

        k_altered = (
            row["k_altered_mD"]
            * MD_TO_M2
        )

        solution = solve_radial_fvm(
            160,
            k_altered,
            RS,
            "standard",
        )

        radii = solution["centers"]

        ax.plot(
            radii,
            solution["analytical_pressure"]
            / 1e6,
            label=name.replace("_", " "),
        )

        ax.scatter(
            radii[::10],
            solution["pressure"][::10]
            / 1e6,
            s=13,
            marker="o",
        )

        for i, radius in enumerate(radii):

            profiles.append({
                "scenario": name,
                "radius_m": radius,
                "numerical_pressure_Pa": (
                    solution["pressure"][i]
                ),
                "analytical_pressure_Pa": (
                    solution[
                        "analytical_pressure"
                    ][i]
                ),
                "permeability_mD": (
                    solution["permeability"][i]
                    / MD_TO_M2
                ),
            })

    ax.axvline(
        RS,
        color="black",
        linestyle=":",
        label="Altered-zone boundary",
    )

    ax.set_xscale("log")

    ax.set_xlabel("Radius (m)")

    ax.set_ylabel(
        "Pressure relative to well (MPa)"
    )

    ax.set_title(
        "Analytical and finite-volume "
        "radial pressure profiles"
    )

    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)

    fig.tight_layout()

    fig.savefig(
        FIGURES / "01_pressure_profiles.png",
        dpi=300,
    )

    plt.close(fig)

    pd.DataFrame(profiles).to_csv(
        OUTPUT / "pressure_profiles.csv",
        index=False,
    )

    # ------------------------------------------------------
    # Figure 2: Grid convergence
    # ------------------------------------------------------

    fig, ax = plt.subplots(
        figsize=(9, 6)
    )

    for name in selected:

        group = results.loc[
            (results["scenario"] == name)
            & (results["method"] == "standard")
        ].sort_values("n_cells")

        ax.loglog(
            group["n_cells"],
            group["relative_flow_error"],
            marker="o",
            label=name.replace("_", " "),
        )

    n = np.asarray(
        GRID_LEVELS, dtype=float
    )

    reference_error = 0.01 * (
        n / n[0]
    ) ** (-2)

    ax.loglog(
        n,
        reference_error,
        "k--",
        label="Second-order reference",
    )

    ax.set_xlabel("Number of radial cells")
    ax.set_ylabel("Relative flow-rate error")

    ax.set_title(
        "Grid convergence of standard FVM"
    )

    ax.grid(
        True, which="both", alpha=0.25
    )

    ax.legend(fontsize=8)

    fig.tight_layout()

    fig.savefig(
        FIGURES / "02_grid_convergence.png",
        dpi=300,
    )

    plt.close(fig)

    # ------------------------------------------------------
    # Figure 3: Method comparison
    # ------------------------------------------------------

    fig, ax = plt.subplots(
        figsize=(9, 6)
    )

    summary = results.groupby([
        "method",
        "n_cells",
    ])["relative_flow_error"].max()

    for method in METHODS:

        series = summary.loc[method]

        ax.loglog(
            series.index,
            np.maximum(
                series.values, 1e-18
            ),
            marker="o",
            label=method,
        )

    ax.set_xlabel("Number of radial cells")

    ax.set_ylabel(
        "Maximum relative flow error"
    )

    ax.set_title(
        "Standard versus log-integrated FVM"
    )

    ax.grid(
        True, which="both", alpha=0.25
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        FIGURES / "03_method_comparison.png",
        dpi=300,
    )

    plt.close(fig)


# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 75)
    print("GEOTHERMAL RESERVOIR STIMULATION MODELLING")
    print("PHASE 04: FINITE VOLUME RADIAL FLOW SOLVER")
    print("=" * 75)

    scenarios = pd.read_csv(
        INPUT / "scenario_definitions.csv"
    )

    results = run_verification(
        scenarios
    )

    results.to_csv(
        OUTPUT / "fvm_verification_results.csv",
        index=False,
    )

    convergence = (
        calculate_convergence_order(
            results
        )
    )

    convergence.to_csv(
        OUTPUT / "convergence_order.csv",
        index=False,
    )

    print("\nNUMERICAL VERIFICATION SUMMARY")
    print("=" * 75)

    summary = results.groupby([
        "method",
        "n_cells",
    ]).agg(
        max_flow_error=(
            "relative_flow_error", "max"
        ),
        max_pressure_rmse_Pa=(
            "pressure_rmse_Pa", "max"
        ),
        max_mass_balance_error=(
            "mass_balance_error", "max"
        ),
        max_local_residual=(
            "max_local_residual", "max"
        ),
    )

    print(
        summary.to_string(
            float_format=lambda x: (
                f"{x:.6e}"
            )
        )
    )

    print("\nESTIMATED CONVERGENCE ORDER")
    print("=" * 75)

    print(
        convergence.to_string(index=False)
    )

    fine = results.loc[
        results["n_cells"]
        == max(GRID_LEVELS)
    ]

    exact_method = fine.loc[
        fine["method"] == "log_integrated"
    ]

    standard_method = fine.loc[
        fine["method"] == "standard"
    ]

    checks = {
        "all_pressures_monotonic": bool(
            results[
                "monotonic_pressure"
            ].all()
        ),
        "all_production_rates_positive": bool(
            (
                results[
                    "numerical_flow_m3_day"
                ] > 0
            ).all()
        ),
        "global_mass_balance_pass": bool(
            results[
                "mass_balance_error"
            ].max() < 1e-8
        ),
        "local_mass_balance_pass": bool(
            results[
                "max_local_residual"
            ].max() < 1e-8
        ),
        "log_integrated_benchmark_pass": bool(
            exact_method[
                "relative_flow_error"
            ].max() < 1e-8
        ),
        "standard_fine_grid_pass": bool(
            standard_method[
                "relative_flow_error"
            ].max() < 1e-3
        ),
        "standard_error_reduction_pass": bool(
            (
                convergence["fine_grid_error"]
                < convergence["coarse_grid_error"]
            ).all()
        ),
    }

    print("\nVERIFICATION CHECKS")
    print("=" * 75)

    for name, passed in checks.items():

        status = (
            "PASSED" if passed else "FAILED"
        )

        print(f"{name}: {status}")

    report = {
        "scenarios": int(len(scenarios)),
        "grid_levels": GRID_LEVELS,
        "methods": METHODS,
        "total_simulations": int(len(results)),
        "checks": checks,
        "verification_passed": bool(
            all(checks.values())
        ),
        "scope": (
            "Numerical verification against "
            "steady two-zone radial Darcy flow."
        ),
        "limitation": (
            "Not independent experimental "
            "or field-scale validation."
        ),
    }

    (OUTPUT / "verification_report.json").write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    generate_figures(
        results, scenarios
    )

    print("\nTOTAL SIMULATIONS:", len(results))
    print("FIGURES GENERATED: 3")

    print("\nOUTPUT:", OUTPUT)
    print("FIGURES:", FIGURES)

    print("=" * 75)

    if all(checks.values()):

        print(
            "PHASE 04 COMPLETED: "
            "ALL CHECKS PASSED"
        )

    else:

        print(
            "PHASE 04 COMPLETED: "
            "REVIEW FAILED CHECKS"
        )

    print("=" * 75)


if __name__ == "__main__":
    main()
