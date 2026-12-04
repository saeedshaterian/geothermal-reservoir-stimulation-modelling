
from pathlib import Path
from itertools import product
import importlib.util
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ==========================================================
# CONFIGURATION
# ==========================================================

PROJECT = Path(__file__).resolve().parents[1]

OUTPUT = PROJECT / "outputs/phase07"
FIGURES = PROJECT / "figures/phase07"

OUTPUT.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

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

RHO = 1000.0
CP = 4180.0

PRODUCTION_TEMPERATURES = [80, 120, 160]
INJECTION_TEMPERATURES = [40, 60]

PUMP_EFFICIENCIES = [0.60, 0.75, 0.85]
CAPACITY_FACTORS = [0.80, 0.90, 0.95]

RADII = [0.2, 1.0, 5.0, 20.0]

STIMULATION_RATIOS = [2.0, 5.0, 10.0]

HOURS_PER_YEAR = 8760

REFERENCE_TPROD = 120
REFERENCE_TINJ = 40
REFERENCE_EFFICIENCY = 0.75
REFERENCE_CF = 0.90


# ==========================================================
# THERMAL PERFORMANCE
# ==========================================================

def thermal_performance(
    flow_m3_day,
    production_temperature,
    injection_temperature,
    pump_efficiency,
    capacity_factor,
    pumping_pressure_pa,
):

    if flow_m3_day <= 0:
        raise ValueError("Flow must be positive.")

    if production_temperature <= injection_temperature:
        raise ValueError("Invalid temperature difference.")

    if not 0 < pump_efficiency <= 1:
        raise ValueError("Invalid pump efficiency.")

    if not 0 < capacity_factor <= 1:
        raise ValueError("Invalid capacity factor.")

    if pumping_pressure_pa < 0:
        raise ValueError("Negative pumping pressure.")

    q = flow_m3_day / 86400.0

    mass_flow = RHO * q

    delta_t = (
        production_temperature
        - injection_temperature
    )

    thermal_kw = (
        mass_flow * CP * delta_t / 1000.0
    )

    pump_kw = (
        q * pumping_pressure_pa
        / pump_efficiency
        / 1000.0
    )

    operating_hours = (
        HOURS_PER_YEAR * capacity_factor
    )

    annual_heat_mwh = (
        thermal_kw * operating_hours / 1000.0
    )

    annual_electricity_mwh = (
        pump_kw * operating_hours / 1000.0
    )

    heat_to_pump_ratio = (
        thermal_kw / pump_kw
        if pump_kw > 0
        else np.nan
    )

    return {
        "mass_flow_kg_s": mass_flow,
        "delta_temperature_K": delta_t,
        "thermal_power_kW": thermal_kw,
        "pump_power_kW": pump_kw,
        "annual_heat_MWh": annual_heat_mwh,
        "annual_pump_electricity_MWh": (
            annual_electricity_mwh
        ),
        "heat_to_pump_power_ratio": (
            heat_to_pump_ratio
        ),
    }


# ==========================================================
# HYDRAULIC SCENARIOS
# ==========================================================

def prepare_hydraulic_scenarios():

    measured = pd.read_csv(
        PROJECT
        / "outputs/phase06"
        / "measured_stage_productivity.csv"
    )

    baseline = solver.solve_radial_fvm(
        160,
        solver.K0,
        1.0,
        "log_integrated",
    )["q_well_m3_s"] * 86400.0

    records = []

    for row in measured.itertuples(index=False):

        records.append({
            "scenario": row.stage,
            "scenario_type": "laboratory_informed",
            "measurement_pressure_psi": (
                row.measurement_pressure_psi
            ),
            "rest_time_hr": row.rest_time_hr,
            "altered_radius_m": (
                row.altered_radius_m
            ),
            "k_ratio": row.k_ratio,
            "productivity_ratio": (
                row.productivity_ratio
            ),
            "flow_rate_m3_day": (
                baseline * row.productivity_ratio
            ),
        })

    for ratio, radius in product(
        STIMULATION_RATIOS,
        RADII,
    ):

        solution = solver.solve_radial_fvm(
            160,
            solver.K0 * ratio,
            radius,
            "log_integrated",
        )

        flow = (
            solution["q_well_m3_s"]
            * 86400.0
        )

        records.append({
            "scenario": (
                f"hypothetical_stimulation_{ratio:g}x"
            ),
            "scenario_type": "hypothetical",
            "measurement_pressure_psi": np.nan,
            "rest_time_hr": np.nan,
            "altered_radius_m": radius,
            "k_ratio": ratio,
            "productivity_ratio": flow / baseline,
            "flow_rate_m3_day": flow,
        })

    return pd.DataFrame(records), baseline


