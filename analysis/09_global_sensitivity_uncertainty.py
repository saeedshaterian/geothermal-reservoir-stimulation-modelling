
from pathlib import Path
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from scipy.stats import qmc, triang, spearmanr


# ==========================================================
# CONFIGURATION
# ==========================================================

PROJECT = Path(__file__).resolve().parents[1]

OUTPUT = PROJECT / "outputs/phase09"
FIGURES = PROJECT / "figures/phase09"

OUTPUT.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

SEED = 42
N_SAMPLES = 10000
LIFETIME = 20

RW = 0.1
RE = 500.0

RHO = 1000.0
CP = 4180.0

MD_TO_M2 = 9.869233e-16

HOURS_PER_YEAR = 8760

FIXED_OPEX_FRACTION = 0.02
STIM_OPEX_FRACTION = 0.01

RADII = [0.2, 1.0, 5.0, 20.0]
MULTIPLIERS = [2.0, 5.0, 10.0]

COST_FIXED = 25000.0
COST_REFERENCE = 50000.0

RADIUS_REFERENCE = 1.0
MULTIPLIER_REFERENCE = 5.0

PARAMETERS = {
    "reservoir_k_mD": (0.4, 0.822, 1.5),
    "thickness_m": (30.0, 50.0, 80.0),
    "viscosity_mPa_s": (0.2, 0.3, 0.6),
    "drawdown_MPa": (3.0, 5.0, 8.0),
    "production_temperature_C": (80.0, 120.0, 160.0),
    "injection_temperature_C": (30.0, 40.0, 60.0),
    "pump_efficiency": (0.60, 0.75, 0.85),
    "capacity_factor": (0.80, 0.90, 0.95),
    "heat_price_EUR_MWh": (40.0, 70.0, 100.0),
    "electricity_price_EUR_MWh": (80.0, 150.0, 250.0),
    "discount_rate": (0.04, 0.07, 0.10),
    "base_capex_EUR": (500000.0, 1500000.0, 3000000.0),
    "annual_decline": (0.0, 0.01, 0.03),
    "stimulation_decay": (0.0, 0.02, 0.08),
    "cost_radius_exponent": (0.5, 1.0, 2.0),
    "cost_multiplier_exponent": (0.3, 0.7, 1.2),
}


# ==========================================================
# LATIN HYPERCUBE SAMPLING
# ==========================================================

def sample_parameters(n_samples, seed):

    names = list(PARAMETERS)

    sampler = qmc.LatinHypercube(
        d=len(names),
        seed=seed,
    )

    unit_samples = sampler.random(n_samples)

    sampled = {}

    for j, name in enumerate(names):

        low, mode, high = PARAMETERS[name]

        shape = (mode - low) / (high - low)

        sampled[name] = triang.ppf(
            unit_samples[:, j],
            c=shape,
            loc=low,
            scale=high - low,
        )

    df = pd.DataFrame(sampled)

    df.insert(
        0,
        "sample_id",
        np.arange(n_samples),
    )

    return df


# ==========================================================
# HYDRAULIC MODEL
# ==========================================================

def radial_flow(k, h, mu, dp, radius, multiplier):

    skin = (
        1.0 / multiplier - 1.0
    ) * np.log(radius / RW)

    denominator = np.log(RE / RW) + skin

    return (
        2.0 * np.pi * k * h * dp
        / (mu * denominator)
    )


def pressure_for_flow(
    q, k, h, mu, radius, multiplier
):

    skin = (
        1.0 / multiplier - 1.0
    ) * np.log(radius / RW)

    return (
        q * mu
        * (np.log(RE / RW) + skin)
        / (2.0 * np.pi * k * h)
    )


# ==========================================================
# STIMULATION COST MODEL
# ==========================================================

def stimulation_cost(radius, multiplier, alpha, beta):

    if multiplier < 1 or not RW <= radius <= RE:
        raise ValueError("Invalid stimulation design.")

    if multiplier == 1:
        return np.zeros_like(alpha, dtype=float)

    return (
        COST_FIXED
        + COST_REFERENCE
        * (radius / RADIUS_REFERENCE) ** alpha
        * (
            (multiplier - 1.0)
            / (MULTIPLIER_REFERENCE - 1.0)
        ) ** beta
    )


