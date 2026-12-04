
from pathlib import Path
import importlib.util
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from scipy.interpolate import PchipInterpolator


# ==========================================================
# CONFIGURATION
# ==========================================================

PROJECT = Path(__file__).resolve().parents[1]

OUTPUT = PROJECT / "outputs/phase06"
FIGURES = PROJECT / "figures/phase06"

OUTPUT.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

DATA_PATH = (
    PROJECT
    / "data/processed/reconciled_permeability.csv"
)

SOLVER_PATH = (
    PROJECT
    / "analysis/04_finite_volume_radial_solver.py"
)

spec = importlib.util.spec_from_file_location(
    "radial_solver",
    SOLVER_PATH,
)

solver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(solver)

MD_TO_M2 = 9.869233e-16

HISTORIES = [5000, 7000]

ALTERED_RADII = [0.2, 1.0, 5.0, 20.0]

N_CELLS = 160

N_TIME_POINTS = 101

METHODS = ["linear", "pchip"]


# ==========================================================
# DATA PREPARATION
# ==========================================================

def prepare_data():

    df = pd.read_csv(DATA_PATH)

    required = [
        "sample",
        "pressure_psi",
        "stage",
        "rest_time_hr",
        "permeability_mD",
    ]

    missing = set(required) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    df = df.loc[
        df["sample"] == "B9"
    ].copy()

    if len(df) != 72:
        raise ValueError(
            "Unexpected B9 record count."
        )

    baseline = df.loc[
        df["stage"] == "initial_loading",
        ["pressure_psi", "permeability_mD"],
    ].rename(columns={
        "permeability_mD": "k_initial_mD"
    })

    if len(baseline) != 8:
        raise ValueError(
            "Expected eight baseline pressures."
        )

    if baseline["pressure_psi"].duplicated().any():
        raise ValueError(
            "Duplicate baseline pressures."
        )

    merged = df.merge(
        baseline,
        on="pressure_psi",
        how="left",
        validate="many_to_one",
    )

    if merged["k_initial_mD"].isna().any():
        raise ValueError(
            "Unmatched reference pressure."
        )

    merged["k_ratio"] = (
        merged["permeability_mD"]
        / merged["k_initial_mD"]
    )

    if (merged["k_ratio"] <= 0).any():
        raise ValueError(
            "Nonpositive permeability ratio."
        )

    merged.to_csv(
        OUTPUT / "matched_permeability_ratios.csv",
        index=False,
    )

    return merged


# ==========================================================
# RECOVERY INTERPOLATION
# ==========================================================

def interpolate_history(df):

    records = []
    checks = []

    pressures = sorted(
        df["pressure_psi"].unique()
    )

    for history in HISTORIES:

        for pressure in pressures:

            recovery = df.loc[
                (
                    df["stage"]
                    == f"rest_after_{history}psi"
                )
                & (
                    df["pressure_psi"] == pressure
                )
            ].sort_values("rest_time_hr")

            if len(recovery) != 3:
                raise ValueError(
                    "Expected three recovery times."
                )

            times = recovery[
                "rest_time_hr"
            ].to_numpy(dtype=float)

            ratios = recovery[
                "k_ratio"
            ].to_numpy(dtype=float)

            if np.any(np.diff(times) <= 0):
                raise ValueError(
                    "Invalid recovery time sequence."
                )

            interpolator = PchipInterpolator(
                times,
                ratios,
                extrapolate=False,
            )

            time_grid = np.unique(
                np.concatenate([
                    np.linspace(
                        times.min(),
                        times.max(),
                        N_TIME_POINTS,
                    ),
                    times,
                ])
            )

            linear = np.interp(
                time_grid,
                times,
                ratios,
            )

            pchip = interpolator(time_grid)

            anchor_error = np.max(
                np.abs(
                    interpolator(times) - ratios
                )
            )

            bounded = bool(
                np.all(
                    pchip >= ratios.min() - 1e-12
                )
                and np.all(
                    pchip <= ratios.max() + 1e-12
                )
            )

            checks.append({
                "history_psi": history,
                "measurement_pressure_psi": pressure,
                "anchor_error": float(anchor_error),
                "bounded_interpolation": bounded,
                "positive_interpolation": bool(
                    np.all(pchip > 0)
                ),
                "finite_interpolation": bool(
                    np.isfinite(pchip).all()
                ),
                "time_min_hr": float(times.min()),
                "time_max_hr": float(times.max()),
            })

            for method, values in [
                ("linear", linear),
                ("pchip", pchip),
            ]:

                for time, ratio in zip(
                    time_grid,
                    values,
                ):

                    records.append({
                        "history_psi": history,
                        "measurement_pressure_psi": pressure,
                        "rest_time_hr": time,
                        "method": method,
                        "k_ratio": ratio,
                        "k_initial_lab_mD": float(
                            recovery[
                                "k_initial_mD"
                            ].iloc[0]
                        ),
                        "is_measured_time": bool(
                            np.any(
                                np.isclose(
                                    time,
                                    times,
                                    rtol=0.0,
                                    atol=1e-9,
                                )
                            )
                        ),
                    })

    return (
        pd.DataFrame(records),
        pd.DataFrame(checks),
    )