# ==========================================================
# THERMAL SENSITIVITY
# ==========================================================

def run_thermal_sensitivity(hydraulic):

    records = []

    conditions = list(product(
        PRODUCTION_TEMPERATURES,
        INJECTION_TEMPERATURES,
        PUMP_EFFICIENCIES,
        CAPACITY_FACTORS,
    ))

    for row in hydraulic.to_dict("records"):

        for tprod, tinj, efficiency, cf in conditions:

            if tprod <= tinj:
                continue

            result = thermal_performance(
                row["flow_rate_m3_day"],
                tprod,
                tinj,
                efficiency,
                cf,
                solver.DP,
            )

            records.append({
                **row,
                "production_temperature_C": tprod,
                "injection_temperature_C": tinj,
                "pump_efficiency": efficiency,
                "capacity_factor": cf,
                "assumed_pumping_pressure_Pa": (
                    solver.DP
                ),
                **result,
            })

    return pd.DataFrame(records)


# ==========================================================
# REFERENCE CONDITIONS
# ==========================================================

def select_reference_conditions(results):

    mask = (
        (results["production_temperature_C"]
         == REFERENCE_TPROD)
        & (results["injection_temperature_C"]
           == REFERENCE_TINJ)
        & np.isclose(
            results["pump_efficiency"],
            REFERENCE_EFFICIENCY,
        )
        & np.isclose(
            results["capacity_factor"],
            REFERENCE_CF,
        )
    )

    return results.loc[mask].copy()


# ==========================================================
# RECOVERY THERMAL RESPONSE
# ==========================================================

def calculate_recovery_response():

    history = pd.read_csv(
        PROJECT
        / "outputs/phase06"
        / "history_productivity_results.csv"
    )

    history = history.loc[
        history["method"] == "pchip"
    ].copy()

    q = history["flow_rate_m3_day"] / 86400.0

    history["thermal_power_kW"] = (
        RHO * q * CP
        * (REFERENCE_TPROD - REFERENCE_TINJ)
        / 1000.0
    )

    history["pump_power_kW"] = (
        q * solver.DP
        / REFERENCE_EFFICIENCY
        / 1000.0
    )

    return history


# ==========================================================
# VERIFICATION TESTS
# ==========================================================

