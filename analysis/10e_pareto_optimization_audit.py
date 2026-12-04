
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

N_SAMPLES = 10000
SEED = 42

RADII = [0.2, 1.0, 5.0, 20.0]
MULTIPLIERS = [2.0, 5.0, 10.0]

MODES = [
    "constant_pressure",
    "constant_flow",
]

OBJECTIVES = [
    "mean_incremental_NPV_EUR",
    "NPV_q05_EUR",
    "mean_LCOH_EUR_MWh",
    "mean_stimulation_cost_EUR",
]

# Convert all objectives to minimization.
DIRECTIONS = np.array(
    [-1.0, -1.0, 1.0, 1.0]
)

TOLERANCE = 1e-8


# ==========================================================
# LOAD EXISTING MODEL
# ==========================================================

def load_model():
    """Import phase 09 without executing its main routine."""

    name = "geothermal_phase09_pareto_audit"

    spec = importlib.util.spec_from_file_location(
        name,
        MODEL_PATH,
    )

    module = importlib.util.module_from_spec(spec)

    sys.modules[name] = module

    spec.loader.exec_module(module)

    return module


# ==========================================================
# DESIGN DEFINITIONS
# ==========================================================

def create_designs():
    """Create stimulated and unstimulated design alternatives."""

    designs = []

    for mode in MODES:

        prefix = (
            "CP"
            if mode == "constant_pressure"
            else "CF"
        )

        designs.append({
            "design_id": f"{prefix}_BASELINE",
            "operating_mode": mode,
            "radius_m": 1.0,
            "k_multiplier": 1.0,
            "is_baseline": True,
        })

        for radius in RADII:

            for multiplier in MULTIPLIERS:

                designs.append({
                    "design_id": (
                        f"{prefix}_R{radius:g}"
                        f"_K{multiplier:g}"
                    ),
                    "operating_mode": mode,
                    "radius_m": radius,
                    "k_multiplier": multiplier,
                    "is_baseline": False,
                })

    return designs


# ==========================================================
# EVALUATE DESIGN ALTERNATIVES
# ==========================================================

def evaluate_all_designs(model, samples, designs):
    """Evaluate every design using identical LHS inputs."""

    records = []

    simulation_count = 0

    for design in designs:

        results = model.evaluate_design(
            samples.copy(deep=True),
            design["radius_m"],
            design["k_multiplier"],
            design["operating_mode"],
        )

        if len(results) != len(samples):

            raise RuntimeError(
                "Unexpected design simulation count."
            )

        summary = model.summarize_designs(
            results
        )

        if len(summary) != 1:

            raise RuntimeError(
                "Expected one summary per design."
            )

        record = summary.iloc[0].to_dict()

        record.update(design)

        records.append(record)

        simulation_count += len(results)

        print(
            f"Completed: {design['design_id']} | "
            f"Mean incremental NPV = "
            f"{record['mean_incremental_NPV_EUR']:,.2f}"
        )

    dataframe = pd.DataFrame(records)

    missing = (
        set(OBJECTIVES)
        - set(dataframe.columns)
    )

    if missing:

        raise KeyError(
            f"Missing objectives: {missing}"
        )

    return dataframe, simulation_count


# ==========================================================
# PARETO DOMINANCE
# ==========================================================

def dominates(a, b):
    """
    Return True when a is no worse than b in all
    minimization objectives and strictly better
    in at least one objective.
    """

    no_worse = np.all(
        a <= b + TOLERANCE
    )

    strictly_better = np.any(
        a < b - TOLERANCE
    )

    return bool(
        no_worse and strictly_better
    )