# ==========================================================
# RADIAL FLOW RESPONSE
# ==========================================================

def calculate_productivity(interpolated):

    rw = solver.RW
    re = solver.RE

    log_resistance = np.log(re / rw)

    baseline_flow = solver.solve_radial_fvm(
        N_CELLS,
        solver.K0,
        1.0,
        "log_integrated",
    )["q_well_m3_s"]

    records = []

    for radius in ALTERED_RADII:

        result = interpolated.copy()

        result["altered_radius_m"] = radius

        result["k_reservoir_mD"] = (
            solver.K0 / MD_TO_M2
        )

        result["k_altered_model_mD"] = (
            result["k_reservoir_mD"]
            * result["k_ratio"]
        )

        result["skin_factor"] = (
            1.0 / result["k_ratio"] - 1.0
        ) * np.log(radius / rw)

        result["productivity_ratio"] = (
            log_resistance
            / (
                log_resistance
                + result["skin_factor"]
            )
        )

        result["flow_rate_m3_day"] = (
            baseline_flow
            * 86400
            * result["productivity_ratio"]
        )

        result["productivity_change_pct"] = (
            100.0
            * (
                result["productivity_ratio"]
                - 1.0
            )
        )

        records.append(result)

    return pd.concat(
        records,
        ignore_index=True,
    )


# ==========================================================
# FVM CROSS-CHECK AT MEASURED TIMES
# ==========================================================

def verify_with_fvm(results):

    selected = results.loc[
        (results["method"] == "pchip")
        & results["is_measured_time"]
    ].copy()

    records = []

    for row in selected.itertuples(index=False):

        k_altered = (
            solver.K0 * row.k_ratio
        )

        solution = solver.solve_radial_fvm(
            N_CELLS,
            k_altered,
            row.altered_radius_m,
            "log_integrated",
        )

        q_fvm = (
            solution["q_well_m3_s"]
            * 86400
        )

        q_analytical = row.flow_rate_m3_day

        relative_error = (
            abs(q_fvm - q_analytical)
            / abs(q_analytical)
        )

        records.append({
            "history_psi": row.history_psi,
            "measurement_pressure_psi": (
                row.measurement_pressure_psi
            ),
            "rest_time_hr": row.rest_time_hr,
            "altered_radius_m": (
                row.altered_radius_m
            ),
            "k_ratio": row.k_ratio,
            "analytical_flow_m3_day": (
                q_analytical
            ),
            "fvm_flow_m3_day": q_fvm,
            "relative_error": relative_error,
            "mass_balance_error": (
                solution["mass_balance_error"]
            ),
        })

    return pd.DataFrame(records)


# ==========================================================
# INTERPOLATION METHOD COMPARISON
# ==========================================================

def compare_methods(results):

    keys = [
        "history_psi",
        "measurement_pressure_psi",
        "rest_time_hr",
        "altered_radius_m",
    ]

    pivot = results.pivot(
        index=keys,
        columns="method",
        values="productivity_ratio",
    ).reset_index()

    pivot["absolute_difference"] = (
        pivot["pchip"] - pivot["linear"]
    ).abs()

    pivot["difference_percentage_points"] = (
        100.0 * pivot["absolute_difference"]
    )

    summary = pivot.groupby([
        "history_psi",
        "altered_radius_m",
    ]).agg(
        mean_difference_pp=(
            "difference_percentage_points",
            "mean",
        ),
        max_difference_pp=(
            "difference_percentage_points",
            "max",
        ),
    ).reset_index()

    return pivot, summary


