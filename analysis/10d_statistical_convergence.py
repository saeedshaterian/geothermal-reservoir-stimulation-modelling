
from pathlib import Path
import importlib.util
import sys
import json

import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


# ==========================================================
# CONFIGURATION
# ==========================================================

PROJECT = Path(__file__).resolve().parents[1]

OUTPUT = PROJECT / "outputs" / "phase10"

FIGURES = PROJECT / "figures" / "phase10"

OUTPUT.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

MODEL_PATH = (
    PROJECT
    / "analysis"
    / "09_global_sensitivity_uncertainty.py"
)

SAMPLE_SIZES = [
    500,
    1000,
    2500,
    5000,
    10000,
    20000,
]

SEEDS = [
    42,
    123,
    2026,
    31415,
    98765,
]

DESIGNS = [
    {
        "design": "CP_R1_K2",
        "operating_mode": "constant_pressure",
        "radius": 1.0,
        "multiplier": 2.0,
    },
    {
        "design": "CP_R1_K5",
        "operating_mode": "constant_pressure",
        "radius": 1.0,
        "multiplier": 5.0,
    },
    {
        "design": "CP_R1_K10",
        "operating_mode": "constant_pressure",
        "radius": 1.0,
        "multiplier": 10.0,
    },
    {
        "design": "CF_R1_K5",
        "operating_mode": "constant_flow",
        "radius": 1.0,
        "multiplier": 5.0,
    },
]

METRICS = [
    "mean_incremental_NPV_EUR",
    "NPV_q05_EUR",
    "NPV_q95_EUR",
    "positive_incremental_share",
    "mean_LCOH_EUR_MWh",
]

REFERENCE_SIZE = max(SAMPLE_SIZES)

# Exploratory numerical stability thresholds.
# These are not regulatory or industry standards.

MEAN_NPV_TOLERANCE = 0.02

TAIL_NPV_TOLERANCE = 0.05

POSITIVE_SHARE_TOLERANCE = 0.01

LCOH_TOLERANCE = 0.02


# ==========================================================
# LOAD EXISTING MODEL
# ==========================================================

def load_model():
    """Import the existing phase 09 model."""

    name = "geothermal_phase09_convergence"

    spec = importlib.util.spec_from_file_location(
        name,
        MODEL_PATH,
    )

    module = importlib.util.module_from_spec(spec)

    sys.modules[name] = module

    spec.loader.exec_module(module)

    return module


# ==========================================================
# CONVERGENCE EXPERIMENT
# ==========================================================

def run_experiment(model):
    """Evaluate common LHS samples across selected designs."""

    records = []

    simulation_count = 0

    for n_samples in SAMPLE_SIZES:

        for seed in SEEDS:

            samples = model.sample_parameters(
                n_samples,
                seed,
            )

            if len(samples) != n_samples:

                raise RuntimeError(
                    "Unexpected LHS sample count."
                )

            for design in DESIGNS:

                results = model.evaluate_design(
                    samples.copy(deep=True),
                    design["radius"],
                    design["multiplier"],
                    design["operating_mode"],
                )

                if len(results) != n_samples:

                    raise RuntimeError(
                        "Unexpected simulation count."
                    )

                summary = model.summarize_designs(
                    results
                )

                if len(summary) != 1:

                    raise RuntimeError(
                        "Expected one design summary."
                    )

                missing = (
                    set(METRICS)
                    - set(summary.columns)
                )

                if missing:

                    raise KeyError(
                        f"Missing summary metrics: {missing}"
                    )

                row = summary.iloc[0]

                record = {
                    "design": design["design"],
                    "operating_mode": (
                        design["operating_mode"]
                    ),
                    "radius_m": design["radius"],
                    "k_multiplier": (
                        design["multiplier"]
                    ),
                    "n_samples": n_samples,
                    "seed": seed,
                }

                for metric in METRICS:

                    record[metric] = float(
                        row[metric]
                    )

                records.append(record)

                simulation_count += len(results)

                print(
                    f"Completed: "
                    f"N={n_samples:6d} | "
                    f"seed={seed:5d} | "
                    f"{design['design']} | "
                    f"mean NPV="
                    f"{record['mean_incremental_NPV_EUR']:,.2f}"
                )

    return (
        pd.DataFrame(records),
        simulation_count,
    )