# ==========================================================
# THERMAL AND PUMPING PERFORMANCE
# ==========================================================

def annual_energy(
    q, dp, delta_t, efficiency, capacity_factor
):

    operating_hours = (
        HOURS_PER_YEAR * capacity_factor
    )

    thermal_MWh = (
        RHO * CP * q * delta_t
        * operating_hours / 1e6
    )

    electricity_MWh = (
        q * dp / efficiency
        * operating_hours / 1e6
    )

    return thermal_MWh, electricity_MWh


# ==========================================================
# VECTORISED LIFETIME MODEL
# ==========================================================

def evaluate_design(
    samples,
    radius,
    multiplier,
    operating_mode,
):

    if operating_mode not in {
        "constant_pressure",
        "constant_flow",
    }:
        raise ValueError("Unknown operating mode.")

    p = {
        name: samples[name].to_numpy()
        for name in PARAMETERS
    }

    k = p["reservoir_k_mD"] * MD_TO_M2
    h = p["thickness_m"]
    mu = p["viscosity_mPa_s"] * 1e-3
    dp = p["drawdown_MPa"] * 1e6

    delta_t = (
        p["production_temperature_C"]
        - p["injection_temperature_C"]
    )

    efficiency = p["pump_efficiency"]
    cf = p["capacity_factor"]

    heat_price = p["heat_price_EUR_MWh"]
    electricity_price = p["electricity_price_EUR_MWh"]

    discount = p["discount_rate"]
    base_capex = p["base_capex_EUR"]

    decline = p["annual_decline"]
    decay = p["stimulation_decay"]

    cost = stimulation_cost(
        radius,
        multiplier,
        p["cost_radius_exponent"],
        p["cost_multiplier_exponent"],
    )

    baseline_q = radial_flow(
        k, h, mu, dp, RW, 1.0
    )

    baseline_fixed_opex = (
        base_capex * FIXED_OPEX_FRACTION
    )

    stimulation_fixed_opex = (
        cost * STIM_OPEX_FRACTION
    )

    base_npv = -base_capex.copy()

    stimulated_npv = (
        -base_capex.copy() - cost
    )

    incremental_npv = -cost.copy()

    pv_base_heat = np.zeros(len(samples))
    pv_stim_heat = np.zeros(len(samples))

    pv_base_opex = np.zeros(len(samples))
    pv_stim_opex = np.zeros(len(samples))

    pv_additional_heat = np.zeros(len(samples))
    pv_additional_electricity = np.zeros(len(samples))

    pv_incremental_margin = np.zeros(len(samples))
    pv_fixed_factor = np.zeros(len(samples))

    year1_heat = None
    year1_electricity = None
    year1_base_heat = None
    year1_base_electricity = None

    for year in range(1, LIFETIME + 1):

        t = year - 1

        production_factor = (
            1.0 - decline
        ) ** t

        effective_multiplier = (
            1.0
            + (multiplier - 1.0)
            * (1.0 - decay) ** t
        )

        # Represent production decline as a
        # prescribed reduction in effective
        # reservoir transmissibility.

        effective_k = k * production_factor

        q_base = baseline_q * production_factor

        if operating_mode == "constant_pressure":

            q_stim = radial_flow(
                effective_k,
                h,
                mu,
                dp,
                radius,
                effective_multiplier,
            )

            dp_stim = dp

        else:

            # Matched declining baseline flow schedule.
            # Stimulation reduces required drawdown.

            q_stim = q_base.copy()

            dp_stim = pressure_for_flow(
                q_stim,
                effective_k,
                h,
                mu,
                radius,
                effective_multiplier,
            )

        heat_base, elec_base = annual_energy(
            q_base,
            dp,
            delta_t,
            efficiency,
            cf,
        )

        heat_stim, elec_stim = annual_energy(
            q_stim,
            dp_stim,
            delta_t,
            efficiency,
            cf,
        )

        if year == 1:

            year1_heat = heat_stim.copy()
            year1_electricity = elec_stim.copy()

            year1_base_heat = heat_base.copy()
            year1_base_electricity = elec_base.copy()

        base_opex = (
            elec_base * electricity_price
            + baseline_fixed_opex
        )

        stim_opex = (
            elec_stim * electricity_price
            + baseline_fixed_opex
            + stimulation_fixed_opex
        )

        base_cashflow = (
            heat_base * heat_price - base_opex
        )

        stim_cashflow = (
            heat_stim * heat_price - stim_opex
        )

        delta_margin = (
            (heat_stim - heat_base) * heat_price
            - (elec_stim - elec_base)
            * electricity_price
        )

        df = 1.0 / (1.0 + discount) ** year

        base_npv += base_cashflow * df
        stimulated_npv += stim_cashflow * df

        incremental_npv += (
            delta_margin - stimulation_fixed_opex
        ) * df

        pv_base_heat += heat_base * df
        pv_stim_heat += heat_stim * df

        pv_base_opex += base_opex * df
        pv_stim_opex += stim_opex * df

        pv_additional_heat += (
            heat_stim - heat_base
        ) * df

        pv_additional_electricity += (
            elec_stim - elec_base
        ) * df

        pv_incremental_margin += delta_margin * df

        pv_fixed_factor += df

    break_even_cost = (
        pv_incremental_margin
        / (
            1.0
            + STIM_OPEX_FRACTION * pv_fixed_factor
        )
    )

    base_lcoh = (
        base_capex + pv_base_opex
    ) / pv_base_heat

    stim_lcoh = (
        base_capex + cost + pv_stim_opex
    ) / pv_stim_heat

    return pd.DataFrame({
        "sample_id": samples["sample_id"].to_numpy(),
        "operating_mode": operating_mode,
        "radius_m": radius,
        "k_multiplier": multiplier,
        "stimulation_cost_EUR": cost,
        "baseline_NPV_EUR": base_npv,
        "full_project_NPV_EUR": stimulated_npv,
        "incremental_NPV_EUR": incremental_npv,
        "baseline_LCOH_EUR_MWh": base_lcoh,
        "stimulated_LCOH_EUR_MWh": stim_lcoh,
        "break_even_cost_EUR": break_even_cost,
        "year1_heat_MWh": year1_heat,
        "year1_electricity_MWh": year1_electricity,
        "year1_base_heat_MWh": year1_base_heat,
        "year1_base_electricity_MWh": year1_base_electricity,
        "pv_additional_heat_MWh": pv_additional_heat,
        "pv_additional_electricity_MWh": (
            pv_additional_electricity
        ),
        "positive_incremental_NPV": incremental_npv > 0,
        "positive_full_project_NPV": stimulated_npv > 0,
    })