def pareto_analysis(dataframe, objectives, directions):
    """Calculate Pareto status and all dominating designs."""

    df = dataframe.reset_index(
        drop=True
    ).copy()

    values = df[objectives].to_numpy(
        dtype=float
    )

    if not np.isfinite(values).all():

        raise ValueError(
            "Nonfinite Pareto objective values."
        )

    values = values * directions

    records = []

    for i in range(len(df)):

        dominators = []

        for j in range(len(df)):

            if i == j:

                continue

            if dominates(
                values[j],
                values[i],
            ):

                dominators.append(
                    df.loc[j, "design_id"]
                )

        records.append({
            "design_id": df.loc[i, "design_id"],
            "pareto_efficient": (
                len(dominators) == 0
            ),
            "dominator_count": len(dominators),
            "dominated_by": "; ".join(
                dominators
            ),
        })

    return pd.DataFrame(records)


# ==========================================================
# BASELINE COMPARISON
# ==========================================================

def compare_with_baseline(dataframe):
    """Compare stimulated designs with their operating baseline."""

    records = []

    for mode, group in dataframe.groupby(
        "operating_mode"
    ):

        baseline = group.loc[
            group["is_baseline"]
        ]

        if len(baseline) != 1:

            raise RuntimeError(
                f"Expected one baseline for {mode}."
            )

        baseline = baseline.iloc[0]

        base_values = (
            baseline[OBJECTIVES]
            .to_numpy(dtype=float)
            * DIRECTIONS
        )

        for _, row in group.iterrows():

            values = (
                row[OBJECTIVES]
                .to_numpy(dtype=float)
                * DIRECTIONS
            )

            records.append({
                "design_id": row["design_id"],
                "operating_mode": mode,
                "is_baseline": bool(
                    row["is_baseline"]
                ),
                "mean_incremental_NPV_EUR": float(
                    row["mean_incremental_NPV_EUR"]
                ),
                "NPV_q05_EUR": float(
                    row["NPV_q05_EUR"]
                ),
                "LCOH_change_EUR_MWh": float(
                    row["mean_LCOH_EUR_MWh"]
                    - baseline[
                        "mean_LCOH_EUR_MWh"
                    ]
                ),
                "baseline_dominates_design": (
                    dominates(
                        base_values,
                        values,
                    )
                ),
                "design_dominates_baseline": (
                    dominates(
                        values,
                        base_values,
                    )
                ),
            })

    return pd.DataFrame(records)


# ==========================================================
# PARETO OBJECTIVE SENSITIVITY
# ==========================================================

def objective_sensitivity(dataframe):
    """
    Examine how Pareto membership changes when
    different economic objectives are included.
    """

    configurations = {
        "NPV_and_cost": (
            [
                "mean_incremental_NPV_EUR",
                "mean_stimulation_cost_EUR",
            ],
            np.array([-1.0, 1.0]),
        ),

        "NPV_risk_and_cost": (
            [
                "mean_incremental_NPV_EUR",
                "NPV_q05_EUR",
                "mean_stimulation_cost_EUR",
            ],
            np.array([-1.0, -1.0, 1.0]),
        ),

        "all_four_objectives": (
            OBJECTIVES,
            DIRECTIONS,
        ),
    }

    records = []

    for mode, group in dataframe.groupby(
        "operating_mode"
    ):

        for name, config in configurations.items():

            objectives, directions = config

            result = pareto_analysis(
                group,
                objectives,
                directions,
            )

            result["operating_mode"] = mode

            result["objective_configuration"] = (
                name
            )

            records.append(result)

    return pd.concat(
        records,
        ignore_index=True,
    )


# ==========================================================
# FIGURES
# ==========================================================