def run_verification(results, reference, baseline):

    base = thermal_performance(
        baseline,
        120,
        40,
        0.75,
        0.90,
        solver.DP,
    )

    double_flow = thermal_performance(
        baseline * 2,
        120,
        40,
        0.75,
        0.90,
        solver.DP,
    )

    double_temperature = thermal_performance(
        baseline,
        200,
        40,
        0.75,
        0.90,
        solver.DP,
    )

    better_pump = thermal_performance(
        baseline,
        120,
        40,
        0.85,
        0.90,
        solver.DP,
    )

    lower_cf = thermal_performance(
        baseline,
        120,
        40,
        0.75,
        0.80,
        solver.DP,
    )

    expected_annual_heat = (
        results["thermal_power_kW"]
        * HOURS_PER_YEAR
        * results["capacity_factor"]
        / 1000.0
    )

    expected_pump_energy = (
        results["pump_power_kW"]
        * HOURS_PER_YEAR
        * results["capacity_factor"]
        / 1000.0
    )

    expected_ratio = (
        RHO * CP
        * results["delta_temperature_K"]
        * results["pump_efficiency"]
        / solver.DP
    )

    thermal_ratio = (
        reference["thermal_power_kW"]
        / base["thermal_power_kW"]
    )

    checks = {
        "positive_thermal_power": bool(
            (results["thermal_power_kW"] > 0).all()
        ),
        "positive_pump_power": bool(
            (results["pump_power_kW"] > 0).all()
        ),
        "finite_energy_results": bool(
            np.isfinite(
                results[
                    [
                        "thermal_power_kW",
                        "pump_power_kW",
                        "annual_heat_MWh",
                        "annual_pump_electricity_MWh",
                    ]
                ].to_numpy()
            ).all()
        ),
        "linear_flow_scaling": bool(
            np.isclose(
                double_flow["thermal_power_kW"],
                2 * base["thermal_power_kW"],
            )
        ),
        "linear_temperature_scaling": bool(
            np.isclose(
                double_temperature["thermal_power_kW"],
                2 * base["thermal_power_kW"],
            )
        ),
        "pump_efficiency_response": bool(
            better_pump["pump_power_kW"]
            < base["pump_power_kW"]
        ),
        "capacity_factor_response": bool(
            lower_cf["annual_heat_MWh"]
            < base["annual_heat_MWh"]
        ),
        "annual_heat_energy_balance": bool(
            np.allclose(
                results["annual_heat_MWh"],
                expected_annual_heat,
            )
        ),
        "annual_pump_energy_balance": bool(
            np.allclose(
                results["annual_pump_electricity_MWh"],
                expected_pump_energy,
            )
        ),
        "heat_to_pump_ratio_identity": bool(
            np.allclose(
                results["heat_to_pump_power_ratio"],
                expected_ratio,
            )
        ),
        "hydraulic_thermal_consistency": bool(
            np.allclose(
                thermal_ratio,
                reference["productivity_ratio"],
            )
        ),
    }

    return checks, base


# ==========================================================
# SCIENTIFIC FIGURES
# ==========================================================

