from pathlib import Path
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ==========================================================
# PROJECT CONFIGURATION
# ==========================================================

PROJECT = Path(__file__).resolve().parents[1]

DATA = (
    PROJECT
    / "data/public/permeability_observations.csv"
)

PROVENANCE = (
    PROJECT
    / "data/public/data_provenance.json"
)

OUTPUT = PROJECT / "outputs/phase03"
FIGURES = PROJECT / "figures/phase03"

OUTPUT.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

MD_TO_M2 = 9.869233e-16

KEYS = [
    "sample",
    "stage",
    "pressure_psi",
    "rest_time_hr",
]

PARAMETERS = {
    "well_radius_m": 0.1,
    "reservoir_radius_m": 500.0,
    "reservoir_thickness_m": 50.0,
    "viscosity_Pa_s": 0.0003,
    "drawdown_Pa": 5.0e6,
    "reference_measurement_pressure_psi": 5700,
}

SCENARIO_RADII = np.geomspace(
    0.2, 20.0, 100
)

REFERENCE_ALTERED_RADIUS = 1.0


# ==========================================================
# DATA RECONCILIATION
# ==========================================================

def reconcile_permeability():

    import hashlib

    print("\nLOCAL PERMEABILITY DATA VERIFICATION")
    print("=" * 75)

    if not DATA.is_file():
        raise FileNotFoundError(DATA)

    if not PROVENANCE.is_file():
        raise FileNotFoundError(PROVENANCE)

    metadata = json.loads(
        PROVENANCE.read_text(encoding="utf-8")
    )

    actual_hash = hashlib.sha256(
        DATA.read_bytes()
    ).hexdigest()

    if actual_hash != metadata["dataset_sha256"]:
        raise ValueError(
            "Dataset SHA-256 verification failed."
        )

    clean = pd.read_csv(DATA)

    clean = clean[
        KEYS + ["permeability_mD"]
    ].copy()

    expected_pressures = {
        800, 1500, 2200, 2900,
        3600, 4300, 5000, 5700,
    }

    expected_groups = {
        ("initial_loading", 0),
        ("5000psi_loading", 0),
        ("rest_after_5000psi", 26),
        ("rest_after_5000psi", 294),
        ("rest_after_5000psi", 381),
        ("7000psi_loading", 0),
        ("rest_after_7000psi", 96),
        ("rest_after_7000psi", 197),
        ("rest_after_7000psi", 730),
    }

    actual_groups = set(
        clean[
            ["stage", "rest_time_hr"]
        ].itertuples(index=False, name=None)
    )

    checks = {
        "record_count": len(clean) == 72,

        "unique_keys": (
            not clean.duplicated(KEYS).any()
        ),

        "no_missing_values": (
            not clean.isna().any().any()
        ),

        "finite_permeability": (
            np.isfinite(
                clean["permeability_mD"]
            ).all()
        ),

        "positive_permeability": (
            (clean["permeability_mD"] > 0).all()
        ),

        "expected_sample": (
            set(clean["sample"]) == {"B9"}
        ),

        "expected_measurement_pressures": (
            set(clean["pressure_psi"])
            == expected_pressures
        ),

        "expected_stage_time_groups": (
            actual_groups == expected_groups
        ),

        "complete_experimental_grid": (
            clean.groupby(
                ["stage", "rest_time_hr"]
            )["pressure_psi"].nunique().eq(8).all()
        ),

        "sha256_verified": True,
    }

    checks = {
        name: bool(passed)
        for name, passed in checks.items()
    }

    for name, passed in checks.items():
        print(
            f"{name}: "
            f"{'PASSED' if passed else 'FAILED'}"
        )

    if not all(checks.values()):
        raise ValueError(
            "Local permeability verification failed."
        )

    clean["permeability_m2"] = (
        clean["permeability_mD"] * MD_TO_M2
    )

    processed = PROJECT / "data/processed"

    processed.mkdir(
        parents=True,
        exist_ok=True,
    )

    clean.to_csv(
        processed / "reconciled_permeability.csv",
        index=False,
    )

    report = {
        "verification_type": (
            "Local dataset integrity verification"
        ),

        "dataset_sha256": actual_hash,

        "records": len(clean),

        "checks": checks,

        "all_checks_passed": all(checks.values()),

        "historical_reconciliation": (
            "Historical reconciliation was completed during dataset preparation; the private archive is not required for public execution."
        ),

        "source_repository_required": False,

        "redistribution_permission": (
            metadata["redistribution_permission"]
        ),
    }

    (
        OUTPUT / "local_data_verification.json"
    ).write_text(
        json.dumps(
            report,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("\nLOCAL DATA VERIFICATION: PASSED")

    return clean



# ==========================================================
# ANALYTICAL RADIAL FLOW MODEL
# ==========================================================

def hawkins_skin(
    k_reservoir_mD,
    k_altered_mD,
    altered_radius_m,
    well_radius_m,
):

    if min(
        k_reservoir_mD,
        k_altered_mD,
        well_radius_m,
    ) <= 0:

        raise ValueError(
            "Invalid permeability or radius."
        )

    if altered_radius_m < well_radius_m:

        raise ValueError(
            "Altered radius below well radius."
        )

    return (
        k_reservoir_mD / k_altered_mD - 1.0
    ) * np.log(
        altered_radius_m / well_radius_m
    )


def radial_flow_rate(
    k_reservoir_mD,
    k_altered_mD,
    altered_radius_m,
):

    rw = PARAMETERS["well_radius_m"]
    re = PARAMETERS["reservoir_radius_m"]
    h = PARAMETERS["reservoir_thickness_m"]
    mu = PARAMETERS["viscosity_Pa_s"]
    dp = PARAMETERS["drawdown_Pa"]

    if not rw <= altered_radius_m <= re:
        raise ValueError(
            "Invalid altered-zone radius."
        )

    k = k_reservoir_mD * MD_TO_M2

    skin = hawkins_skin(
        k_reservoir_mD,
        k_altered_mD,
        altered_radius_m,
        rw,
    )

    denominator = np.log(re / rw) + skin

    if denominator <= 0:
        raise ValueError(
            "Nonpositive flow resistance."
        )

    q = (
        2.0 * np.pi * k * h * dp
        / (mu * denominator)
    )

    return float(q), float(skin)


# ==========================================================
# INDEPENDENT TWO-ZONE RESISTANCE FORMULATION
# ==========================================================

def resistance_flow_rate(
    k_reservoir_mD,
    k_altered_mD,
    altered_radius_m,
):

    rw = PARAMETERS["well_radius_m"]
    re = PARAMETERS["reservoir_radius_m"]
    h = PARAMETERS["reservoir_thickness_m"]
    mu = PARAMETERS["viscosity_Pa_s"]
    dp = PARAMETERS["drawdown_Pa"]

    k = k_reservoir_mD * MD_TO_M2
    ks = k_altered_mD * MD_TO_M2

    resistance_inner = (
        np.log(altered_radius_m / rw) / ks
    )

    resistance_outer = (
        np.log(re / altered_radius_m) / k
    )

    return (
        2.0 * np.pi * h * dp
        / (
            mu
            * (resistance_inner + resistance_outer)
        )
    )


# ==========================================================
# ANALYTICAL VERIFICATION
# ==========================================================

def verify_analytical_model(k0):

    print("\nANALYTICAL MODEL VERIFICATION")
    print("=" * 75)

    q0, skin0 = radial_flow_rate(
        k0, k0, 1.0
    )

    assert np.isclose(skin0, 0.0)

    q_damage, s_damage = radial_flow_rate(
        k0, 0.5 * k0, 1.0
    )

    assert s_damage > 0
    assert q_damage < q0

    q_stim, s_stim = radial_flow_rate(
        k0, 5.0 * k0, 1.0
    )

    assert s_stim < 0
    assert q_stim > q0

    q_zero_zone, s_zero_zone = radial_flow_rate(
        k0,
        0.1 * k0,
        PARAMETERS["well_radius_m"],
    )

    assert np.isclose(s_zero_zone, 0.0)

    assert np.isclose(
        q_zero_zone, q0, rtol=1e-12
    )

    errors = []

    for ratio in [0.2, 0.5, 1, 2, 5, 10]:

        for radius in [
            0.1, 0.2, 1, 5, 20, 500
        ]:

            q1, _ = radial_flow_rate(
                k0, ratio * k0, radius
            )

            q2 = resistance_flow_rate(
                k0, ratio * k0, radius
            )

            relative_error = abs(
                q1 - q2
            ) / abs(q2)

            errors.append(relative_error)

    max_error = max(errors)

    assert max_error < 1e-12

    print("Zero skin test: PASSED")
    print("Formation damage test: PASSED")
    print("Stimulation test: PASSED")
    print("Zero altered-zone thickness: PASSED")
    print("Two-zone resistance benchmark: PASSED")
    print("Benchmark combinations:", len(errors))
    print("Maximum relative error:", max_error)

    result = {
        "verification_status": "PASSED",
        "benchmark_combinations": len(errors),
        "maximum_relative_error": float(max_error),
        "note": (
            "Analytical consistency verification; "
            "not independent experimental validation."
        ),
    }

    (OUTPUT / "analytical_verification.json").write_text(
        json.dumps(result, indent=4),
        encoding="utf-8",
    )


# ==========================================================
# EXPERIMENTALLY INFORMED SCENARIOS
# ==========================================================

def create_scenarios(df):

    reference_pressure = PARAMETERS[
        "reference_measurement_pressure_psi"
    ]

    selected = df.loc[
        np.isclose(
            df["pressure_psi"],
            reference_pressure,
        )
    ].copy()

    baseline = selected.loc[
        selected["stage"] == "initial_loading",
        "permeability_mD",
    ]

    if len(baseline) != 1:
        raise ValueError(
            "Invalid reference permeability."
        )

    k0 = float(baseline.iloc[0])

    scenarios = []

    for row in selected.itertuples(index=False):

        scenarios.append({
            "scenario": (
                f"{row.stage}_{row.rest_time_hr}h"
            ),
            "stage": row.stage,
            "rest_time_hr": row.rest_time_hr,
            "k_altered_mD": row.permeability_mD,
            "k_ratio": row.permeability_mD / k0,
            "scenario_type": (
                "laboratory_informed"
            ),
        })

    for ratio in [2.0, 5.0, 10.0]:

        scenarios.append({
            "scenario": (
                f"hypothetical_stimulation_{ratio:g}x"
            ),
            "stage": "hypothetical_stimulation",
            "rest_time_hr": np.nan,
            "k_altered_mD": k0 * ratio,
            "k_ratio": ratio,
            "scenario_type": (
                "hypothetical_sensitivity"
            ),
        })

    return k0, pd.DataFrame(scenarios)


# ==========================================================
# SCENARIO EVALUATION
# ==========================================================

def evaluate_scenarios(
    k0,
    scenarios,
    radii,
):

    q0, _ = radial_flow_rate(
        k0, k0, REFERENCE_ALTERED_RADIUS
    )

    results = []

    for scenario in scenarios.to_dict(
        orient="records"
    ):

        for radius in radii:

            q, skin = radial_flow_rate(
                k0,
                scenario["k_altered_mD"],
                radius,
            )

            results.append({
                **scenario,
                "altered_radius_m": radius,
                "reservoir_k_mD": k0,
                "skin_factor": skin,
                "flow_rate_m3_s": q,
                "flow_rate_m3_day": q * 86400,
                "productivity_m3_day_MPa": (
                    q * 86400
                    / (
                        PARAMETERS["drawdown_Pa"]
                        / 1e6
                    )
                ),
                "productivity_ratio": q / q0,
                "productivity_change_pct": (
                    100.0 * (q / q0 - 1.0)
                ),
            })

    return pd.DataFrame(results)


# ==========================================================
# SCIENTIFIC FIGURES
# ==========================================================

def generate_figures(results, reference):

    plt.rcParams.update({
        "font.size": 11,
        "figure.dpi": 140,
        "axes.grid": True,
        "grid.alpha": 0.25,
    })

    # Figure 1: Skin factor sensitivity

    fig, ax = plt.subplots(figsize=(10, 6))

    chosen = [
        "initial_loading_0h",
        "5000psi_loading_0h",
        "7000psi_loading_0h",
        "rest_after_7000psi_730h",
        "hypothetical_stimulation_2x",
        "hypothetical_stimulation_5x",
        "hypothetical_stimulation_10x",
    ]

    for name in chosen:

        group = results.loc[
            results["scenario"] == name
        ]

        hypothetical = (
            name.startswith("hypothetical")
        )

        ax.plot(
            group["altered_radius_m"],
            group["skin_factor"],
            linestyle="--" if hypothetical else "-",
            label=name.replace("_", " "),
        )

    ax.axhline(
        0.0,
        color="black",
        linewidth=0.8,
    )

    ax.set_xscale("log")
    ax.set_xlabel("Altered-zone radius (m)")
    ax.set_ylabel("Skin factor (-)")
    ax.set_title(
        "Near-wellbore skin sensitivity"
    )

    ax.legend(fontsize=8)
    fig.tight_layout()

    fig.savefig(
        FIGURES / "01_skin_radius_sensitivity.png",
        dpi=300,
    )

    plt.close(fig)

    # Figure 2: Productivity sensitivity

    fig, ax = plt.subplots(figsize=(10, 6))

    for name in chosen:

        group = results.loc[
            results["scenario"] == name
        ]

        hypothetical = (
            name.startswith("hypothetical")
        )

        ax.plot(
            group["altered_radius_m"],
            group["productivity_ratio"],
            linestyle="--" if hypothetical else "-",
            label=name.replace("_", " "),
        )

    ax.axhline(
        1.0,
        color="black",
        linewidth=0.8,
    )

    ax.set_xscale("log")
    ax.set_xlabel("Altered-zone radius (m)")
    ax.set_ylabel("Relative well productivity")
    ax.set_title(
        "Productivity response to permeability alteration"
    )

    ax.legend(fontsize=8)
    fig.tight_layout()

    fig.savefig(
        FIGURES
        / "02_productivity_radius_sensitivity.png",
        dpi=300,
    )

    plt.close(fig)

    # Figure 3: Recovery-stage productivity

    fig, ax = plt.subplots(figsize=(9, 6))

    for pressure in [5000, 7000]:

        loading = reference.loc[
            reference["stage"]
            == f"{pressure}psi_loading"
        ]

        recovery = reference.loc[
            reference["stage"]
            == f"rest_after_{pressure}psi"
        ]

        series = pd.concat(
            [loading, recovery]
        ).sort_values("rest_time_hr")

        ax.plot(
            series["rest_time_hr"],
            series["productivity_ratio"],
            marker="o",
            label=f"{pressure} psi history",
        )

    ax.axhline(
        1.0,
        color="black",
        linestyle=":",
    )

    ax.set_xlabel(
        "Recorded rest time (h)"
    )

    ax.set_ylabel(
        "Relative well productivity"
    )

    ax.set_title(
        "Laboratory-informed productivity scenarios\n"
        "Loading reference at t=0; altered radius = 1 m"
    )

    ax.legend()
    fig.tight_layout()

    fig.savefig(
        FIGURES
        / "03_recovery_productivity_scenarios.png",
        dpi=300,
    )

    plt.close(fig)


# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 75)
    print("GEOTHERMAL RESERVOIR STIMULATION MODELLING")
    print("PHASE 03: ANALYTICAL RADIAL FLOW BENCHMARK")
    print("=" * 75)

    df = reconcile_permeability()

    k0, scenarios = create_scenarios(df)

    print("\nREFERENCE PERMEABILITY:", k0, "mD")

    verify_analytical_model(k0)

    results = evaluate_scenarios(
        k0,
        scenarios,
        SCENARIO_RADII,
    )

    reference = evaluate_scenarios(
        k0,
        scenarios,
        [REFERENCE_ALTERED_RADIUS],
    )

    scenarios.to_csv(
        OUTPUT / "scenario_definitions.csv",
        index=False,
    )

    results.to_csv(
        OUTPUT / "radial_flow_sensitivity.csv",
        index=False,
    )

    reference.to_csv(
        OUTPUT / "reference_radius_results.csv",
        index=False,
    )

    assumptions = {
        **PARAMETERS,
        "reference_altered_radius_m": (
            REFERENCE_ALTERED_RADIUS
        ),
        "reference_permeability_mD": k0,
        "flow_model": (
            "Steady-state, single-phase, "
            "incompressible radial Darcy flow."
        ),
        "experimental_scope": (
            "One carbonate sample B9."
        ),
        "data_limitations": (
            "Porosity, pore volume and compressibility "
            "excluded pending source-table reconciliation."
        ),
        "upscaling_limitation": (
            "Laboratory permeability ratios are used "
            "as illustrative altered-zone scenarios. "
            "Field-scale transfer is not validated."
        ),
        "stimulation_limitation": (
            "Permeability enhancement ratios are "
            "hypothetical, not measured stimulation results."
        ),
        "pressure_limitation": (
            "Laboratory hydrostatic measurement pressure "
            "is not equated with reservoir pore pressure "
            "or effective stress."
        ),
    }

    (OUTPUT / "model_assumptions.json").write_text(
        json.dumps(assumptions, indent=4),
        encoding="utf-8",
    )

    generate_figures(results, reference)

    print("\nREFERENCE SCENARIO RESULTS")
    print("=" * 75)

    columns = [
        "scenario",
        "k_altered_mD",
        "k_ratio",
        "skin_factor",
        "flow_rate_m3_day",
        "productivity_ratio",
        "productivity_change_pct",
    ]

    print(
        reference[columns]
        .round(6)
        .to_string(index=False)
    )

    print("\nSIMULATION SUMMARY")
    print("Scenarios:", len(scenarios))
    print("Radius levels:", len(SCENARIO_RADII))
    print("Sensitivity cases:", len(results))
    print("Figures generated: 3")

    print("\nOUTPUT:", OUTPUT)
    print("FIGURES:", FIGURES)

    print("\n" + "=" * 75)
    print("PHASE 03 COMPLETED")
    print("=" * 75)


if __name__ == "__main__":
    main()