# ==========================================================
# BETWEEN-SEED STATISTICS
# ==========================================================

def summarize_convergence(results):
    """Measure variation across independent LHS seeds."""

    records = []

    groups = results.groupby(
        ["design", "n_samples"]
    )

    for (design, n_samples), group in groups:

        for metric in METRICS:

            values = group[metric].to_numpy(
                dtype=float
            )

            records.append({
                "design": design,
                "n_samples": int(n_samples),
                "metric": metric,
                "seed_count": int(len(values)),
                "mean": float(np.mean(values)),
                "std": float(
                    np.std(values, ddof=1)
                ),
                "minimum": float(np.min(values)),
                "maximum": float(np.max(values)),
                "range": float(
                    np.max(values) - np.min(values)
                ),
            })

    return pd.DataFrame(records)


# ==========================================================
# HIGH-RESOLUTION REFERENCE COMPARISON
# ==========================================================

def compare_reference(summary):
    """
    Compare estimates with the highest tested sample size.

    The high-resolution result is a numerical reference,
    not an exact population value.
    """

    reference = summary.loc[
        summary["n_samples"] == REFERENCE_SIZE,
        [
            "design",
            "metric",
            "mean",
            "std",
        ],
    ].rename(
        columns={
            "mean": "reference_mean",
            "std": "reference_std",
        }
    )

    comparison = summary.merge(
        reference,
        on=["design", "metric"],
        how="left",
        validate="many_to_one",
    )

    comparison["absolute_difference"] = abs(
        comparison["mean"]
        - comparison["reference_mean"]
    )

    denominator = abs(
        comparison["reference_mean"]
    )

    comparison["relative_difference"] = np.where(
        denominator > 1e-12,
        comparison["absolute_difference"]
        / denominator.clip(lower=1e-12),
        np.nan,
    )

    return comparison


# ==========================================================
# NUMERICAL STABILITY ASSESSMENT
# ==========================================================

def assess_stability(comparison):
    """
    Apply exploratory convergence thresholds.

    NPV quantile errors are normalized using the
    reference mean NPV magnitude, with a EUR 10,000
    floor to avoid unstable percentages near zero.
    """

    records = []

    for design in comparison["design"].unique():

        subset = comparison.loc[
            comparison["design"] == design
        ]

        ref_mean_npv = subset.loc[
            (
                subset["metric"]
                == "mean_incremental_NPV_EUR"
            )
            & (
                subset["n_samples"]
                == REFERENCE_SIZE
            ),
            "reference_mean",
        ].iloc[0]

        npv_scale = max(
            abs(float(ref_mean_npv)),
            10000.0,
        )

        for _, row in subset.iterrows():

            metric = row["metric"]

            if metric == "positive_incremental_share":

                error = row["absolute_difference"]

                tolerance = (
                    POSITIVE_SHARE_TOLERANCE
                )

            elif metric == "mean_incremental_NPV_EUR":

                error = (
                    row["absolute_difference"]
                    / npv_scale
                )

                tolerance = MEAN_NPV_TOLERANCE

            elif metric in [
                "NPV_q05_EUR",
                "NPV_q95_EUR",
            ]:

                error = (
                    row["absolute_difference"]
                    / npv_scale
                )

                tolerance = TAIL_NPV_TOLERANCE

            else:

                error = row[
                    "relative_difference"
                ]

                tolerance = LCOH_TOLERANCE

            records.append({
                "design": design,
                "n_samples": int(
                    row["n_samples"]
                ),
                "metric": metric,
                "normalized_error": float(error),
                "tolerance": float(tolerance),
                "within_tolerance": bool(
                    np.isfinite(error)
                    and error <= tolerance
                ),
                "is_reference_size": bool(
                    row["n_samples"]
                    == REFERENCE_SIZE
                ),
            })

    return pd.DataFrame(records)


