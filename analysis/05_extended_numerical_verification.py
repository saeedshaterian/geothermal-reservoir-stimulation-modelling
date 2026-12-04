
from pathlib import Path
import importlib.util
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ==========================================================
# CONFIGURATION
# ==========================================================

PROJECT = Path(__file__).resolve().parents[1]

OUTPUT = PROJECT / "outputs/phase05"
FIGURES = PROJECT / "figures/phase05"

OUTPUT.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

SOLVER_PATH = (
    PROJECT
    / "analysis"
    / "04_finite_volume_radial_solver.py"
)

spec = importlib.util.spec_from_file_location(
    "radial_solver",
    SOLVER_PATH,
)

solver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(solver)

K_RATIOS = [
    0.01, 0.1, 0.5, 1.0,
    2.0, 5.0, 10.0, 100.0,
]

RADII = [
    0.11, 0.2, 0.5, 1.0,
    5.0, 20.0, 100.0, 450.0,
]

GRID_LEVELS = [40, 160, 640]

METHODS = [
    "standard",
    "log_integrated",
]


# ==========================================================
# EXTENDED VERIFICATION
# ==========================================================

def run_extended_verification():

    records = []

    for ratio in K_RATIOS:

        k_altered = solver.K0 * ratio

        for radius in RADII:

            for n in GRID_LEVELS:

                for method in METHODS:

                    solution = solver.solve_radial_fvm(
                        n,
                        k_altered,
                        radius,
                        method,
                    )

                    records.append({
                        "k_ratio": ratio,
                        "altered_radius_m": radius,
                        "n_cells": n,
                        "method": method,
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
# PHYSICAL CONSISTENCY TESTS
# ==========================================================

def physical_consistency_tests():

    checks = []

    for radius in RADII:

        flows = []

        for ratio in K_RATIOS:

            solution = solver.solve_radial_fvm(
                160,
                solver.K0 * ratio,
                radius,
                "log_integrated",
            )

            flows.append(
                solution["q_well_m3_s"]
            )

        checks.append({
            "test": "flow_increases_with_permeability",
            "parameter": radius,
            "passed": bool(
                np.all(np.diff(flows) > 0)
            ),
        })

    for ratio in K_RATIOS:

        flows = []

        for radius in RADII:

            solution = solver.solve_radial_fvm(
                160,
                solver.K0 * ratio,
                radius,
                "log_integrated",
            )

            flows.append(
                solution["q_well_m3_s"]
            )

        flows = np.asarray(flows)

        if ratio < 1.0:

            passed = np.all(
                np.diff(flows) < 0
            )

        elif ratio > 1.0:

            passed = np.all(
                np.diff(flows) > 0
            )

        else:

            passed = np.allclose(
                flows,
                flows[0],
                rtol=1e-8,
                atol=0.0,
            )

        checks.append({
            "test": "radius_response_consistency",
            "parameter": ratio,
            "passed": bool(passed),
        })

    return pd.DataFrame(checks)


# ==========================================================
# GRID CONVERGENCE
# ==========================================================

def evaluate_convergence(results):

    records = []

    standard = results.loc[
        results["method"] == "standard"
    ]

    for (ratio, radius), group in standard.groupby(
        ["k_ratio", "altered_radius_m"]
    ):

        group = group.sort_values("n_cells")

        errors = group[
            "relative_flow_error"
        ].to_numpy()

        grids = group[
            "n_cells"
        ].to_numpy()

        slope, _ = np.polyfit(
            np.log(grids),
            np.log(
                np.maximum(errors, 1e-18)
            ),
            1,
        )

        records.append({
            "k_ratio": ratio,
            "altered_radius_m": radius,
            "convergence_order": -float(slope),
            "coarse_error": errors[0],
            "fine_error": errors[-1],
            "error_reduction_factor": (
                errors[0]
                / max(errors[-1], 1e-18)
            ),
            "error_decreased": bool(
                errors[-1] < errors[0]
            ),
        })

    return pd.DataFrame(records)


# ==========================================================
# SCIENTIFIC FIGURES
# ==========================================================

def generate_figures(results, convergence):

    # Figure 1: Fine-grid error heatmap

    fine = results.loc[
        (results["method"] == "standard")
        & (results["n_cells"] == 640)
    ]

    pivot = fine.pivot(
        index="k_ratio",
        columns="altered_radius_m",
        values="relative_flow_error",
    )

    values = np.log10(
        np.maximum(
            pivot.to_numpy(), 1e-18
        )
    )

    fig, ax = plt.subplots(figsize=(11, 7))

    image = ax.imshow(
        values,
        aspect="auto",
        origin="lower",
        cmap="viridis",
    )

    ax.set_xticks(
        range(len(pivot.columns))
    )

    ax.set_xticklabels(
        [f"{x:g}" for x in pivot.columns]
    )

    ax.set_yticks(
        range(len(pivot.index))
    )

    ax.set_yticklabels(
        [f"{x:g}" for x in pivot.index]
    )

    ax.set_xlabel("Altered-zone radius (m)")
    ax.set_ylabel(
        r"Altered-zone permeability ratio, $k_s/k_0$"
    )
    ax.set_title(
        "Extended FVM verification: relative flow error\n"
        "Standard discretization, 640 radial cells"
    )

    fig.colorbar(
        image,
        ax=ax,
        
    label=r"$\log_{10}(\max(\varepsilon_q,10^{-18}))$",

    )

    fig.text(
        0.5,
        0.015,
        "Relative flow error against the analytical benchmark; "
        "logarithmic display floor: 1e-18.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.045, 1, 1))

    fig.savefig(
        FIGURES / "01_extended_error_heatmap.png",
        dpi=300,
    )

    plt.close(fig)

    # Figure 2: Convergence-order distribution

    fig, ax = plt.subplots(figsize=(9, 6))

    ax.hist(
        convergence["convergence_order"],
        bins=20,
        edgecolor="black",
        alpha=0.8,
    )

    ax.axvline(
        2.0,
        linestyle="--",
        color="black",
        label="Second-order reference",
    )

    ax.set_xlabel(
        "Estimated convergence order"
    )

    ax.set_ylabel("Number of cases")

    ax.set_title(
        "Convergence across extended scenarios"
    )

    ax.legend()
    ax.grid(alpha=0.25)

    fig.tight_layout()

    fig.savefig(
        FIGURES
        / "02_convergence_order_distribution.png",
        dpi=300,
    )

    plt.close(fig)

    # Figure 3: Productivity response

    baseline = solver.solve_radial_fvm(
        160,
        solver.K0,
        1.0,
        "log_integrated",
    )["q_well_m3_s"]

    fig, ax = plt.subplots(figsize=(10, 6))

    for radius in [0.2, 1.0, 5.0, 20.0, 100.0]:

        group = results.loc[
            (results["method"] == "log_integrated")
            & (results["n_cells"] == 160)
            & (results["altered_radius_m"] == radius)
        ].sort_values("k_ratio")

        relative_productivity = (
            group["numerical_flow_m3_day"]
            / (baseline * 86400)
        )

        ax.plot(
            group["k_ratio"],
            relative_productivity,
            marker="o",
            label=f"Radius = {radius:g} m",
        )

    ax.axhline(
        1.0,
        color="black",
        linestyle=":",
    )

    ax.set_xscale("log")
    ax.set_yscale("log")

    ax.set_xlabel("Permeability ratio")
    ax.set_ylabel("Relative well productivity")

    ax.set_title(
        "Extended permeability and radius sensitivity"
    )

    ax.grid(
        True,
        which="both",
        alpha=0.25,
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        FIGURES
        / "03_extended_productivity_sensitivity.png",
        dpi=300,
    )

    plt.close(fig)


# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 75)
    print("GEOTHERMAL RESERVOIR STIMULATION MODELLING")
    print("PHASE 05: EXTENDED NUMERICAL VERIFICATION")
    print("=" * 75)

    results = run_extended_verification()

    physical = physical_consistency_tests()

    convergence = evaluate_convergence(results)

    results.to_csv(
        OUTPUT / "extended_verification_results.csv",
        index=False,
    )

    physical.to_csv(
        OUTPUT / "physical_consistency_tests.csv",
        index=False,
    )

    convergence.to_csv(
        OUTPUT / "extended_convergence_results.csv",
        index=False,
    )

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

    print("\nEXTENDED VERIFICATION SUMMARY")
    print("=" * 75)

    print(
        summary.to_string(
            float_format=lambda x: f"{x:.6e}"
        )
    )

    print("\nCONVERGENCE STATISTICS")
    print("=" * 75)

    print(
        convergence[
            "convergence_order"
        ].describe()
    )

    print("\nPHYSICAL CONSISTENCY")
    print("=" * 75)

    print(
        physical.to_string(index=False)
    )

    exact = results.loc[
        results["method"] == "log_integrated"
    ]

    fine_standard = results.loc[
        (results["method"] == "standard")
        & (results["n_cells"] == 640)
    ]

    checks = {
        "expected_simulation_count": (
            len(results) == 384
        ),
        "all_numeric_results_finite": bool(
            np.isfinite(
                results.select_dtypes(
                    include="number"
                ).to_numpy()
            ).all()
        ),
        "positive_flow_rates": bool(
            (
                results["numerical_flow_m3_day"]
                > 0
            ).all()
        ),
        "monotonic_pressure": bool(
            results["monotonic_pressure"].all()
        ),
        "global_mass_balance": bool(
            results[
                "mass_balance_error"
            ].max() < 1e-7
        ),
        "local_mass_balance": bool(
            results[
                "max_local_residual"
            ].max() < 1e-7
        ),
        "log_integrated_accuracy": bool(
            exact[
                "relative_flow_error"
            ].max() < 1e-7
        ),
        "standard_fine_grid_accuracy": bool(
            fine_standard[
                "relative_flow_error"
            ].max() < 1e-3
        ),
        "standard_error_reduction": bool(
            convergence[
                "error_decreased"
            ].all()
        ),
        "physical_consistency": bool(
            physical["passed"].all()
        ),
    }

    print("\nVERIFICATION CHECKS")
    print("=" * 75)

    for name, passed in checks.items():

        print(
            f"{name}: "
            f"{'PASSED' if passed else 'FAILED'}"
        )

    report = {
        "simulations": int(len(results)),
        "physical_tests": int(len(physical)),
        "convergence_cases": int(len(convergence)),
        "checks": checks,
        "all_checks_passed": bool(
            all(checks.values())
        ),
        "scope": (
            "Extended steady-state radial "
            "Darcy-flow numerical verification."
        ),
        "limitation": (
            "Interface-aligned meshes; "
            "hypothetical permeability contrasts; "
            "no independent field validation."
        ),
    }

    (OUTPUT / "extended_verification_report.json").write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    generate_figures(
        results,
        convergence,
    )

    print("\nTOTAL SIMULATIONS:", len(results))
    print("PHYSICAL TESTS:", len(physical))
    print("CONVERGENCE CASES:", len(convergence))
    print("FIGURES GENERATED: 3")

    print("\nOUTPUT:", OUTPUT)
    print("FIGURES:", FIGURES)

    print("=" * 75)

    if all(checks.values()):

        print(
            "PHASE 05 COMPLETED: "
            "ALL CHECKS PASSED"
        )

    else:

        print(
            "PHASE 05 COMPLETED: "
            "REVIEW FAILED CHECKS"
        )

    print("=" * 75)


if __name__ == "__main__":
    main()