# ==========================================================
# ECONOMIC RISK SUMMARY
# ==========================================================

def summarize_designs(results):

    records = []

    keys = [
        "operating_mode",
        "radius_m",
        "k_multiplier",
    ]

    for key, group in results.groupby(keys):

        npv = group["incremental_NPV_EUR"]

        q05 = float(npv.quantile(0.05))

        lower_tail = npv.loc[npv <= q05]

        records.append({
            "operating_mode": key[0],
            "radius_m": key[1],
            "k_multiplier": key[2],
            "samples": len(group),
            "mean_stimulation_cost_EUR": (
                group["stimulation_cost_EUR"].mean()
            ),
            "mean_incremental_NPV_EUR": npv.mean(),
            "median_incremental_NPV_EUR": npv.median(),
            "NPV_q05_EUR": q05,
            "NPV_q95_EUR": npv.quantile(0.95),
            "lower_tail_mean_NPV_EUR": lower_tail.mean(),
            "positive_incremental_share": (
                group["positive_incremental_NPV"].mean()
            ),
            "positive_full_project_share": (
                group["positive_full_project_NPV"].mean()
            ),
            "mean_full_project_NPV_EUR": (
                group["full_project_NPV_EUR"].mean()
            ),
            "mean_LCOH_EUR_MWh": (
                group["stimulated_LCOH_EUR_MWh"].mean()
            ),
            "mean_break_even_cost_EUR": (
                group["break_even_cost_EUR"].mean()
            ),
            "mean_year1_heat_MWh": (
                group["year1_heat_MWh"].mean()
            ),
            "mean_pv_additional_heat_MWh": (
                group["pv_additional_heat_MWh"].mean()
            ),
            "mean_pv_additional_electricity_MWh": (
                group["pv_additional_electricity_MWh"].mean()
            ),
        })

    return pd.DataFrame(records)