# ==========================================================
# PAIRED DESIGN COMPARISON
# ==========================================================

def compare_design_rankings(results):
    """
    Compare constant-pressure designs using
    identical samples within each N and seed.
    """

    cp = results.loc[
        results["operating_mode"]
        == "constant_pressure"
    ]

    records = []

    for (n_samples, seed), group in cp.groupby(
        ["n_samples", "seed"]
    ):

        ranked = group.sort_values(
            "mean_incremental_NPV_EUR",
            ascending=False,
        )

        winner = ranked.iloc[0]
        runner_up = ranked.iloc[1]

        records.append({
            "n_samples": int(n_samples),
            "seed": int(seed),
            "highest_mean_NPV_design": (
                winner["design"]
            ),
            "highest_mean_NPV_EUR": float(
                winner["mean_incremental_NPV_EUR"]
            ),
            "runner_up_design": (
                runner_up["design"]
            ),
            "NPV_difference_EUR": float(
                winner["mean_incremental_NPV_EUR"]
                - runner_up[
                    "mean_incremental_NPV_EUR"
                ]
            ),
        })

    return pd.DataFrame(records)


# ==========================================================
# FIGURES
# ==========================================================

def generate_figures(summary, comparison):

    settings = [
        (
            'mean_incremental_NPV_EUR',
            'Mean incremental NPV (EUR)',
            '01_mean_NPV_convergence.png',
        ),
        (
            'NPV_q05_EUR',
            '5th percentile NPV (EUR)',
            '02_lower_tail_convergence.png',
        ),
        (
            'NPV_q95_EUR',
            '95th percentile NPV (EUR)',
            '03_upper_tail_convergence.png',
        ),
        (
            'positive_incremental_share',
            'Positive incremental NPV share',
            '04_positive_share_convergence.png',
        ),
        (
            'mean_LCOH_EUR_MWh',
            'Mean LCOH (EUR/MWh)',
            '05_LCOH_convergence.png',
        ),
    ]

    for metric, ylabel, name in settings:

        special = metric == settings[0][0]

        if special:

            fig, (ax, delta) = plt.subplots(
                1,
                2,
                figsize=(15, 6),
                gridspec_kw={
                    'width_ratios': [1.5, 1]
                },
            )

        else:

            fig, ax = plt.subplots(
                figsize=(10, 6)
            )

        selected = summary.loc[
            summary.metric == metric
        ]

        for design, g in selected.groupby('design'):

            g = g.sort_values('n_samples')

            x = g.n_samples.to_numpy()
            y = g['mean'].to_numpy()
            sd = g['std'].to_numpy()

            line, = ax.plot(
                x,
                y,
                marker='o',
                label=design,
            )

            ax.fill_between(
                x,
                y - sd,
                y + sd,
                alpha=.15,
                color=line.get_color(),
            )

        ax.set(
            xscale='log',
            xlabel='Latin Hypercube sample size',
            ylabel=ylabel,
            title='Sampling convergence across five seeds',
        )

        ax.grid(alpha=.25)

        external_legend = metric in {
            'NPV_q05_EUR',
            'NPV_q95_EUR',
            'mean_LCOH_EUR_MWh',
        }

        if external_legend:

            ax.legend(
                loc='upper center',
                bbox_to_anchor=(0.5, -0.17),
                ncol=4,
                frameon=False,
                fontsize=9,
            )

        else:

            ax.legend()

        # Independent comparison panel.
        # No inset overlap with the original curves.

        if special:

            p = summary.loc[
                summary.metric == metric
            ].pivot(
                index='n_samples',
                columns='design',
                values='mean',
            ).sort_index()

            delta.plot(
                p.index,
                p['CP_R1_K5'] - p['CP_R1_K10'],
                marker='o',
            )

            delta.axhline(
                0,
                color='black',
                ls='--',
            )

            delta.set(
                xscale='log',
                xlabel='LHS sample size',
                ylabel='Difference (EUR)',
                title='Mean NPV: x5 minus x10',
            )

            delta.grid(alpha=.25)

        fig.text(
            .5,
            .015,
            'Lines: means across five seeds; shading: '
            'plus/minus one between-seed SD.\n'
            'Sampling stability is not physical validation '
            'or a confidence interval.',
            ha='center',
            fontsize=9,
        )

        if external_legend:

            fig.tight_layout(
                rect=(0, .13, 1, 1)
            )

        else:

            fig.tight_layout(
                rect=(0, .08, 1, 1)
            )

        fig.savefig(
            FIGURES / name,
            dpi=300,
        )

        plt.close(fig)

    # ------------------------------------------------------
    # Between-seed variability
    # ------------------------------------------------------

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    selected = comparison.loc[
        comparison.metric
        == 'mean_incremental_NPV_EUR'
    ]

    for design, g in selected.groupby('design'):

        g = g.sort_values('n_samples')

        ax.plot(
            g.n_samples,
            g['std'],
            marker='o',
            label=design,
        )

    ax.set(
        xscale='log',
        yscale='log',
        xlabel='LHS sample size',
        ylabel='Between-seed standard deviation (EUR)',
        title='Sampling variability of mean incremental NPV',
    )

    ax.grid(
        which='both',
        alpha=.25,
    )

    ax.legend()

    fig.text(
        .5,
        .015,
        'Five seeds; logarithmic axes. '
        'Reduced sampling variability does not reduce '
        'physical-model uncertainty.',
        ha='center',
        fontsize=9,
    )

    fig.tight_layout(
        rect=(0, .06, 1, 1)
    )

    fig.savefig(
        FIGURES / '06_between_seed_variability.png',
        dpi=300,
    )

    plt.close(fig)