def generate_figures(reference, recovery, baseline):

    # Figure 1: Reference thermal scenarios

    measured = reference.loc[
        (reference["altered_radius_m"] == 1.0)
        & (reference["measurement_pressure_psi"] == 5700)
    ].copy()

    def readable_label(row):

        scenario = str(row["scenario"])
        hours = float(row["rest_time_hr"])

        if scenario.startswith("initial_loading"):
            return "Initial reference"

        match = re.search(r"(5000|7000)", scenario)

        if match is None:
            return scenario.replace("_", " ")

        pressure = match.group(1)

        if scenario.startswith("rest_after"):
            return f"{pressure} psi: rest {hours:g} h"

        return f"{pressure} psi: loading"

    import re

    measured["label"] = measured.apply(
        readable_label,
        axis=1,
    )

    hypothetical = reference.loc[
        (reference["altered_radius_m"] == 1.0)
        & (reference["scenario_type"] == "hypothetical")
    ].copy()

    hypothetical["label"] = (
        hypothetical["k_ratio"].map(
            lambda ratio: f"Hypothetical stimulation x{ratio:g}"
        )
    )

    selected = pd.concat(
        [measured, hypothetical],
        ignore_index=True,
    )

    fig, ax = plt.subplots(figsize=(12, 7))

    colors = [
        "#E69F00" if scenario == "hypothetical"
        else "#0072B2"
        for scenario in selected["scenario_type"]
    ]

    bars = ax.barh(
        selected["label"],
        selected["thermal_power_kW"],
        color=colors,
        alpha=0.85,
    )

    ax.bar_label(
        bars,
        fmt="%.1f",
        padding=4,
        fontsize=8,
    )

    ax.invert_yaxis()

    ax.set_xlim(
        0,
        selected["thermal_power_kW"].max() * 1.18,
    )

    ax.set_xlabel("Thermal power (kW)")
    ax.set_title(
        "Reference geothermal thermal scenarios"
    )

    ax.grid(axis="x", alpha=0.25)

    fig.text(
        0.5,
        0.015,
        "Blue: laboratory-informed; orange: hypothetical. "
        "Altered radius: 1 m; laboratory reference: 5700 psi.\n"
        "Production/injection temperatures: 120/40 °C. "
        "Conceptual steady-state thermal output.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.075, 1, 1))

    fig.savefig(
        FIGURES / "01_reference_thermal_power.png",
        dpi=300,
    )

    plt.close(fig)

    # Figure 2: Recovery thermal response

    fig, axes = plt.subplots(
        1, 2,
        figsize=(13, 5),
        sharey=True,
    )

    for ax, history in zip(axes, [5000, 7000]):

        for radius in RADII:

            group = recovery.loc[
                (recovery["history_psi"] == history)
                & (recovery["altered_radius_m"] == radius)
            ]

            envelope = group.groupby(
                "rest_time_hr"
            )["thermal_power_kW"].agg(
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

        ax.set_title(f"{history} psi history")
        ax.set_xlabel("Recorded rest time (h)")
        ax.grid(alpha=0.25)

    axes[0].set_ylabel("Thermal power (kW)")

    fig.suptitle(
        "Laboratory-informed thermal recovery response"
    )

    handles, labels = axes[1].get_legend_handles_labels()

    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.92),
        ncol=4,
        fontsize=9,
        frameon=False,
    )

    fig.text(
        0.5,
        0.015,
        "Lines: mean; shading: minimum-maximum across "
        "laboratory measurement pressures. "
        "Not confidence intervals.\n"
        "Fixed temperatures; no thermal breakthrough "
        "or reservoir heat depletion model.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.075, 1, 0.85))

    fig.savefig(
        FIGURES / "02_thermal_recovery_response.png",
        dpi=300,
    )

    plt.close(fig)

    # Figure 3: Temperature sensitivity

    fig, ax = plt.subplots(figsize=(9, 6))

    temperatures = np.linspace(70, 180, 111)

    for tinj in INJECTION_TEMPERATURES:

        thermal_kw = (
            RHO
            * baseline / 86400.0
            * CP
            * (temperatures - tinj)
            / 1000.0
        )

        ax.plot(
            temperatures,
            thermal_kw,
            label=f"Injection {tinj} °C",
        )

    ax.set_xlabel("Production temperature (°C)")
    ax.set_ylabel("Thermal power (kW)")
    ax.set_title(
        "Temperature sensitivity at reference flow"
    )

    ax.grid(alpha=0.25)
    ax.legend()

    fig.text(
        0.5,
        0.015,
        f"Fixed reference flow: {baseline:.2f} m³/day. "
        "Constant fluid density and heat capacity.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.055, 1, 1))

    fig.savefig(
        FIGURES / "03_temperature_sensitivity.png",
        dpi=300,
    )

    plt.close(fig)

    # Figure 4: Stimulation and thermal output

    fig, ax = plt.subplots(figsize=(9, 6))

    for radius in RADII:

        group = reference.loc[
            (reference["scenario_type"] == "hypothetical")
            & (reference["altered_radius_m"] == radius)
        ].sort_values("k_ratio")

        ax.plot(
            group["k_ratio"],
            group["thermal_power_kW"],
            marker="o",
            label=f"Radius {radius:g} m",
        )

    ax.set_xlabel("Permeability enhancement factor")
    ax.set_ylabel("Thermal power (kW)")
    ax.set_title(
        "Hypothetical stimulation: thermal response"
    )

    ax.grid(alpha=0.25)
    ax.legend()

    fig.text(
        0.5,
        0.015,
        "Assumed permeability enhancement, not measured "
        "stimulation performance.\n"
        "Fixed production/injection temperatures: 120/40 °C.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.075, 1, 1))

    fig.savefig(
        FIGURES / "04_stimulation_thermal_response.png",
        dpi=300,
    )

    plt.close(fig)


# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 75)
    print("GEOTHERMAL RESERVOIR STIMULATION MODELLING")
    print("PHASE 07: GEOTHERMAL THERMAL PERFORMANCE")
    print("=" * 75)

    hydraulic, baseline = prepare_hydraulic_scenarios()

    results = run_thermal_sensitivity(hydraulic)

    reference = select_reference_conditions(results)

    recovery = calculate_recovery_response()

    checks, base = run_verification(
        results,
        reference,
        baseline,
    )

    checks["expected_hydraulic_scenarios"] = (
        len(hydraulic) == 300
    )

    checks["expected_thermal_scenarios"] = (
        len(results) == 16200
    )

    checks["expected_reference_scenarios"] = (
        len(reference) == 300
    )

    hydraulic.to_csv(
        OUTPUT / "hydraulic_scenarios.csv",
        index=False,
    )

    results.to_csv(
        OUTPUT / "thermal_sensitivity_results.csv",
        index=False,
    )

    reference.to_csv(
        OUTPUT / "reference_thermal_performance.csv",
        index=False,
    )

    recovery.to_csv(
        OUTPUT / "thermal_recovery_response.csv",
        index=False,
    )

    print("\nREFERENCE CONDITIONS")
    print("=" * 75)

    print("Baseline flow (m3/day):", baseline)
    print("Production temperature (C):", REFERENCE_TPROD)
    print("Injection temperature (C):", REFERENCE_TINJ)
    print("Pump efficiency:", REFERENCE_EFFICIENCY)
    print("Capacity factor:", REFERENCE_CF)
    print("Assumed pumping pressure (Pa):", solver.DP)

    print("\nBASELINE THERMAL PERFORMANCE")
    print("=" * 75)

    for key, value in base.items():
        print(f"{key}: {value:.8f}")

    print("\nREFERENCE SCENARIO SUMMARY")
    print("=" * 75)

    selected = reference.loc[
        (reference["altered_radius_m"] == 1.0)
        & (
            (reference["measurement_pressure_psi"] == 5700)
            | (reference["scenario_type"] == "hypothetical")
        )
    ]

    columns = [
        "scenario",
        "rest_time_hr",
        "flow_rate_m3_day",
        "thermal_power_kW",
        "pump_power_kW",
        "annual_heat_MWh",
        "annual_pump_electricity_MWh",
    ]

    print(
        selected[columns]
        .round(5)
        .to_string(index=False)
    )

    print("\nTHERMAL SENSITIVITY STATISTICS")
    print("=" * 75)

    print(
        results[
            [
                "thermal_power_kW",
                "pump_power_kW",
                "annual_heat_MWh",
                "annual_pump_electricity_MWh",
                "heat_to_pump_power_ratio",
            ]
        ].describe().to_string()
    )

    print("\nVERIFICATION CHECKS")
    print("=" * 75)

    for name, passed in checks.items():

        status = "PASSED" if passed else "FAILED"

        print(f"{name}: {status}")

    report = {
        "hydraulic_scenarios": int(len(hydraulic)),
        "thermal_scenarios": int(len(results)),
        "reference_scenarios": int(len(reference)),
        "thermal_recovery_records": int(len(recovery)),
        "checks": checks,
        "all_checks_passed": bool(all(checks.values())),
        "baseline_thermal_performance": base,
        "assumptions": {
            "fluid_density_kg_m3": RHO,
            "specific_heat_J_kg_K": CP,
            "production_temperatures_C": (
                PRODUCTION_TEMPERATURES
            ),
            "injection_temperatures_C": (
                INJECTION_TEMPERATURES
            ),
            "pump_efficiencies": PUMP_EFFICIENCIES,
            "capacity_factors": CAPACITY_FACTORS,
            "pumping_pressure_proxy_Pa": solver.DP,
        },
        "limitations": [
            "Conceptual steady-state thermal assessment.",
            "Constant fluid density and heat capacity.",
            "Fixed production and injection temperatures.",
            "No thermal breakthrough modelling.",
            "No reservoir heat depletion modelling.",
            "Pumping pressure approximated by model drawdown.",
            "No injection well or surface pressure losses.",
            "No temperature-dependent hydraulic properties.",
            "Annualized snapshots are not production forecasts.",
            "No independent geothermal field validation.",
        ],
    }

    (OUTPUT / "thermal_performance_report.json").write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    generate_figures(
        reference,
        recovery,
        baseline,
    )

    print("\nHYDRAULIC SCENARIOS:", len(hydraulic))
    print("THERMAL SCENARIOS:", len(results))
    print("REFERENCE SCENARIOS:", len(reference))
    print("THERMAL RECOVERY RECORDS:", len(recovery))
    print("FIGURES GENERATED: 4")

    print("\nOUTPUT:", OUTPUT)
    print("FIGURES:", FIGURES)

    print("=" * 75)

    if all(checks.values()):
        print("PHASE 07 COMPLETED: ALL CHECKS PASSED")
    else:
        print("PHASE 07 COMPLETED: REVIEW FAILED CHECKS")

    print("=" * 75)


if __name__ == "__main__":
    main()