# ==========================================================
# GLOBAL RANK SENSITIVITY
# ==========================================================

def calculate_sensitivity(samples, results):

    records = []

    targets = [
        "incremental_NPV_EUR",
        "full_project_NPV_EUR",
        "stimulated_LCOH_EUR_MWh",
    ]

    keys = [
        "operating_mode",
        "radius_m",
        "k_multiplier",
    ]

    for key, group in results.groupby(keys):

        merged = group.merge(
            samples,
            on="sample_id",
            validate="one_to_one",
        )

        for target in targets:

            for parameter in PARAMETERS:

                rho, _ = spearmanr(
                    merged[parameter],
                    merged[target],
                )

                records.append({
                    "operating_mode": key[0],
                    "radius_m": key[1],
                    "k_multiplier": key[2],
                    "target": target,
                    "parameter": parameter,
                    "spearman_rho": float(rho),
                    "absolute_rho": abs(float(rho)),
                })

    return pd.DataFrame(records)


# ==========================================================
# PARETO FRONT
# ==========================================================

def pareto_front(summary):

    output = []

    for mode, group in summary.groupby(
        "operating_mode"
    ):

        group = group.copy().reset_index(drop=True)

        cost = group[
            "mean_stimulation_cost_EUR"
        ].to_numpy()

        npv = group[
            "mean_incremental_NPV_EUR"
        ].to_numpy()

        if mode == "constant_pressure":

            benefit = group[
                "mean_pv_additional_heat_MWh"
            ].to_numpy()

        else:

            benefit = -group[
                "mean_pv_additional_electricity_MWh"
            ].to_numpy()

        efficient = np.ones(
            len(group),
            dtype=bool,
        )

        for i in range(len(group)):

            no_worse = (
                (cost <= cost[i])
                & (npv >= npv[i])
                & (benefit >= benefit[i])
            )

            strictly_better = (
                (cost < cost[i])
                | (npv > npv[i])
                | (benefit > benefit[i])
            )

            efficient[i] = not np.any(
                no_worse & strictly_better
            )

        group["pareto_efficient"] = efficient

        output.append(group)

    return pd.concat(
        output,
        ignore_index=True,
    )


# ==========================================================
# REFERENCE RECONCILIATION WITH PHASE 08
# ==========================================================

def reference_reconciliation():

    reference_path = (
        PROJECT
        / "outputs/phase08"
        / "reference_economic_results.csv"
    )

    previous = pd.read_csv(reference_path)

    target = previous.loc[
        (previous["k_ratio"] == 5.0)
        & (previous["altered_radius_m"] == 1.0)
    ]

    if len(target) != 1:
        raise ValueError("Invalid Phase 08 reference.")

    row = {
        name: values[1]
        for name, values in PARAMETERS.items()
    }

    row["sample_id"] = 0

    row["annual_decline"] = 0.0
    row["stimulation_decay"] = 0.0

    sample = pd.DataFrame([row])

    current = evaluate_design(
        sample,
        1.0,
        5.0,
        "constant_pressure",
    ).iloc[0]

    old = target.iloc[0]

    errors = {
        "stimulation_cost_error_EUR": abs(
            float(current["stimulation_cost_EUR"])
            - float(old["stimulation_cost_EUR"])
        ),
        "incremental_NPV_error_EUR": abs(
            float(current["incremental_NPV_EUR"])
            - float(old["incremental_NPV_EUR"])
        ),
        "full_project_NPV_error_EUR": abs(
            float(current["full_project_NPV_EUR"])
            - float(old["full_project_NPV_EUR"])
        ),
        "LCOH_error_EUR_MWh": abs(
            float(current["stimulated_LCOH_EUR_MWh"])
            - float(old["LCOH_EUR_MWh"])
        ),
    }

    return errors