# ==========================================================
# MEASURED-STAGE RESPONSE
# ==========================================================

def measured_stage_response(df):

    records = []

    log_resistance = np.log(
        solver.RE / solver.RW
    )

    for row in df.itertuples(index=False):

        for radius in ALTERED_RADII:

            skin = (
                1.0 / row.k_ratio - 1.0
            ) * np.log(radius / solver.RW)

            productivity = (
                log_resistance
                / (log_resistance + skin)
            )

            records.append({
                "stage": row.stage,
                "measurement_pressure_psi": (
                    row.pressure_psi
                ),
                "rest_time_hr": row.rest_time_hr,
                "altered_radius_m": radius,
                "k_ratio": row.k_ratio,
                "skin_factor": skin,
                "productivity_ratio": productivity,
                "productivity_change_pct": (
                    100.0 * (productivity - 1.0)
                ),
            })

    return pd.DataFrame(records)


# ==========================================================
# SCIENTIFIC FIGURES
# ==========================================================

def generate_figures(
    df,
    results,
    measured,
    comparison,
):

    pressures = sorted(
        df["pressure_psi"].unique()
    )

    # Figure 1: Recovery permeability histories

    fig, axes = plt.subplots(
        1, 2,
        figsize=(13, 5),
        sharey=True,
    )

    for ax, history in zip(
        axes, HISTORIES
    ):

        for pressure in pressures:

            group = results.loc[
                (results["history_psi"] == history)
                & (
                    results["measurement_pressure_psi"]
                    == pressure
                )
                & (results["method"] == "pchip")
                & (results["altered_radius_m"] == 1.0)
            ]

            line, = ax.plot(
                group["rest_time_hr"],
                group["k_ratio"],
                label=f"{pressure:g} psi",
                linewidth=1.5,
            )

            observed = group.loc[
                group["is_measured_time"]
            ]

            ax.scatter(
                observed["rest_time_hr"],
                observed["k_ratio"],
                s=25,
                color=line.get_color(),
                edgecolors="white",
                linewidths=0.4,
                zorder=3,
            )

        ax.axhline(
            1.0,
            color="black",
            linestyle=":",
        )

        ax.set_title(
            f"{history} psi loading history"
        )

        ax.set_xlabel("Recorded rest time (h)")
        ax.grid(alpha=0.25)

    axes[0].set_ylabel(
        "Permeability / initial permeability"
    )

    axes[1].legend(fontsize=8)

    fig.suptitle(
        "Laboratory permeability recovery histories"
    )

    fig.text(
        0.5,
        0.015,
        "Markers: measured observations; "
        "lines: PCHIP interpolation within measured rest-time bounds. "
        "One carbonate specimen (B9).",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.055, 1, 1))

    fig.savefig(
        FIGURES / "01_permeability_histories.png",
        dpi=300,
    )

    plt.close(fig)

    # Figure 2: Productivity recovery envelope

    fig, axes = plt.subplots(
        1, 2,
        figsize=(13, 5),
        sharey=True,
    )

    for ax, history in zip(
        axes, HISTORIES
    ):

        for radius in ALTERED_RADII:

            group = results.loc[
                (results["history_psi"] == history)
                & (results["method"] == "pchip")
                & (
                    results["altered_radius_m"]
                    == radius
                )
            ]

            envelope = group.groupby(
                "rest_time_hr"
            )["productivity_ratio"].agg(
                ["min", "mean", "max"]
            ).reset_index()

            line, = ax.plot(
                envelope["rest_time_hr"],
                envelope["mean"],
                label=f"Radius {radius:g} m",
            )

            ax.fill_between(
                envelope["rest_time_hr"],
                envelope["min"],
                envelope["max"],
                color=line.get_color(),
                alpha=0.12,
            )

        ax.axhline(
            1.0,
            color="black",
            linestyle=":",
        )

        ax.set_title(
            f"{history} psi loading history"
        )

        ax.set_xlabel("Recorded rest time (h)")
        ax.grid(alpha=0.25)

    axes[0].set_ylabel(
        "Relative well productivity"
    )

    axes[1].legend(fontsize=8)

    fig.suptitle(
        "Laboratory-informed productivity response"
    )

    
    
    # Create a shared legend outside the plotting axes.
    handles, labels = fig.axes[1].get_legend_handles_labels()

    # Remove existing legends from both subplots.
    for axis in fig.axes:
        legend = axis.get_legend()

        if legend is not None:
            legend.remove()

    # Place the shared legend above both subplots.
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.92),
        ncol=4,
        fontsize=9,
        frameon=False,
    )

    # Explain the scientific meaning of the shaded envelopes.
    fig.text(
        0.5,
        0.015,
        "Lines: mean; shading: minimum-maximum across "
        "laboratory measurement pressures. "
        "Not statistical confidence intervals.",
        ha="center",
        fontsize=9,
    )

    # Reserve sufficient space for the shared legend,
    # figure title, and explanatory footer.
    fig.tight_layout(
        rect=(0, 0.055, 1, 0.85)
    )

    # Save the publication-quality figure.
    fig.savefig(
        FIGURES / "02_productivity_envelopes.png",
        dpi=300,
    )

    plt.close(fig)



    # Figure 3: Measured-stage productivity

    fig, ax = plt.subplots(figsize=(10, 6))

    for history in HISTORIES:

        group = measured.loc[
            (
                measured["stage"].isin([
                    f"{history}psi_loading",
                    f"rest_after_{history}psi",
                ])
            )
            & (
                measured["altered_radius_m"] == 1.0
            )
        ]

        summary = group.groupby(
            "rest_time_hr"
        )["productivity_ratio"].agg(
            ["min", "mean", "max"]
        ).reset_index()

        line, = ax.plot(
            summary["rest_time_hr"],
            summary["mean"],
            marker="o",
            linestyle="--",
            label=f"{history} psi history",
        )

        ax.fill_between(
            summary["rest_time_hr"],
            summary["min"],
            summary["max"],
            color=line.get_color(),
            alpha=0.15,
        )

    ax.axhline(
        1.0,
        color="black",
        linestyle=":",
    )

    ax.set_xlabel("Recorded rest time (h)")
    ax.set_ylabel("Relative well productivity")

    ax.set_title(
        "Measured-stage productivity scenarios\n"
        "Loading reference at t=0; "
        "dashed lines are visual guides"
    )

    ax.grid(alpha=0.25)
    ax.legend()

    fig.tight_layout()

    fig.savefig(
        FIGURES / "03_measured_stage_productivity.png",
        dpi=300,
    )

    plt.close(fig)

    # Figure 4: Interpolation sensitivity

    fig, ax = plt.subplots(figsize=(9, 6))

    for history in HISTORIES:

        group = comparison.loc[
            comparison["history_psi"] == history
        ].sort_values("altered_radius_m")

        ax.plot(
            group["altered_radius_m"],
            group["max_difference_pp"],
            marker="o",
            label=f"{history} psi history",
        )

    ax.set_xscale("log")

    ax.set_xlabel("Altered-zone radius (m)")

    ax.set_ylabel(
        "Maximum productivity difference "
        "(percentage points)"
    )

    ax.set_title(
        "Recovery interpolation sensitivity\n"
        "Linear interpolation versus PCHIP"
    )

    ax.legend()
    ax.grid(alpha=0.25)

    fig.tight_layout()

    fig.savefig(
        FIGURES / "04_interpolation_sensitivity.png",
        dpi=300,
    )

    plt.close(fig)


# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 75)
    print("GEOTHERMAL RESERVOIR STIMULATION MODELLING")
    print("PHASE 06: PERMEABILITY HISTORY INTEGRATION")
    print("=" * 75)

    df = prepare_data()

    interpolated, interpolation_checks = (
        interpolate_history(df)
    )

    results = calculate_productivity(
        interpolated
    )

    fvm = verify_with_fvm(results)

    measured = measured_stage_response(df)

    differences, comparison = compare_methods(
        results
    )

    datasets = {
        "interpolated_permeability.csv": (
            interpolated
        ),
        "interpolation_checks.csv": (
            interpolation_checks
        ),
        "history_productivity_results.csv": (
            results
        ),
        "fvm_history_crosscheck.csv": fvm,
        "measured_stage_productivity.csv": measured,
        "interpolation_method_differences.csv": (
            differences
        ),
        "interpolation_sensitivity_summary.csv": (
            comparison
        ),
    }

    for filename, table in datasets.items():

        table.to_csv(
            OUTPUT / filename,
            index=False,
        )

    print("\nDATA SUMMARY")
    print("=" * 75)

    print("Laboratory observations:", len(df))

    print(
        "Measurement pressure levels:",
        df["pressure_psi"].nunique(),
    )

    print(
        "Recovery history curves:",
        len(interpolation_checks),
    )

    print(
        "Interpolated records:",
        len(interpolated),
    )

    print(
        "Productivity scenarios:",
        len(results),
    )

    print(
        "FVM cross-checks:",
        len(fvm),
    )

    print("\nMEASURED STAGE SUMMARY")
    print("=" * 75)

    summary = measured.loc[
        measured["altered_radius_m"] == 1.0
    ].groupby([
        "stage",
        "rest_time_hr",
    ]).agg(
        mean_k_ratio=("k_ratio", "mean"),
        mean_productivity=(
            "productivity_ratio", "mean"
        ),
        min_productivity=(
            "productivity_ratio", "min"
        ),
        max_productivity=(
            "productivity_ratio", "max"
        ),
    )

    print(summary.round(6).to_string())

    print("\nINTERPOLATION SENSITIVITY")
    print("=" * 75)

    print(
        comparison.round(8).to_string(
            index=False
        )
    )

    checks = {
        "expected_laboratory_records": (
            len(df) == 72
        ),
        "expected_recovery_curves": (
            len(interpolation_checks) == 16
        ),
        "expected_fvm_crosschecks": (
            len(fvm) == 192
        ),
        "interpolation_anchor_accuracy": bool(
            interpolation_checks[
                "anchor_error"
            ].max() < 1e-12
        ),
        "bounded_interpolation": bool(
            interpolation_checks[
                "bounded_interpolation"
            ].all()
        ),
        "positive_interpolation": bool(
            interpolation_checks[
                "positive_interpolation"
            ].all()
        ),
        "finite_interpolation": bool(
            interpolation_checks[
                "finite_interpolation"
            ].all()
        ),
        "positive_productivity": bool(
            (
                results["productivity_ratio"] > 0
            ).all()
        ),
        "finite_productivity": bool(
            np.isfinite(
                results["productivity_ratio"]
            ).all()
        ),
        "fvm_crosscheck_accuracy": bool(
            fvm["relative_error"].max() < 1e-8
        ),
        "fvm_mass_balance": bool(
            fvm["mass_balance_error"].max() < 1e-8
        ),
    }

    print("\nVERIFICATION CHECKS")
    print("=" * 75)

    for name, passed in checks.items():

        print(
            f"{name}: "
            f"{'PASSED' if passed else 'FAILED'}"
        )

    print(
        "\nMaximum FVM relative error:",
        fvm["relative_error"].max(),
    )

    print(
        "Maximum FVM mass balance error:",
        fvm["mass_balance_error"].max(),
    )

    report = {
        "laboratory_records": int(len(df)),
        "recovery_curves": int(
            len(interpolation_checks)
        ),
        "interpolated_records": int(
            len(interpolated)
        ),
        "productivity_scenarios": int(
            len(results)
        ),
        "fvm_crosschecks": int(len(fvm)),
        "checks": checks,
        "all_checks_passed": bool(
            all(checks.values())
        ),
        "model_type": (
            "Quasi-steady radial flow driven by "
            "laboratory-informed permeability ratios."
        ),
        "reservoir_reference_permeability_mD": (
            solver.K0 / MD_TO_M2
        ),
        "limitations": [
            "One carbonate laboratory sample.",
            "Three recovery times per pressure and history.",
            "Interpolation is not predictive validation.",
            "No extrapolation outside measured recovery times.",
            "Loading reference is not a recovery measurement.",
            "Laboratory pressure is not reservoir pore pressure.",
            "Fixed reservoir permeability and geometry.",
            "No transient pressure diffusion.",
            "No coupled hydro-mechanical feedback.",
            "No field-scale validation.",
        ],
    }

    (OUTPUT / "history_integration_report.json").write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    generate_figures(
        df,
        results,
        measured,
        comparison,
    )

    print("\nFIGURES GENERATED: 4")
    print("OUTPUT:", OUTPUT)
    print("FIGURES:", FIGURES)

    print("=" * 75)

    if all(checks.values()):

        print(
            "PHASE 06 COMPLETED: "
            "ALL CHECKS PASSED"
        )

    else:

        print(
            "PHASE 06 COMPLETED: "
            "REVIEW FAILED CHECKS"
        )

    print("=" * 75)


if __name__ == "__main__":
    main()