def generate_figures(dataframe):

    def save(fig, name, note):

        fig.text(
            .5,
            .015,
            note,
            ha='center',
            fontsize=9,
        )

        fig.tight_layout(
            rect=(0, .08, 1, .86)
        )

        fig.savefig(
            FIGURES / name,
            dpi=300,
        )

        plt.close(fig)

    names = {
        'constant_pressure': 'Constant pressure',
        'constant_flow': 'Matched baseline flow',
    }

    # ------------------------------------------------------
    # 1. Pareto audit with no-stimulation baseline
    # ------------------------------------------------------

    for mode, g in dataframe.groupby('operating_mode'):

        fig, axes = plt.subplots(
            1,
            2,
            figsize=(15, 7),
        )

        for ax in axes:

            styles = [
                (
                    g.is_baseline,
                    'No stimulation',
                    's',
                    '#E69F00',
                ),
                (
                    ~g.is_baseline & g.pareto_efficient,
                    'Pareto-efficient',
                    'o',
                    '#009E73',
                ),
                (
                    ~g.is_baseline & ~g.pareto_efficient,
                    'Dominated',
                    'x',
                    '#777777',
                ),
            ]

            for mask, label, marker, color in styles:

                d = g.loc[mask]

                if not d.empty:

                    ax.scatter(
                        d.mean_stimulation_cost_EUR / 1000,
                        d.mean_incremental_NPV_EUR / 1000,
                        label=label,
                        marker=marker,
                        color=color,
                        s=65,
                    )

            ax.axhline(
                0,
                color='black',
                ls='--',
                lw=.8,
            )

            ax.set(
                xlabel='Mean stimulation cost (kEUR)',
                ylabel='Mean incremental NPV (kEUR)',
            )

            ax.grid(alpha=.25)

        axes[0].set_xscale(
            'symlog',
            linthresh=10,
        )

        axes[0].set_title(
            'All evaluated designs'
        )

        axes[0].set_xlim(left=0)

        axes[1].set(
            xlim=(0, 500),
            ylim=(-200, 200),
            title='Focused decision region',
        )

        if mode == 'constant_pressure':

            offsets = {
                1: (12, 12),
                2: (10, -20),
                5: (-15, 22),
                10: (18, -22),
            }

        else:

            offsets = {
                1: (12, 12),
                2: (12, -16),
                5: (12, 14),
                10: (18, -18),
            }

        reference = g.loc[
            g.is_baseline
            | (g.radius_m == 1)
        ]

        for _, r in reference.iterrows():

            x = r.mean_stimulation_cost_EUR / 1000
            y = r.mean_incremental_NPV_EUR / 1000

            if 0 <= x <= 500 and -200 <= y <= 200:

                axes[1].annotate(
                    (
                        'Baseline'
                        if r.is_baseline
                        else f'x{r.k_multiplier:g}, 1 m'
                    ),
                    (x, y),
                    xytext=offsets.get(
                        r.k_multiplier,
                        (8, 8),
                    ),
                    textcoords='offset points',
                    fontsize=9,
                    arrowprops={
                        'arrowstyle': '-',
                        'linewidth': 0.6,
                        'color': 'gray',
                    },
                    annotation_clip=False,
                )

        h, l = axes[0].get_legend_handles_labels()

        fig.legend(
            h,
            l,
            loc='upper center',
            bbox_to_anchor=(.5, .92),
            ncol=3,
            frameon=False,
        )

        fig.suptitle(
            f'Four-objective Pareto audit: {names[mode]}'
        )

        save(
            fig,
            f'07_pareto_with_baseline_{mode}.png',
            'Minimize mean cost and LCOH; maximize mean NPV '
            'and 5th percentile NPV.\n'
            'Focused axes are display-only; matched flow '
            'follows the declining baseline.',
        )

    # ------------------------------------------------------
    # 2. Expected economic value versus downside risk
    # ------------------------------------------------------

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(15, 7),
    )

    for ax in axes:

        stimulated = dataframe.loc[
            ~dataframe.is_baseline
        ]

        for mode, g in stimulated.groupby('operating_mode'):

            ax.scatter(
                g.NPV_q05_EUR / 1000,
                g.mean_incremental_NPV_EUR / 1000,
                label=names[mode],
                s=55,
            )

        ax.scatter(
            0,
            0,
            marker='s',
            color='#E69F00',
            label='No stimulation',
        )

        ax.axhline(
            0,
            color='black',
            lw=.8,
        )

        ax.axvline(
            0,
            color='black',
            lw=.8,
        )

        ax.set(
            xlabel='5th percentile incremental NPV (kEUR)',
            ylabel='Mean incremental NPV (kEUR)',
        )

        ax.grid(alpha=.25)

    axes[0].set_title(
        'All evaluated designs'
    )

    axes[1].set(
        xlim=(-300, 30),
        ylim=(-200, 200),
        title='Focused downside-risk region',
    )

    selected = dataframe.loc[
        (dataframe.operating_mode == 'constant_pressure')
        & (dataframe.radius_m == 1)
        & ~dataframe.is_baseline
    ]

    offsets = {
        2: (8, -12),
        5: (8, 10),
        10: (-25, -18),
    }

    for _, r in selected.iterrows():

        x = r.NPV_q05_EUR / 1000
        y = r.mean_incremental_NPV_EUR / 1000

        if -300 <= x <= 30 and -200 <= y <= 200:

            axes[1].annotate(
                f'x{r.k_multiplier:g}, 1 m',
                (x, y),
                xytext=offsets[r.k_multiplier],
                textcoords='offset points',
                fontsize=9,
            )

    h, l = axes[0].get_legend_handles_labels()

    fig.legend(
        h,
        l,
        loc='upper center',
        bbox_to_anchor=(.5, .92),
        ncol=3,
        frameon=False,
    )

    fig.suptitle(
        'Expected incremental economic value '
        'versus downside risk'
    )

    save(
        fig,
        '08_economic_value_downside_risk.png',
        '5th percentile NPV is conditional on assumed inputs, '
        'not a guaranteed loss bound.\n'
        'Zero incremental NPV does not imply '
        'zero full-project risk.',
    )

    # ------------------------------------------------------
    # 3. Reference-radius economic trade-offs
    # ------------------------------------------------------

    g = dataframe.loc[
        (dataframe.operating_mode == 'constant_pressure')
        & (dataframe.radius_m == 1)
    ].sort_values('k_multiplier')

    fig, ax = plt.subplots(
        figsize=(9, 6)
    )

    x = np.arange(len(g))
    w = .35

    settings = [
        (
            x - w / 2,
            'mean_incremental_NPV_EUR',
            'Mean NPV',
        ),
        (
            x + w / 2,
            'NPV_q05_EUR',
            '5th percentile NPV',
        ),
    ]

    for pos, col, label in settings:

        bars = ax.bar(
            pos,
            g[col] / 1000,
            w,
            label=label,
        )

        display_labels = [
            '0.0'
            if abs(float(value)) < 0.05
            else f'{float(value):.1f}'
            for value in (g[col] / 1000)
        ]

        ax.bar_label(
            bars,
            labels=display_labels,
            padding=4,
            fontsize=9,
        )

    ax.set_xticks(
        x,
        [
            f'{k:g}x'
            for k in g.k_multiplier
        ],
    )

    ax.set(
        xlabel='Permeability multiplier',
        ylabel='Incremental NPV (kEUR)',
        title='Reference-radius economic trade-offs',
    )

    ax.axhline(
        0,
        color='black',
        lw=.8,
    )

    ax.legend()

    ax.grid(
        axis='y',
        alpha=.25,
    )

    ax.margins(y=.18)

    fig.text(
        .5,
        .015,
        'Constant pressure; radius 1 m; x1 is no stimulation.\n'
        'Mean and downside quantile are distinct decision criteria.',
        ha='center',
        fontsize=9,
    )

    fig.tight_layout(
        rect=(0, .08, 1, 1)
    )

    fig.savefig(
        FIGURES / '09_reference_design_tradeoffs.png',
        dpi=300,
    )

    plt.close(fig)



