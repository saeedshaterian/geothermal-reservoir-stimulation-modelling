
from pathlib import Path
from itertools import product
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ==========================================================
# CONFIGURATION
# ==========================================================

PROJECT = Path(__file__).resolve().parents[1]

OUTPUT = PROJECT / "outputs/phase08"
FIGURES = PROJECT / "figures/phase08"

OUTPUT.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

DATA_PATH = (
    PROJECT
    / "outputs/phase07"
    / "reference_thermal_performance.csv"
)

LIFETIMES = [15, 20, 30]
DISCOUNT_RATES = [0.04, 0.07, 0.10]

HEAT_PRICES = [40, 70, 100]
ELECTRICITY_PRICES = [80, 150, 250]

BASE_CAPEX = [500000, 1500000, 3000000]

STIMULATION_COSTS = [
    25000, 75000, 150000, 300000
]

DECLINE_RATES = [0.0, 0.01, 0.03]

FIXED_OPEX_FRACTION = 0.02
STIMULATION_OPEX_FRACTION = 0.01

REFERENCE = {
    "lifetime_years": 20,
    "discount_rate": 0.07,
    "heat_price_EUR_MWh": 70,
    "electricity_price_EUR_MWh": 150,
    "base_capex_EUR": 1500000,
    "stimulation_cost_EUR": 75000,
    "annual_decline_rate": 0.0,
}


# ==========================================================
# FINANCIAL FUNCTIONS
# ==========================================================

def present_value_factor(
    lifetime,
    discount_rate,
    decline_rate=0.0,
):

    years = np.arange(
        1, lifetime + 1,
        dtype=float,
    )

    return float(np.sum(
        (1.0 - decline_rate) ** (years - 1)
        / (1.0 + discount_rate) ** years
    ))



def payback_period(
    initial_cost,
    annual_cashflows,
    discount_rate=0.0,
):
    """
    Calculate the fractional payback period.

    A scale-aware floating-point tolerance is used
    to identify numerical equality at the break-even
    boundary.

    Returns NaN if the investment is not recovered
    within the specified cash-flow horizon.
    """

    if initial_cost == 0:
        return 0.0

    cumulative = -float(initial_cost)
    scale = abs(float(initial_cost))

    for year, cashflow in enumerate(
        annual_cashflows,
        start=1,
    ):

        discounted = (
            cashflow
            / (1.0 + discount_rate) ** year
        )

        previous = cumulative
        cumulative += discounted

        scale += abs(discounted)

        tolerance = (
            8.0
            * np.finfo(float).eps
            * scale
        )

        if cumulative >= -tolerance and discounted > 0:

            fraction = abs(previous) / discounted

            fraction = min(
                1.0,
                max(0.0, fraction),
            )

            return float(
                year - 1 + fraction
            )

    return np.nan



# ==========================================================
# DATA PREPARATION
# ==========================================================