# ==========================================================
# VERIFICATION
# ==========================================================

def verify(results, summary, simulation_count):

    expected_runs = (
        len(SAMPLE_SIZES)
        * len(SEEDS)
        * len(DESIGNS)
    )

    expected_simulations = (
        sum(SAMPLE_SIZES)
        * len(SEEDS)
        * len(DESIGNS)
    )

    keys = [
        "design",
        "n_samples",
        "seed",
    ]

    checks = {
        "expected_run_count": (
            len(results) == expected_runs
        ),
        "expected_simulation_count": (
            simulation_count
            == expected_simulations
        ),
        "unique_run_keys": (
            not results.duplicated(keys).any()
        ),
        "finite_metric_values": bool(
            np.isfinite(
                results[METRICS].to_numpy()
            ).all()
        ),
        "positive_share_bounds": bool(
            results[
                "positive_incremental_share"
            ].between(0, 1).all()
        ),
        "ordered_NPV_quantiles": bool(
            (
                results["NPV_q05_EUR"]
                <= results["NPV_q95_EUR"]
            ).all()
        ),
        "positive_LCOH": bool(
            (
                results["mean_LCOH_EUR_MWh"]
                > 0
            ).all()
        ),
        "complete_seed_groups": bool(
            (
                summary["seed_count"]
                == len(SEEDS)
            ).all()
        ),
        "nonnegative_standard_deviations": bool(
            (summary["std"] >= 0).all()
        ),
        "expected_summary_count": (
            len(summary)
            == (
                len(DESIGNS)
                * len(SAMPLE_SIZES)
                * len(METRICS)
            )
        ),
    }

    return {
        name: bool(value)
        for name, value in checks.items()
    }


# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 75)

    print(
        "GEOTHERMAL RESERVOIR "
        "STIMULATION MODELLING"
    )

    print(
        "PHASE 10D: STATISTICAL "
        "CONVERGENCE AND ROBUSTNESS"
    )

    print("=" * 75)

    model = load_model()

    results, simulation_count = (
        run_experiment(model)
    )

    summary = summarize_convergence(
        results
    )

    comparison = compare_reference(
        summary
    )

    stability = assess_stability(
        comparison
    )

    rankings = compare_design_rankings(
        results
    )

    checks = verify(
        results,
        summary,
        simulation_count,
    )

    outputs = {
        "statistical_convergence_runs.csv":
            results,

        "statistical_convergence_summary.csv":
            summary,

        "high_resolution_reference_comparison.csv":
            comparison,

        "statistical_stability_assessment.csv":
            stability,

        "design_ranking_stability.csv":
            rankings,
    }

    for filename, dataframe in outputs.items():

        dataframe.to_csv(
            OUTPUT / filename,
            index=False,
        )

    generate_figures(
        summary,
        comparison,
    )

    print("\nMEAN NPV CONVERGENCE")
    print("=" * 75)

    mean_npv = summary.loc[
        summary["metric"]
        == "mean_incremental_NPV_EUR"
    ]

    print(
        mean_npv[
            [
                "design",
                "n_samples",
                "mean",
                "std",
                "minimum",
                "maximum",
            ]
        ].round(3).to_string(index=False)
    )

    print("\nPOSITIVE NPV SHARE CONVERGENCE")
    print("=" * 75)

    positive_share = summary.loc[
        summary["metric"]
        == "positive_incremental_share"
    ]

    print(
        positive_share[
            [
                "design",
                "n_samples",
                "mean",
                "std",
            ]
        ].round(6).to_string(index=False)
    )

    print("\n10,000-SAMPLE STABILITY")
    print("=" * 75)

    stability_10000 = stability.loc[
        stability["n_samples"] == 10000
    ]

    print(
        stability_10000[
            [
                "design",
                "metric",
                "normalized_error",
                "tolerance",
                "within_tolerance",
            ]
        ].round(6).to_string(index=False)
    )

    print("\nDESIGN RANKING STABILITY")
    print("=" * 75)

    print(
        rankings.groupby(
            [
                "n_samples",
                "highest_mean_NPV_design",
            ]
        ).size().to_string()
    )

    print("\nHIGH-RESOLUTION DESIGN RANKINGS")
    print("=" * 75)

    print(
        rankings.loc[
            rankings["n_samples"]
            == REFERENCE_SIZE
        ].round(3).to_string(index=False)
    )

    print("\nVERIFICATION CHECKS")
    print("=" * 75)

    for name, value in checks.items():

        print(
            f"{name}: "
            f"{'PASSED' if value else 'FAILED'}"
        )

    stable_count = int(
        stability_10000[
            "within_tolerance"
        ].sum()
    )

    report = {
        "sample_sizes": SAMPLE_SIZES,
        "seeds": SEEDS,
        "design_count": len(DESIGNS),
        "design_evaluations": int(
            len(results)
        ),
        "total_simulations": int(
            simulation_count
        ),
        "reference_sample_size": (
            REFERENCE_SIZE
        ),
        "metrics_at_10000_samples": int(
            len(stability_10000)
        ),
        "stable_metrics_at_10000_samples": (
            stable_count
        ),
        "verification_checks": checks,
        "all_checks_passed": bool(
            all(checks.values())
        ),
        "figures_generated": 6,
        "limitations": [
            "Input distributions are hypothetical.",
            "The 20000-sample result is not exact.",
            "Five seeds provide a limited assessment.",
            "Convergence thresholds are exploratory.",
            "Shaded bands represent between-seed "
            "standard deviations, not confidence intervals.",
            "Positive NPV shares are conditional "
            "on the assumed input distributions.",
            "Design ranking covers selected designs only.",
        ],
    }

    (
        OUTPUT
        / "statistical_convergence_report.json"
    ).write_text(
        json.dumps(
            report,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("\nCONVERGENCE SUMMARY")
    print("=" * 75)

    print(
        json.dumps(
            report,
            indent=4,
        )
    )

    print("\nOUTPUT:", OUTPUT)

    print("FIGURES:", FIGURES)

    print("=" * 75)

    if not all(checks.values()):

        raise RuntimeError(
            "One or more verification checks failed."
        )

    print(
        "PHASE 10D COMPLETED: "
        "ALL STRUCTURAL CHECKS PASSED"
    )

    print("=" * 75)


if __name__ == "__main__":
    main()