# ==========================================================
# VERIFICATION
# ==========================================================

def verify(dataframe, sensitivity, simulation_count):

    baselines = dataframe.loc[
        dataframe["is_baseline"]
    ]

    stimulated = dataframe.loc[
        ~dataframe["is_baseline"]
    ]

    # Independent dominance examples.

    a = np.array([1.0, 2.0, 3.0, 4.0])
    b = np.array([2.0, 3.0, 4.0, 5.0])
    c = np.array([0.0, 3.0, 3.0, 4.0])

    checks = {
        "expected_design_count": (
            len(dataframe) == 26
        ),

        "expected_simulation_count": (
            simulation_count == 260000
        ),

        "unique_design_identifiers": (
            dataframe["design_id"].is_unique
        ),

        "two_unstimulated_baselines": (
            len(baselines) == 2
        ),

        "expected_stimulated_designs": (
            len(stimulated) == 24
        ),

        "finite_objectives": (
            np.isfinite(
                dataframe[OBJECTIVES]
                .to_numpy(dtype=float)
            ).all()
        ),

        "zero_baseline_stimulation_cost": (
            np.allclose(
                baselines[
                    "mean_stimulation_cost_EUR"
                ],
                0,
                atol=1e-8,
                rtol=0,
            )
        ),

        "zero_baseline_incremental_NPV": (
            np.allclose(
                baselines[
                    "mean_incremental_NPV_EUR"
                ],
                0,
                atol=1e-6,
                rtol=0,
            )
        ),

        "zero_baseline_downside_NPV": (
            np.allclose(
                baselines["NPV_q05_EUR"],
                0,
                atol=1e-6,
                rtol=0,
            )
        ),

        "positive_stimulated_costs": (
            (
                stimulated[
                    "mean_stimulation_cost_EUR"
                ] > 0
            ).all()
        ),

        "positive_LCOH": (
            (
                dataframe[
                    "mean_LCOH_EUR_MWh"
                ] > 0
            ).all()
        ),

        "baseline_LCOH_mode_consistency": (
            len(baselines) == 2
            and np.isclose(
                baselines[
                    "mean_LCOH_EUR_MWh"
                ].iloc[0],
                baselines[
                    "mean_LCOH_EUR_MWh"
                ].iloc[1],
                rtol=1e-8,
                atol=1e-8,
            )
        ),

        "dominance_positive_example": (
            dominates(a, b)
        ),

        "dominance_reverse_example": (
            not dominates(b, a)
        ),

        "equal_designs_do_not_dominate": (
            not dominates(a, a)
        ),

        "tradeoff_designs_do_not_dominate": (
            not dominates(a, c)
            and not dominates(c, a)
        ),

        "pareto_status_consistency": (
            (
                dataframe["pareto_efficient"]
                == (
                    dataframe["dominator_count"]
                    == 0
                )
            ).all()
        ),

        "expected_objective_sensitivity_rows": (
            len(sensitivity) == 78
        ),
    }

    # Independently confirm that every efficient
    # design has no dominating alternative.

    efficient_consistency = True

    for mode, group in dataframe.groupby(
        "operating_mode"
    ):

        values = (
            group[OBJECTIVES]
            .to_numpy(dtype=float)
            * DIRECTIONS
        )

        flags = group[
            "pareto_efficient"
        ].to_numpy(dtype=bool)

        for i in range(len(group)):

            if not flags[i]:

                continue

            for j in range(len(group)):

                if i == j:

                    continue

                if dominates(
                    values[j],
                    values[i],
                ):

                    efficient_consistency = False

    checks[
        "no_dominated_pareto_designs"
    ] = efficient_consistency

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
        "PHASE 10E: PARETO OPTIMIZATION "
        "AND BASELINE AUDIT"
    )

    print("=" * 75)

    model = load_model()

    samples = model.sample_parameters(
        N_SAMPLES,
        SEED,
    )

    designs = create_designs()

    dataframe, simulation_count = (
        evaluate_all_designs(
            model,
            samples,
            designs,
        )
    )

    # Recalculate Pareto membership instead of
    # retaining the original phase 09 flags.

    dataframe = dataframe.drop(
        columns=[
            "pareto_efficient",
            "dominator_count",
            "dominated_by",
        ],
        errors="ignore",
    )

    pareto_records = []

    for mode, group in dataframe.groupby(
        "operating_mode"
    ):

        result = pareto_analysis(
            group,
            OBJECTIVES,
            DIRECTIONS,
        )

        pareto_records.append(result)

    pareto = pd.concat(
        pareto_records,
        ignore_index=True,
    )

    dataframe = dataframe.merge(
        pareto,
        on="design_id",
        validate="one_to_one",
    )

    baseline_comparison = (
        compare_with_baseline(dataframe)
    )

    sensitivity = objective_sensitivity(
        dataframe
    )

    checks = verify(
        dataframe,
        sensitivity,
        simulation_count,
    )

    frontier = dataframe.loc[
        dataframe["pareto_efficient"]
    ].copy()

    outputs = {
        "pareto_audit_all_designs.csv":
            dataframe,

        "pareto_frontier_with_baseline.csv":
            frontier,

        "no_stimulation_comparison.csv":
            baseline_comparison,

        "pareto_objective_sensitivity.csv":
            sensitivity,
    }

    for filename, table in outputs.items():

        table.to_csv(
            OUTPUT / filename,
            index=False,
        )

    generate_figures(dataframe)

    display_columns = [
        "design_id",
        "mean_stimulation_cost_EUR",
        "mean_incremental_NPV_EUR",
        "NPV_q05_EUR",
        "mean_LCOH_EUR_MWh",
        "pareto_efficient",
        "dominator_count",
    ]

    print("\nCOMPLETE DESIGN COMPARISON")
    print("=" * 75)

    print(
        dataframe[display_columns]
        .round(3)
        .to_string(index=False)
    )

    print("\nPARETO-EFFICIENT DESIGNS")
    print("=" * 75)

    print(
        frontier[display_columns]
        .round(3)
        .to_string(index=False)
    )

    print("\nNO-STIMULATION BASELINE COMPARISON")
    print("=" * 75)

    print(
        baseline_comparison
        .round(3)
        .to_string(index=False)
    )

    print("\nOBJECTIVE SELECTION SENSITIVITY")
    print("=" * 75)

    print(
        sensitivity.groupby(
            [
                "operating_mode",
                "objective_configuration",
            ]
        )["pareto_efficient"]
        .sum()
        .to_string()
    )

    print("\nVERIFICATION CHECKS")
    print("=" * 75)

    for name, passed in checks.items():

        print(
            f"{name}: "
            f"{'PASSED' if passed else 'FAILED'}"
        )

    report = {
        "sample_count": N_SAMPLES,
        "seed": SEED,
        "total_designs": int(len(dataframe)),
        "baseline_designs": 2,
        "stimulated_designs": 24,
        "total_simulations": int(
            simulation_count
        ),
        "objectives": OBJECTIVES,
        "pareto_efficient_designs": int(
            len(frontier)
        ),
        "pareto_counts_by_mode": {
            str(mode): int(count)
            for mode, count in (
                frontier.groupby(
                    "operating_mode"
                ).size().items()
            )
        },
        "designs_dominated_by_baseline": int(
            baseline_comparison[
                "baseline_dominates_design"
            ].sum()
        ),
        "verification_checks": checks,
        "all_checks_passed": bool(
            all(checks.values())
        ),
        "figures_generated": 4,
        "limitations": [
            "Pareto analysis covers discrete designs only.",
            "Operating modes are evaluated separately.",
            "The stimulation cost model is hypothetical.",
            "Input distributions are not field-calibrated.",
            "The baseline radius is a numerical placeholder.",
            "Pareto efficiency depends on objective selection.",
            "Positive incremental NPV does not imply "
            "positive full-project NPV.",
            "The analysis does not establish a "
            "field-validated global optimum.",
        ],
    }

    (
        OUTPUT / "pareto_audit_report.json"
    ).write_text(
        json.dumps(
            report,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("\nPARETO AUDIT SUMMARY")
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
            "One or more Pareto audit checks failed."
        )

    print(
        "PHASE 10E COMPLETED: "
        "ALL CHECKS PASSED"
    )

    print("=" * 75)


if __name__ == "__main__":
    main()