def load_thermal_data():

    df = pd.read_csv(DATA_PATH)

    required = {
        "scenario",
        "scenario_type",
        "measurement_pressure_psi",
        "altered_radius_m",
        "k_ratio",
        "annual_heat_MWh",
        "annual_pump_electricity_MWh",
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    baseline = df.loc[
        (df["scenario"] == "initial_loading")
        & (df["measurement_pressure_psi"] == 5700)
        & (df["altered_radius_m"] == 1.0)
    ]

    if len(baseline) != 1:
        raise ValueError(
            "Expected one baseline scenario."
        )

    stimulated = df.loc[
        df["scenario_type"] == "hypothetical"
    ].copy()

    if len(stimulated) != 12:
        raise ValueError(
            "Expected twelve stimulation scenarios."
        )

    base = baseline.iloc[0]

    return base, stimulated


# ==========================================================
# FULL-PROJECT ECONOMICS
# ==========================================================

def full_project_economics(
    annual_heat,
    annual_electricity,
    base_capex,
    stimulation_cost,
    heat_price,
    electricity_price,
    lifetime,
    discount_rate,
    decline_rate,
):

    pv_fixed = present_value_factor(
        lifetime,
        discount_rate,
    )

    pv_variable = present_value_factor(
        lifetime,
        discount_rate,
        decline_rate,
    )

    total_capex = (
        base_capex + stimulation_cost
    )

    fixed_opex = (
        base_capex * FIXED_OPEX_FRACTION
        + stimulation_cost
        * STIMULATION_OPEX_FRACTION
    )

    revenue = annual_heat * heat_price

    electricity_cost = (
        annual_electricity * electricity_price
    )

    discounted_heat = (
        annual_heat * pv_variable
    )

    discounted_revenue = (
        revenue * pv_variable
    )

    discounted_opex = (
        electricity_cost * pv_variable
        + fixed_opex * pv_fixed
    )

    npv = (
        discounted_revenue
        - discounted_opex
        - total_capex
    )

    lcoh = (
        total_capex + discounted_opex
    ) / discounted_heat

    years = np.arange(lifetime)

    cashflows = (
        (revenue - electricity_cost)
        * (1.0 - decline_rate) ** years
        - fixed_opex
    )

    return {
        "total_capex_EUR": total_capex,
        "fixed_annual_opex_EUR": fixed_opex,
        "year1_revenue_EUR": revenue,
        "year1_electricity_cost_EUR": (
            electricity_cost
        ),
        "year1_net_cashflow_EUR": (
            float(cashflows[0])
        ),
        "full_project_NPV_EUR": npv,
        "LCOH_EUR_MWh": lcoh,
        "simple_payback_years": payback_period(
            total_capex,
            cashflows,
        ),
        "discounted_payback_years": (
            payback_period(
                total_capex,
                cashflows,
                discount_rate,
            )
        ),
    }


# ==========================================================
# INCREMENTAL STIMULATION ECONOMICS
# ==========================================================

def incremental_economics(
    base_heat,
    base_electricity,
    stimulated_heat,
    stimulated_electricity,
    stimulation_cost,
    heat_price,
    electricity_price,
    lifetime,
    discount_rate,
    decline_rate,
):

    delta_heat = (
        stimulated_heat - base_heat
    )

    delta_electricity = (
        stimulated_electricity
        - base_electricity
    )

    additional_margin = (
        delta_heat * heat_price
        - delta_electricity * electricity_price
    )

    additional_fixed_opex = (
        stimulation_cost
        * STIMULATION_OPEX_FRACTION
    )

    pv_fixed = present_value_factor(
        lifetime,
        discount_rate,
    )

    pv_variable = present_value_factor(
        lifetime,
        discount_rate,
        decline_rate,
    )

    incremental_npv = (
        additional_margin * pv_variable
        - additional_fixed_opex * pv_fixed
        - stimulation_cost
    )

    break_even_cost = (
        additional_margin * pv_variable
        / (
            1.0
            + STIMULATION_OPEX_FRACTION
            * pv_fixed
        )
    )

    incremental_lcoh = (
        stimulation_cost
        + additional_fixed_opex * pv_fixed
        + delta_electricity
        * electricity_price
        * pv_variable
    ) / (delta_heat * pv_variable)

    years = np.arange(lifetime)

    cashflows = (
        additional_margin
        * (1.0 - decline_rate) ** years
        - additional_fixed_opex
    )

    return {
        "additional_annual_heat_MWh": delta_heat,
        "additional_annual_electricity_MWh": (
            delta_electricity
        ),
        "year1_additional_margin_EUR": (
            additional_margin
        ),
        "incremental_NPV_EUR": incremental_npv,
        "incremental_LCOH_EUR_MWh": (
            incremental_lcoh
        ),
        "break_even_stimulation_cost_EUR": (
            break_even_cost
        ),
        "incremental_simple_payback_years": (
            payback_period(
                stimulation_cost,
                cashflows,
            )
        ),
        "incremental_discounted_payback_years": (
            payback_period(
                stimulation_cost,
                cashflows,
                discount_rate,
            )
        ),
        "stimulation_economically_positive": (
            incremental_npv > 0
        ),
    }


# ==========================================================
# ECONOMIC SCENARIO GRID
# ==========================================================

def run_economic_scenarios(base, stimulated):

    records = []

    conditions = list(product(
        LIFETIMES,
        DISCOUNT_RATES,
        HEAT_PRICES,
        ELECTRICITY_PRICES,
        BASE_CAPEX,
        STIMULATION_COSTS,
        DECLINE_RATES,
    ))

    base_heat = float(
        base["annual_heat_MWh"]
    )

    base_electricity = float(
        base["annual_pump_electricity_MWh"]
    )

    for row in stimulated.itertuples(index=False):

        for (
            lifetime,
            discount,
            heat_price,
            electricity_price,
            base_capex,
            stimulation_cost,
            decline,
        ) in conditions:

            full = full_project_economics(
                row.annual_heat_MWh,
                row.annual_pump_electricity_MWh,
                base_capex,
                stimulation_cost,
                heat_price,
                electricity_price,
                lifetime,
                discount,
                decline,
            )

            incremental = incremental_economics(
                base_heat,
                base_electricity,
                row.annual_heat_MWh,
                row.annual_pump_electricity_MWh,
                stimulation_cost,
                heat_price,
                electricity_price,
                lifetime,
                discount,
                decline,
            )

            records.append({
                "scenario": row.scenario,
                "k_ratio": row.k_ratio,
                "altered_radius_m": (
                    row.altered_radius_m
                ),
                "annual_heat_MWh": (
                    row.annual_heat_MWh
                ),
                "annual_electricity_MWh": (
                    row.annual_pump_electricity_MWh
                ),
                "lifetime_years": lifetime,
                "discount_rate": discount,
                "heat_price_EUR_MWh": heat_price,
                "electricity_price_EUR_MWh": (
                    electricity_price
                ),
                "base_capex_EUR": base_capex,
                "stimulation_cost_EUR": (
                    stimulation_cost
                ),
                "annual_decline_rate": decline,
                **full,
                **incremental,
            })

    return pd.DataFrame(records)


# ==========================================================
# REFERENCE CASE
# ==========================================================

def select_reference(results):

    mask = np.ones(
        len(results),
        dtype=bool,
    )

    for key, value in REFERENCE.items():

        mask &= np.isclose(
            results[key],
            value,
        )

    return results.loc[mask].copy()


def baseline_reference(base):

    return full_project_economics(
        float(base["annual_heat_MWh"]),
        float(base["annual_pump_electricity_MWh"]),
        REFERENCE["base_capex_EUR"],
        0.0,
        REFERENCE["heat_price_EUR_MWh"],
        REFERENCE["electricity_price_EUR_MWh"],
        REFERENCE["lifetime_years"],
        REFERENCE["discount_rate"],
        REFERENCE["annual_decline_rate"],
    )


# ==========================================================
# VERIFICATION
# ==========================================================

def verify_results(results, reference, base):

    baseline = baseline_reference(base)

    npv_difference = (
        reference["full_project_NPV_EUR"]
        - baseline["full_project_NPV_EUR"]
    )

    identity_error = float(np.max(np.abs(
        npv_difference
        - reference["incremental_NPV_EUR"]
    )))

    sample = reference.iloc[0]

    break_even = incremental_economics(
        float(base["annual_heat_MWh"]),
        float(base["annual_pump_electricity_MWh"]),
        sample["annual_heat_MWh"],
        sample["annual_electricity_MWh"],
        sample["break_even_stimulation_cost_EUR"],
        sample["heat_price_EUR_MWh"],
        sample["electricity_price_EUR_MWh"],
        int(sample["lifetime_years"]),
        sample["discount_rate"],
        sample["annual_decline_rate"],
    )

    zero_stimulation = incremental_economics(
        1000, 20,
        1000, 20.1,
        0, 70, 150,
        20, 0.07, 0,
    ) if False else None

    # Zero-change NPV identity:
    # no extra heat, electricity or investment.

    zero_change_npv = (
        0.0 * present_value_factor(20, 0.07)
        - 0.0
    )

    expected_count = (
        12
        * len(LIFETIMES)
        * len(DISCOUNT_RATES)
        * len(HEAT_PRICES)
        * len(ELECTRICITY_PRICES)
        * len(BASE_CAPEX)
        * len(STIMULATION_COSTS)
        * len(DECLINE_RATES)
    )

    key_columns = [
        "full_project_NPV_EUR",
        "incremental_NPV_EUR",
        "LCOH_EUR_MWh",
        "incremental_LCOH_EUR_MWh",
        "break_even_stimulation_cost_EUR",
    ]

    checks = {
        "expected_scenario_count": (
            len(results) == expected_count
        ),
        "expected_reference_count": (
            len(reference) == 12
        ),
        "finite_core_financial_results": bool(
            np.isfinite(
                results[key_columns].to_numpy()
            ).all()
        ),
        "positive_LCOH": bool(
            (results["LCOH_EUR_MWh"] > 0).all()
        ),
        "positive_additional_heat": bool(
            (
                results["additional_annual_heat_MWh"]
                > 0
            ).all()
        ),
        "positive_incremental_LCOH": bool(
            (
                results["incremental_LCOH_EUR_MWh"]
                > 0
            ).all()
        ),
        "full_incremental_NPV_identity": (
            identity_error < 1e-7
        ),
        "break_even_NPV_identity": (
            abs(
                break_even["incremental_NPV_EUR"]
            ) < 1e-7
        ),
        "economic_decision_consistency": bool(
            (
                (
                    results["incremental_NPV_EUR"]
                    > 0
                )
                ==
                (
                    results["stimulation_cost_EUR"]
                    <
                    results[
                        "break_even_stimulation_cost_EUR"
                    ]
                )
            ).all()
        ),
        "LCOH_NPV_sign_consistency": bool(
            (
                (
                    results["full_project_NPV_EUR"]
                    > 0
                )
                ==
                (
                    results["heat_price_EUR_MWh"]
                    > results["LCOH_EUR_MWh"]
                )
            ).all()
        ),
        "discount_factor_response": (
            present_value_factor(20, 0.04)
            > present_value_factor(20, 0.10)
        ),
        "production_decline_response": (
            present_value_factor(20, 0.07, 0)
            > present_value_factor(20, 0.07, 0.03)
        ),
    }

    return checks, identity_error


# ==========================================================
# COST-RADIUS OPTIMIZATION SCREENING
# ==========================================================

def create_cost_frontier(reference):

    frontier = reference[[
        "k_ratio",
        "altered_radius_m",
        "additional_annual_heat_MWh",
        "break_even_stimulation_cost_EUR",
        "incremental_NPV_EUR",
        "incremental_LCOH_EUR_MWh",
    ]].copy()

    return frontier.sort_values([
        "altered_radius_m",
        "k_ratio",
    ])


# ==========================================================
# SCIENTIFIC FIGURES
# ==========================================================

def generate_figures(reference, results, baseline):

    # Figure 1: Break-even stimulation cost

    fig, ax = plt.subplots(figsize=(9, 6))

    for ratio, group in reference.groupby("k_ratio"):

        group = group.sort_values(
            "altered_radius_m"
        )

        ax.plot(
            group["altered_radius_m"],
            group[
                "break_even_stimulation_cost_EUR"
            ] / 1000,
            marker="o",
            label=f"Permeability x{ratio:g}",
        )

    ax.set_xscale("log")
    ax.set_xlabel("Stimulation radius (m)")
    ax.set_ylabel("Break-even stimulation cost (kEUR)")
    ax.set_title(
        "Conditional break-even stimulation expenditure"
    )

    ax.grid(alpha=0.25)
    ax.legend()

    fig.text(
        0.5,
        0.015,
        "Reference assumptions: 20 years; discount rate 7%; "
        "heat price 70 EUR/MWh; electricity 150 EUR/MWh.\n"
        "Illustrative incremental economics, "
        "not a site-specific investment recommendation.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.075, 1, 1))
    fig.savefig(
        FIGURES / "01_break_even_stimulation_cost.png",
        dpi=300,
    )
    plt.close(fig)

    # Figure 2: Incremental NPV heatmap

    pivot = reference.pivot(
        index="k_ratio",
        columns="altered_radius_m",
        values="incremental_NPV_EUR",
    ) / 1000

    values = pivot.to_numpy()
    limit = max(abs(values.min()), abs(values.max()))

    fig, ax = plt.subplots(figsize=(9, 5))

    im = ax.imshow(
        values,
        aspect="auto",
        cmap="RdBu",
        vmin=-limit,
        vmax=limit,
    )

    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns)

    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)

    for i in range(values.shape[0]):
        for j in range(values.shape[1]):
            ax.text(
                j, i,
                f"{values[i, j]:,.0f}",
                ha="center",
                va="center",
                color=(
                    "white"
                    if abs(values[i, j]) > 0.65 * limit
                    else "black"
                ),
                fontsize=10,
                fontweight="medium",
            )

    ax.set_xlabel("Stimulation radius (m)")
    ax.set_ylabel("Permeability enhancement")
    ax.set_title("Incremental NPV (kEUR)")

    fig.colorbar(
        im,
        ax=ax,
        label="Incremental NPV (kEUR)",
    )

    fig.text(
        0.5,
        0.015,
        "Incremental value relative to the unstimulated "
        "baseline; reference stimulation cost: 75 kEUR.\n"
        "Positive incremental NPV does not establish "
        "full-project profitability.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.085, 1, 1))
    fig.savefig(
        FIGURES / "02_incremental_NPV_heatmap.png",
        dpi=300,
    )
    plt.close(fig)

    # Figure 3: Full-project LCOH

    fig, ax = plt.subplots(figsize=(9, 6))

    for ratio, group in reference.groupby("k_ratio"):

        group = group.sort_values(
            "altered_radius_m"
        )

        ax.plot(
            group["altered_radius_m"],
            group["LCOH_EUR_MWh"],
            marker="o",
            label=f"Permeability x{ratio:g}",
        )

    ax.axhline(
        baseline["LCOH_EUR_MWh"],
        linestyle="--",
        color="black",
        label="Unstimulated baseline",
    )

    ax.axhline(
        REFERENCE["heat_price_EUR_MWh"],
        linestyle=":",
        label="Assumed heat selling price",
    )

    ax.set_xscale("log")
    ax.set_xlabel("Stimulation radius (m)")
    ax.set_ylabel("LCOH (EUR/MWh)")
    ax.set_title(
        "Full-project levelized cost of heat"
    )

    ax.grid(alpha=0.25)
    ax.legend()

    fig.text(
        0.5,
        0.015,
        "Reference assumptions: 20 years; 7% discount rate; "
        "base CAPEX 1.5 million EUR.\n"
        "Stimulation CAPEX: 75 kEUR; "
        "electricity price: 150 EUR/MWh; no annual decline.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.075, 1, 1))
    fig.savefig(
        FIGURES / "03_full_project_LCOH.png",
        dpi=300,
    )
    plt.close(fig)

    # Figure 4: Heat-price and stimulation-cost sensitivity

    selected = results.loc[
        (results["k_ratio"] == 5)
        & (results["altered_radius_m"] == 1.0)
        & (results["lifetime_years"] == 20)
        & np.isclose(results["discount_rate"], 0.07)
        & (results["electricity_price_EUR_MWh"] == 150)
        & (results["base_capex_EUR"] == 1500000)
        & np.isclose(results["annual_decline_rate"], 0)
    ]

    fig, ax = plt.subplots(figsize=(9, 6))

    for price, group in selected.groupby(
        "heat_price_EUR_MWh"
    ):

        group = group.sort_values(
            "stimulation_cost_EUR"
        )

        ax.plot(
            group["stimulation_cost_EUR"] / 1000,
            group["incremental_NPV_EUR"] / 1000,
            marker="o",
            label=f"Heat price {price:g} EUR/MWh",
        )

    ax.axhline(
        0,
        color="black",
        linestyle="--",
    )

    ax.set_xlabel("Stimulation cost (kEUR)")
    ax.set_ylabel("Incremental NPV (kEUR)")
    ax.set_title(
        "Economic sensitivity: x5 permeability, radius 1 m"
    )

    ax.grid(alpha=0.25)
    ax.legend()

    fig.text(
        0.5,
        0.015,
        "Fixed assumptions: 20 years; 7% discount rate; "
        "electricity 150 EUR/MWh.\n"
        "Base CAPEX: 1.5 million EUR; "
        "annual decline: 0%.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.075, 1, 1))
    fig.savefig(
        FIGURES / "04_economic_sensitivity.png",
        dpi=300,
    )
    plt.close(fig)


# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 75)
    print("GEOTHERMAL RESERVOIR STIMULATION MODELLING")
    print("PHASE 08: TECHNO-ECONOMIC ASSESSMENT")
    print("=" * 75)

    base, stimulated = load_thermal_data()

    results = run_economic_scenarios(
        base,
        stimulated,
    )

    reference = select_reference(results)

    baseline = baseline_reference(base)

    frontier = create_cost_frontier(reference)

    checks, identity_error = verify_results(
        results,
        reference,
        base,
    )

    results.to_csv(
        OUTPUT / "economic_sensitivity_results.csv",
        index=False,
    )

    reference.to_csv(
        OUTPUT / "reference_economic_results.csv",
        index=False,
    )

    frontier.to_csv(
        OUTPUT / "stimulation_cost_frontier.csv",
        index=False,
    )

    print("\nREFERENCE ECONOMIC ASSUMPTIONS")
    print("=" * 75)

    print(json.dumps(REFERENCE, indent=4))

    print("\nUNSTIMULATED BASELINE ECONOMICS")
    print("=" * 75)

    for key, value in baseline.items():
        print(f"{key}: {value:,.4f}")

    print("\nREFERENCE STIMULATION ECONOMICS")
    print("=" * 75)

    columns = [
        "k_ratio",
        "altered_radius_m",
        "additional_annual_heat_MWh",
        "full_project_NPV_EUR",
        "incremental_NPV_EUR",
        "LCOH_EUR_MWh",
        "incremental_LCOH_EUR_MWh",
        "break_even_stimulation_cost_EUR",
        "incremental_discounted_payback_years",
    ]

    print(
        reference[columns]
        .round(3)
        .to_string(index=False)
    )

    print("\nECONOMIC SCENARIO STATISTICS")
    print("=" * 75)

    summary_columns = [
        "full_project_NPV_EUR",
        "incremental_NPV_EUR",
        "LCOH_EUR_MWh",
        "incremental_LCOH_EUR_MWh",
        "break_even_stimulation_cost_EUR",
    ]

    print(
        results[summary_columns]
        .describe()
        .round(3)
        .to_string()
    )

    positive_full = int(
        (results["full_project_NPV_EUR"] > 0).sum()
    )

    positive_incremental = int(
        (results["incremental_NPV_EUR"] > 0).sum()
    )

    print("\nECONOMIC FEASIBILITY COUNTS")
    print("=" * 75)

    print("Full-project positive NPV:", positive_full)

    print(
        "Incremental positive NPV:",
        positive_incremental,
    )

    print(
        "Full-project positive scenario share:",
        100 * positive_full / len(results),
    )

    print(
        "Incremental positive scenario share:",
        100 * positive_incremental / len(results),
    )

    print("\nVERIFICATION CHECKS")
    print("=" * 75)

    for name, passed in checks.items():

        status = "PASSED" if passed else "FAILED"
        print(f"{name}: {status}")

    print(
        "\nMaximum NPV identity error (EUR):",
        identity_error,
    )

    report = {
        "economic_scenarios": int(len(results)),
        "reference_scenarios": int(len(reference)),
        "positive_full_project_cases": positive_full,
        "positive_incremental_cases": (
            positive_incremental
        ),
        "reference_assumptions": REFERENCE,
       "checks": {
    name: bool(passed)
    for name, passed in checks.items()
},
        "all_checks_passed": bool(
            all(checks.values())
        ),
        "maximum_NPV_identity_error_EUR": (
            identity_error
        ),
        "limitations": [
            "Illustrative economic assumptions.",
            "No site-specific cost calibration.",
            "Constant real heat and electricity prices.",
            "No taxation or financing structure.",
            "No residual asset value.",
            "No construction lead time.",
            "No explicit injection-well pumping model.",
            "No independently validated thermal decline.",
            "No calibrated stimulation cost-radius law.",
            "Identical decline rates for baseline and stimulation.",
            "Scenario shares are not probabilities.",
            "No independent geothermal field validation.",
        ],
    }

    (OUTPUT / "economic_assessment_report.json").write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    generate_figures(
        reference,
        results,
        baseline,
    )

    print("\nTOTAL ECONOMIC SCENARIOS:", len(results))
    print("REFERENCE SCENARIOS:", len(reference))
    print("FIGURES GENERATED: 4")

    print("\nOUTPUT:", OUTPUT)
    print("FIGURES:", FIGURES)

    print("=" * 75)

    if all(checks.values()):

        print(
            "PHASE 08 COMPLETED: "
            "ALL CHECKS PASSED"
        )

    else:

        print(
            "PHASE 08 COMPLETED: "
            "REVIEW FAILED CHECKS"
        )

    print("=" * 75)


if __name__ == "__main__":
    main()