# ==========================================================
# VERIFICATION
# ==========================================================

def verify(samples, results, summary, sensitivity):

    bounds_pass = True

    for name, (low, mode, high) in PARAMETERS.items():

        bounds_pass &= bool(
            samples[name].between(low, high).all()
        )

    identity_error = float(np.max(np.abs(
        results["full_project_NPV_EUR"]
        - results["baseline_NPV_EUR"]
        - results["incremental_NPV_EUR"]
    )))

    pressure = results.loc[
        results["operating_mode"] == "constant_pressure"
    ]

    flow = results.loc[
        results["operating_mode"] == "constant_flow"
    ]

    reconciliation = reference_reconciliation()

    test_sample = samples.iloc[:100].copy()

    zero = evaluate_design(
        test_sample,
        1.0,
        1.0,
        "constant_pressure",
    )

    repeat = sample_parameters(
        N_SAMPLES,
        SEED,
    )

    checks = {
        "expected_sample_count": (
            len(samples) == N_SAMPLES
        ),
        "expected_simulation_count": (
            len(results) == N_SAMPLES * 24
        ),
        "expected_design_count": (
            len(summary) == 24
        ),
        "expected_sensitivity_count": (
            len(sensitivity) == 24 * 3 * len(PARAMETERS)
        ),
        "sampling_bounds": bounds_pass,
        "reproducible_sampling": bool(
            samples.equals(repeat)
        ),
        "finite_numeric_results": bool(
            np.isfinite(
                results.select_dtypes(
                    include=[np.number]
                ).to_numpy()
            ).all()
        ),
        "positive_LCOH": bool(
            (
                results["stimulated_LCOH_EUR_MWh"] > 0
            ).all()
        ),
        "positive_stimulation_cost": bool(
            (
                results["stimulation_cost_EUR"] > 0
            ).all()
        ),
        "NPV_identity": (
            identity_error < 1e-6
        ),
        "break_even_decision_consistency": bool(
            (
                (results["incremental_NPV_EUR"] > 0)
                ==
                (
                    results["stimulation_cost_EUR"]
                    < results["break_even_cost_EUR"]
                )
            ).all()
        ),
        "constant_pressure_heat_increase": bool(
            (
                pressure["pv_additional_heat_MWh"] > 0
            ).all()
        ),
        "constant_pressure_electricity_increase": bool(
            (
                pressure["pv_additional_electricity_MWh"] > 0
            ).all()
        ),
        "constant_flow_heat_identity": bool(
            np.allclose(
                flow["pv_additional_heat_MWh"],
                0.0,
                atol=1e-8,
            )
        ),
        "constant_flow_electricity_savings": bool(
            (
                flow["pv_additional_electricity_MWh"] < 0
            ).all()
        ),
        "zero_stimulation_NPV_identity": bool(
            np.allclose(
                zero["incremental_NPV_EUR"],
                0.0,
                atol=1e-8,
            )
        ),
        "zero_stimulation_cost": bool(
            (
                zero["stimulation_cost_EUR"] == 0
            ).all()
        ),
        "phase08_reference_reconciliation": (
            max(reconciliation.values()) < 1e-4
        ),
    }

    return checks, identity_error, reconciliation


# ==========================================================
# FIGURES
# ==========================================================

def generate_figures(results, summary, sensitivity):

    def save(fig, name, note, top=.94):

        fig.text(
            .5,
            .015,
            note,
            ha='center',
            fontsize=9,
        )

        fig.tight_layout(
            rect=(0, .08, 1, top)
        )

        fig.savefig(
            FIGURES / name,
            dpi=300,
        )

        plt.close(fig)

    mode_names = {
        'constant_pressure': 'Constant pressure',
        'constant_flow': 'Matched baseline flow',
    }

    # ------------------------------------------------------
    # 1. Incremental NPV distributions
    # ------------------------------------------------------

    selected = results.loc[
        (results.operating_mode == 'constant_pressure')
        & (results.radius_m == 1)
    ]

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    for m, g in selected.groupby('k_multiplier'):

        ax.hist(
            g.incremental_NPV_EUR / 1000,
            bins=60,
            density=True,
            alpha=.4,
            label=f'Permeability x{m:g}',
        )

    ax.axvline(
        0,
        color='black',
        ls='--',
    )

    ax.set(
        xlabel='Incremental NPV (kEUR)',
        ylabel='Scenario density',
        title='Conditional NPV uncertainty: radius 1 m',
    )

    ax.legend()

    save(
        fig,
        '01_NPV_distributions.png',
        'Constant pressure; 10,000 LHS samples per design.\n'
        'Conditional on assumed inputs, not calibrated probabilities.',
    )

    # ------------------------------------------------------
    # 2. Global rank sensitivity
    # ------------------------------------------------------

    g = sensitivity.loc[
        (sensitivity.operating_mode == 'constant_pressure')
        & (sensitivity.radius_m == 1)
        & (sensitivity.k_multiplier == 5)
        & (
            sensitivity.target
            == 'incremental_NPV_EUR'
        )
    ].sort_values('absolute_rho')

    fig, ax = plt.subplots(
        figsize=(10, 8)
    )

    ax.barh(
        g.parameter,
        g.spearman_rho,
    )

    ax.axvline(
        0,
        color='black',
        lw=.8,
    )

    ax.set(
        xlabel='Spearman rank correlation',
        title='Global rank sensitivity of incremental NPV',
    )

    save(
        fig,
        '02_global_rank_sensitivity.png',
        'Reference: constant pressure, radius 1 m, multiplier x5.\n'
        'Rank association is not causation or variance decomposition.',
    )

    # ------------------------------------------------------
    # 3. Positive incremental NPV scenario shares
    # ------------------------------------------------------

    for mode, g in summary.groupby('operating_mode'):

        p = g.pivot(
            index='k_multiplier',
            columns='radius_m',
            values='positive_incremental_share',
        )

        v = p.to_numpy() * 100

        fig, ax = plt.subplots(
            figsize=(9, 5)
        )

        im = ax.imshow(
            v,
            vmin=0,
            vmax=100,
            aspect='auto',
            cmap='viridis',
        )

        ax.set_xticks(
            range(len(p.columns)),
            p.columns,
        )

        ax.set_yticks(
            range(len(p.index)),
            p.index,
        )

        for i, j in np.ndindex(v.shape):

            ax.text(
                j,
                i,
                f'{v[i, j]:.1f}%',
                ha='center',
                va='center',
                color=(
                    'white'
                    if v[i, j] < 55
                    else 'black'
                ),
            )

        ax.set(
            xlabel='Stimulation radius (m)',
            ylabel='Permeability multiplier',
            title=(
                'Positive incremental NPV share: '
                f'{mode_names[mode]}'
            ),
        )

        fig.colorbar(
            im,
            ax=ax,
            label='Conditional scenario share (%)',
        )

        save(
            fig,
            f'03_positive_NPV_{mode}.png',
            'Conditional scenario shares, not real-world '
            'success probabilities.\n'
            'Matched flow follows the declining '
            'unstimulated baseline.',
        )

    # ------------------------------------------------------
    # 4. Economic design trade-offs
    # ------------------------------------------------------

    fig, ax = plt.subplots(
        figsize=(10, 7)
    )

    for mode, g in summary.groupby('operating_mode'):

        ax.scatter(
            g.mean_stimulation_cost_EUR / 1000,
            g.mean_incremental_NPV_EUR / 1000,
            label=mode_names[mode],
            s=65,
        )

        e = g.loc[g.pareto_efficient]

        ax.scatter(
            e.mean_stimulation_cost_EUR / 1000,
            e.mean_incremental_NPV_EUR / 1000,
            facecolors='none',
            edgecolors='black',
            s=150,
        )

    ax.axhline(
        0,
        color='black',
        ls='--',
    )

    ax.set(
        xlabel='Mean stimulation cost (kEUR)',
        ylabel='Mean incremental NPV (kEUR)',
        title='Economic design trade-offs',
    )

    ax.legend()
    ax.grid(alpha=.2)

    save(
        fig,
        '04_pareto_design_tradeoffs.png',
        'Outlined markers: original Phase 09 Pareto candidates.\n'
        'Phase 10E additionally includes no stimulation.',
    )

    # ------------------------------------------------------
    # 5. NPV uncertainty intervals
    # Full and focused views
    # ------------------------------------------------------

    g = summary.loc[
        summary.operating_mode == 'constant_pressure'
    ].sort_values(
        'median_incremental_NPV_EUR'
    )

    y = np.arange(len(g))

    med = (
        g.median_incremental_NPV_EUR.to_numpy()
        / 1000
    )

    lo = g.NPV_q05_EUR.to_numpy() / 1000
    hi = g.NPV_q95_EUR.to_numpy() / 1000

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(15, 8),
        sharey=True,
    )

    for ax in axes:

        ax.errorbar(
            med,
            y,
            xerr=[med - lo, hi - med],
            fmt='o',
            capsize=4,
        )

        ax.axvline(
            0,
            color='black',
            ls='--',
        )

        ax.set_xlabel(
            'Incremental NPV (kEUR)'
        )

        ax.grid(
            axis='x',
            alpha=.25,
        )

    axes[0].set_yticks(
        y,
        [
            f'x{m:g}, {r:g} m'
            for m, r in zip(
                g.k_multiplier,
                g.radius_m,
            )
        ],
    )

    axes[0].set_title(
        'All displayed quantile intervals'
    )

    axes[1].set_title(
        'Focused decision region'
    )

    axes[1].set_xlim(
        -300,
        600,
    )

    for i in range(len(g)):

        if lo[i] < -300 and hi[i] >= -300:

            axes[1].scatter(
                -300,
                y[i],
                marker='<',
                color='tab:blue',
                clip_on=False,
            )

        if hi[i] > 600 and lo[i] <= 600:

            axes[1].scatter(
                600,
                y[i],
                marker='>',
                color='tab:blue',
                clip_on=False,
            )

    fig.suptitle(
        'Conditional incremental NPV: '
        'median and 5th–95th scenario quantiles'
    )

    save(
        fig,
        '05_NPV_uncertainty_intervals.png',
        'Points: medians; bars: 5th–95th scenario quantiles, '
        'not confidence intervals.\n'
        'Focused panel clips intervals at its boundaries; '
        'full panel retains all intervals.',
    )



# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 75)
    print("GEOTHERMAL RESERVOIR STIMULATION MODELLING")
    print("PHASE 09: GLOBAL SENSITIVITY AND UNCERTAINTY")
    print("=" * 75)

    samples = sample_parameters(
        N_SAMPLES,
        SEED,
    )

    frames = []

    for mode in [
        "constant_pressure",
        "constant_flow",
    ]:

        for radius in RADII:

            for multiplier in MULTIPLIERS:

                result = evaluate_design(
                    samples,
                    radius,
                    multiplier,
                    mode,
                )

                frames.append(result)

                print(
                    f"Completed: {mode}, "
                    f"radius={radius:g} m, "
                    f"multiplier={multiplier:g}"
                )

    results = pd.concat(
        frames,
        ignore_index=True,
    )

    summary = summarize_designs(results)

    sensitivity = calculate_sensitivity(
        samples,
        results,
    )

    summary = pareto_front(summary)

    checks, identity_error, reconciliation = verify(
        samples,
        results,
        summary,
        sensitivity,
    )

    print("\nDESIGN UNCERTAINTY SUMMARY")
    print("=" * 75)

    columns = [
        "operating_mode",
        "radius_m",
        "k_multiplier",
        "mean_stimulation_cost_EUR",
        "mean_incremental_NPV_EUR",
        "NPV_q05_EUR",
        "NPV_q95_EUR",
        "positive_incremental_share",
        "mean_LCOH_EUR_MWh",
        "pareto_efficient",
    ]

    print(
        summary[columns]
        .round(4)
        .to_string(index=False)
    )

    print("\nREFERENCE GLOBAL SENSITIVITY")
    print("=" * 75)

    selected = sensitivity.loc[
        (sensitivity["operating_mode"] == "constant_pressure")
        & (sensitivity["radius_m"] == 1.0)
        & (sensitivity["k_multiplier"] == 5.0)
        & (sensitivity["target"] == "incremental_NPV_EUR")
    ].sort_values(
        "absolute_rho",
        ascending=False,
    )

    print(
        selected[
            ["parameter", "spearman_rho"]
        ].round(5).to_string(index=False)
    )

    print("\nPHASE 08 RECONCILIATION")
    print("=" * 75)

    print(json.dumps(reconciliation, indent=4))

    print("\nVERIFICATION CHECKS")
    print("=" * 75)

    for name, passed in checks.items():

        print(
            f"{name}: "
            f"{'PASSED' if passed else 'FAILED'}"
        )

    print(
        "\nMaximum NPV identity error (EUR):",
        identity_error,
    )

    samples.to_csv(
        OUTPUT / "latin_hypercube_samples.csv",
        index=False,
    )

    results.to_csv(
        OUTPUT / "uncertainty_simulation_results.csv.gz",
        index=False,
        compression="gzip",
    )

    summary.to_csv(
        OUTPUT / "design_uncertainty_summary.csv",
        index=False,
    )

    sensitivity.to_csv(
        OUTPUT / "global_rank_sensitivity.csv",
        index=False,
    )

    summary.loc[
        summary["pareto_efficient"]
    ].to_csv(
        OUTPUT / "pareto_candidates.csv",
        index=False,
    )

    report = {
        "random_seed": SEED,
        "samples": int(len(samples)),
        "uncertain_parameters": len(PARAMETERS),
        "operating_modes": 2,
        "designs": int(len(summary)),
        "simulations": int(len(results)),
        "lifetime_years": LIFETIME,
        "sensitivity_coefficients": int(len(sensitivity)),
        "maximum_NPV_identity_error_EUR": identity_error,
        "phase08_reconciliation": reconciliation,
        "checks": {
            name: bool(passed)
            for name, passed in checks.items()
        },
        "all_checks_passed": bool(all(checks.values())),
        "parameter_distributions": {
            name: {
                "distribution": "triangular",
                "minimum": bounds[0],
                "mode": bounds[1],
                "maximum": bounds[2],
            }
            for name, bounds in PARAMETERS.items()
        },
        "limitations": [
            "Illustrative independent input distributions.",
            "No empirical probability calibration.",
            "No calibrated stimulation cost model.",
            "No independently validated stimulation decay.",
            "Prescribed transmissibility decline.",
            "Constant-flow mode follows baseline decline.",
            "No coupled thermal transport simulation.",
            "No injection well pressure losses.",
            "Constant fluid density and heat capacity.",
            "Spearman correlation is not variance decomposition.",
            "Scenario quantiles are not confidence intervals.",
            "No independent geothermal field validation.",
            "Pareto candidates depend on assumed objectives.",
        ],
    }

    (OUTPUT / "uncertainty_assessment_report.json").write_text(
        json.dumps(
            report,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    generate_figures(
        results,
        summary,
        sensitivity,
    )

    print("\nTOTAL LHS SAMPLES:", len(samples))
    print("UNCERTAIN PARAMETERS:", len(PARAMETERS))
    print("TOTAL DESIGN CASES:", len(summary))
    print("TOTAL SIMULATIONS:", len(results))
    print("LIFETIME YEAR EVALUATIONS:", len(results) * LIFETIME)
    print("SENSITIVITY COEFFICIENTS:", len(sensitivity))
    print("FIGURES GENERATED: 6")

    print("\nOUTPUT:", OUTPUT)
    print("FIGURES:", FIGURES)

    print("=" * 75)

    if all(checks.values()):

        print(
            "PHASE 09 COMPLETED: ALL CHECKS PASSED"
        )

    else:

        print(
            "PHASE 09 COMPLETED: REVIEW FAILED CHECKS"
        )

    print("=" * 75)


if __name__ == "__main__":
    main()
