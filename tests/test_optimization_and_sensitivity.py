
import numpy as np
import pandas as pd
import pytest

from conftest import load_module


# ==========================================================
# PHASE 14C-11
# OPTIMIZATION, SENSITIVITY AND STATISTICAL VERIFICATION
# ==========================================================


# ==========================================================
# MODULE FIXTURES
# ==========================================================

@pytest.fixture(scope="module")
def pareto():
    return load_module(
        "10e_pareto_optimization_audit.py",
        "geothermal_pareto_final_tests",
    )


@pytest.fixture(scope="module")
def convergence():
    return load_module(
        "10d_statistical_convergence.py",
        "geothermal_convergence_final_tests",
    )


@pytest.fixture(scope="module")
def history():
    return load_module(
        "06_permeability_history_integration.py",
        "geothermal_history_final_tests",
    )


@pytest.fixture(scope="module")
def protocol():
    return load_module(
        "02_experimental_protocol_audit.py",
        "geothermal_protocol_final_tests",
    )


# ==========================================================
# PARETO OPTIMIZATION: CONTROLLED DATASET
# ==========================================================

@pytest.fixture
def pareto_dataset():
    return pd.DataFrame({
        "design_id": ["A", "B", "C", "D", "E"],
        "cost": [10.0, 20.0, 30.0, 15.0, 10.0],
        "benefit": [100.0, 200.0, 150.0, 90.0, 100.0],
    })


@pytest.fixture
def pareto_result(pareto, pareto_dataset):
    result = pareto.pareto_analysis(
        pareto_dataset,
        ["cost", "benefit"],
        np.array([1.0, -1.0]),
    )

    return result.set_index("design_id")


def test_pareto_result_count(pareto_result):
    assert len(pareto_result) == 5


@pytest.mark.parametrize(
    "design_id, expected",
    [
        ("A", True),
        ("B", True),
        ("C", False),
        ("D", False),
        ("E", True),
    ],
)
def test_pareto_membership(
    pareto_result,
    design_id,
    expected,
):
    actual = pareto_result.loc[
        design_id,
        "pareto_efficient",
    ]

    assert bool(actual) == expected


@pytest.mark.parametrize(
    "design_id, expected",
    [
        ("A", 0),
        ("B", 0),
        ("C", 1),
        ("D", 2),
        ("E", 0),
    ],
)
def test_pareto_dominator_count(
    pareto_result,
    design_id,
    expected,
):
    actual = pareto_result.loc[
        design_id,
        "dominator_count",
    ]

    assert actual == expected


def test_pareto_dominator_identity(pareto_result):
    assert (
        pareto_result.loc["C", "dominated_by"]
        == "B"
    )

    dominators = set(
        pareto_result.loc[
            "D",
            "dominated_by",
        ].split("; ")
    )

    assert dominators == {"A", "E"}


def test_pareto_order_invariance(
    pareto,
    pareto_dataset,
    pareto_result,
):
    shuffled = pareto_dataset.sample(
        frac=1.0,
        random_state=42,
    )

    actual = pareto.pareto_analysis(
        shuffled,
        ["cost", "benefit"],
        np.array([1.0, -1.0]),
    ).set_index("design_id")

    pd.testing.assert_series_equal(
        actual["pareto_efficient"].sort_index(),
        pareto_result["pareto_efficient"].sort_index(),
    )


def test_pareto_single_design(
    pareto,
    pareto_dataset,
):
    result = pareto.pareto_analysis(
        pareto_dataset.iloc[[0]],
        ["cost", "benefit"],
        np.array([1.0, -1.0]),
    )

    assert len(result) == 1
    assert bool(result.iloc[0]["pareto_efficient"])
    assert result.iloc[0]["dominator_count"] == 0


@pytest.mark.parametrize(
    "invalid_value",
    [np.nan, np.inf, -np.inf],
)
def test_pareto_rejects_nonfinite_values(
    pareto,
    pareto_dataset,
    invalid_value,
):
    data = pareto_dataset.copy()

    data.loc[0, "cost"] = invalid_value

    with pytest.raises(ValueError):
        pareto.pareto_analysis(
            data,
            ["cost", "benefit"],
            np.array([1.0, -1.0]),
        )


# ==========================================================
# ECONOMIC BASELINE COMPARISON
# ==========================================================

@pytest.fixture
def economic_designs():
    return pd.DataFrame({
        "design_id": [
            "CP_BASE",
            "CP_GOOD",
            "CP_BAD",
            "CP_TRADEOFF",
            "CF_BASE",
            "CF_BAD",
        ],
        "operating_mode": [
            "constant_pressure",
            "constant_pressure",
            "constant_pressure",
            "constant_pressure",
            "constant_flow",
            "constant_flow",
        ],
        "is_baseline": [
            True, False, False,
            False, True, False,
        ],
        "mean_incremental_NPV_EUR": [
            0.0, 100.0, -50.0,
            80.0, 0.0, -100.0,
        ],
        "NPV_q05_EUR": [
            0.0, 10.0, -100.0,
            -20.0, 0.0, -200.0,
        ],
        "mean_LCOH_EUR_MWh": [
            100.0, 80.0, 120.0,
            60.0, 200.0, 210.0,
        ],
        "mean_stimulation_cost_EUR": [
            0.0, 20.0, 30.0,
            40.0, 0.0, 50.0,
        ],
    })


@pytest.fixture
def baseline_result(pareto, economic_designs):
    return pareto.compare_with_baseline(
        economic_designs
    ).set_index("design_id")


@pytest.mark.parametrize(
    "design_id, expected",
    [
        ("CP_BASE", False),
        ("CP_GOOD", False),
        ("CP_BAD", True),
        ("CP_TRADEOFF", False),
        ("CF_BASE", False),
        ("CF_BAD", True),
    ],
)
def test_baseline_dominance(
    baseline_result,
    design_id,
    expected,
):
    actual = baseline_result.loc[
        design_id,
        "baseline_dominates_design",
    ]

    assert bool(actual) == expected


@pytest.mark.parametrize(
    "design_id, expected",
    [
        ("CP_BASE", 0.0),
        ("CP_GOOD", -20.0),
        ("CP_BAD", 20.0),
        ("CP_TRADEOFF", -40.0),
        ("CF_BASE", 0.0),
        ("CF_BAD", 10.0),
    ],
)
def test_baseline_lcoh_change(
    baseline_result,
    design_id,
    expected,
):
    actual = baseline_result.loc[
        design_id,
        "LCOH_change_EUR_MWh",
    ]

    assert actual == pytest.approx(expected)


def test_positive_cost_prevents_baseline_dominance(
    baseline_result,
):
    assert not baseline_result[
        "design_dominates_baseline"
    ].any()


def test_missing_baseline_rejected(
    pareto,
    economic_designs,
):
    data = economic_designs.loc[
        economic_designs["design_id"]
        != "CP_BASE"
    ]

    with pytest.raises(RuntimeError):
        pareto.compare_with_baseline(data)


def test_duplicate_baseline_rejected(
    pareto,
    economic_designs,
):
    data = pd.concat(
        [
            economic_designs,
            economic_designs.iloc[[0]],
        ],
        ignore_index=True,
    )

    with pytest.raises(RuntimeError):
        pareto.compare_with_baseline(data)


# ==========================================================
# PARETO OBJECTIVE SENSITIVITY
# ==========================================================

@pytest.fixture
def objective_results(pareto, economic_designs):
    return pareto.objective_sensitivity(
        economic_designs
    )


def test_objective_configuration_count(
    objective_results,
):
    expected = {
        "NPV_and_cost",
        "NPV_risk_and_cost",
        "all_four_objectives",
    }

    assert set(
        objective_results["objective_configuration"]
    ) == expected


def test_objective_result_count(objective_results):
    assert len(objective_results) == 18


@pytest.mark.parametrize(
    "configuration, expected",
    [
        ("NPV_and_cost", False),
        ("NPV_risk_and_cost", False),
        ("all_four_objectives", True),
    ],
)
def test_lcoh_tradeoff_changes_pareto_membership(
    objective_results,
    configuration,
    expected,
):
    row = objective_results.loc[
        (
            objective_results["design_id"]
            == "CP_TRADEOFF"
        )
        & (
            objective_results[
                "objective_configuration"
            ] == configuration
        )
    ]

    assert len(row) == 1

    assert bool(
        row.iloc[0]["pareto_efficient"]
    ) == expected


def test_operating_modes_remain_separate(
    objective_results,
):
    for _, row in objective_results.iterrows():

        dominators = row["dominated_by"]

        if not dominators:
            continue

        prefix = (
            "CP_"
            if row["operating_mode"]
            == "constant_pressure"
            else "CF_"
        )

        assert all(
            name.startswith(prefix)
            for name in dominators.split("; ")
        )


# ==========================================================
# PHASE 09: STATISTICAL DESIGN SUMMARY
# ==========================================================

@pytest.fixture
def statistical_dataset():
    npv = np.array([
        -100.0,
        0.0,
        100.0,
        200.0,
        300.0,
    ])

    return pd.DataFrame({
        "operating_mode": ["constant_pressure"] * 5,
        "radius_m": [1.0] * 5,
        "k_multiplier": [5.0] * 5,
        "incremental_NPV_EUR": npv,
        "stimulation_cost_EUR": [75.0] * 5,
        "positive_incremental_NPV": npv > 0.0,
        "positive_full_project_NPV": [
            False, False, False, True, True,
        ],
        "full_project_NPV_EUR": [
            -300.0, -200.0, -100.0, 100.0, 200.0,
        ],
        "stimulated_LCOH_EUR_MWh": [
            100.0, 110.0, 120.0, 130.0, 140.0,
        ],
        "break_even_cost_EUR": [
            10.0, 20.0, 30.0, 40.0, 50.0,
        ],
        "year1_heat_MWh": [1000.0] * 5,
        "pv_additional_heat_MWh": [500.0] * 5,
        "pv_additional_electricity_MWh": [10.0] * 5,
    })


@pytest.fixture
def statistical_summary(
    uncertainty,
    statistical_dataset,
):
    result = uncertainty.summarize_designs(
        statistical_dataset
    )

    assert len(result) == 1

    return result.iloc[0]


@pytest.mark.parametrize(
    "metric, expected",
    [
        ("samples", 5),
        ("mean_stimulation_cost_EUR", 75.0),
        ("mean_incremental_NPV_EUR", 100.0),
        ("median_incremental_NPV_EUR", 100.0),
        ("NPV_q05_EUR", -80.0),
        ("NPV_q95_EUR", 280.0),
        ("lower_tail_mean_NPV_EUR", -100.0),
        ("positive_incremental_share", 0.6),
        ("positive_full_project_share", 0.4),
        ("mean_full_project_NPV_EUR", -60.0),
        ("mean_LCOH_EUR_MWh", 120.0),
        ("mean_break_even_cost_EUR", 30.0),
        ("mean_year1_heat_MWh", 1000.0),
        ("mean_pv_additional_heat_MWh", 500.0),
        ("mean_pv_additional_electricity_MWh", 10.0),
    ],
)
def test_statistical_summary_reference(
    statistical_summary,
    metric,
    expected,
):
    assert statistical_summary[
        metric
    ] == pytest.approx(
        expected,
        abs=1e-12,
    )


# ==========================================================
# SPEARMAN RANK CORRELATION
# ==========================================================

@pytest.fixture
def sensitivity_results(uncertainty):
    samples = pd.DataFrame({
        "sample_id": [1, 2, 3, 4, 5],
    })

    for parameter in uncertainty.PARAMETERS:
        samples[parameter] = [
            1.0, 2.0, 3.0, 4.0, 5.0,
        ]

    results = pd.DataFrame({
        "sample_id": [1, 2, 3, 4, 5],
        "operating_mode": ["constant_pressure"] * 5,
        "radius_m": [1.0] * 5,
        "k_multiplier": [5.0] * 5,
        "incremental_NPV_EUR": [
            10.0, 20.0, 30.0, 40.0, 50.0,
        ],
        "full_project_NPV_EUR": [
            50.0, 40.0, 30.0, 20.0, 10.0,
        ],
        "stimulated_LCOH_EUR_MWh": [
            10.0, 40.0, 50.0, 20.0, 30.0,
        ],
    })

    # Deliberately shuffle rows to verify matching
    # through sample_id rather than row position.

    results = results.sample(
        frac=1.0,
        random_state=42,
    )

    return uncertainty.calculate_sensitivity(
        samples,
        results,
    )


def test_sensitivity_record_count(
    uncertainty,
    sensitivity_results,
):
    assert len(sensitivity_results) == (
        len(uncertainty.PARAMETERS) * 3
    )


@pytest.mark.parametrize(
    "target, expected",
    [
        ("incremental_NPV_EUR", 1.0),
        ("full_project_NPV_EUR", -1.0),
        ("stimulated_LCOH_EUR_MWh", 0.2),
    ],
)
def test_spearman_known_reference(
    sensitivity_results,
    target,
    expected,
):
    values = sensitivity_results.loc[
        sensitivity_results["target"] == target,
        "spearman_rho",
    ]

    assert len(values) > 0

    np.testing.assert_allclose(
        values,
        expected,
        rtol=0.0,
        atol=1e-12,
    )


def test_sensitivity_absolute_values(
    sensitivity_results,
):
    np.testing.assert_allclose(
        sensitivity_results["absolute_rho"],
        np.abs(
            sensitivity_results["spearman_rho"]
        ),
        atol=1e-12,
    )


def test_sensitivity_bounds(sensitivity_results):
    values = sensitivity_results["spearman_rho"]

    assert np.isfinite(values).all()
    assert (values.abs() <= 1.0 + 1e-12).all()


# ==========================================================
# PHASE 09: THREE-OBJECTIVE PARETO FRONT
# ==========================================================

@pytest.mark.parametrize(
    "mode",
    ["constant_pressure", "constant_flow"],
)
def test_phase09_pareto_front(
    uncertainty,
    mode,
):
    data = pd.DataFrame({
        "design_id": ["A", "B", "C", "D"],
        "operating_mode": [mode] * 4,
        "mean_stimulation_cost_EUR": [
            10.0, 20.0, 30.0, 10.0,
        ],
        "mean_incremental_NPV_EUR": [
            100.0, 200.0, 150.0, 100.0,
        ],
        "mean_pv_additional_heat_MWh": [
            50.0, 100.0, 70.0, 50.0,
        ],
        "mean_pv_additional_electricity_MWh": [
            -50.0, -100.0, -70.0, -50.0,
        ],
    })

    result = uncertainty.pareto_front(
        data
    ).set_index("design_id")

    expected = {
        "A": True,
        "B": True,
        "C": False,
        "D": True,
    }

    assert result[
        "pareto_efficient"
    ].to_dict() == expected


# ==========================================================
# PHASE 10D: STATISTICAL CONVERGENCE THRESHOLDS
# ==========================================================

@pytest.fixture
def convergence_results(convergence):
    metrics = [
        (
            "mean_incremental_NPV_EUR",
            100000.0,
            2000.0,
            0.02,
        ),
        (
            "NPV_q05_EUR",
            -20000.0,
            5000.0,
            0.25,
        ),
        (
            "NPV_q95_EUR",
            200000.0,
            5000.0,
            0.025,
        ),
        (
            "positive_incremental_share",
            0.9,
            0.01,
            0.01 / 0.9,
        ),
        (
            "mean_LCOH_EUR_MWh",
            100.0,
            2.0,
            0.02,
        ),
    ]

    records = []

    for metric, reference, error, relative in metrics:

        records.append({
            "design": "TEST_DESIGN",
            "metric": metric,
            "n_samples": convergence.REFERENCE_SIZE,
            "reference_mean": reference,
            "absolute_difference": 0.0,
            "relative_difference": 0.0,
        })

        records.append({
            "design": "TEST_DESIGN",
            "metric": metric,
            "n_samples": 10000,
            "reference_mean": reference,
            "absolute_difference": error,
            "relative_difference": relative,
        })

        records.append({
            "design": "TEST_DESIGN",
            "metric": metric,
            "n_samples": 5000,
            "reference_mean": reference,
            "absolute_difference": error * 1.1,
            "relative_difference": relative * 1.1,
        })

    return convergence.assess_stability(
        pd.DataFrame(records)
    )


def test_convergence_result_count(
    convergence_results,
):
    assert len(convergence_results) == 15


def test_reference_size_always_stable(
    convergence_results,
):
    rows = convergence_results.loc[
        convergence_results["is_reference_size"]
    ]

    assert len(rows) == 5
    assert rows["within_tolerance"].all()


@pytest.mark.parametrize(
    "metric, expected",
    [
        ("mean_incremental_NPV_EUR", 0.02),
        ("NPV_q05_EUR", 0.05),
        ("NPV_q95_EUR", 0.05),
        ("positive_incremental_share", 0.01),
        ("mean_LCOH_EUR_MWh", 0.02),
    ],
)
def test_convergence_threshold_boundary(
    convergence_results,
    metric,
    expected,
):
    row = convergence_results.loc[
        (
            convergence_results["metric"]
            == metric
        )
        & (
            convergence_results["n_samples"]
            == 10000
        )
    ].iloc[0]

    assert row[
        "normalized_error"
    ] == pytest.approx(expected)

    assert row[
        "tolerance"
    ] == pytest.approx(expected)

    assert bool(row["within_tolerance"])


def test_convergence_above_threshold_fails(
    convergence_results,
):
    rows = convergence_results.loc[
        convergence_results["n_samples"]
        == 5000
    ]

    assert len(rows) == 5
    assert not rows["within_tolerance"].any()


def test_convergence_near_zero_npv_scale(
    convergence,
):
    data = pd.DataFrame({
        "design": ["TEST", "TEST"],
        "metric": [
            "mean_incremental_NPV_EUR",
            "mean_incremental_NPV_EUR",
        ],
        "n_samples": [
            convergence.REFERENCE_SIZE,
            10000,
        ],
        "reference_mean": [0.0, 0.0],
        "absolute_difference": [0.0, 200.0],
        "relative_difference": [0.0, np.inf],
    })

    result = convergence.assess_stability(data)

    row = result.loc[
        result["n_samples"] == 10000
    ].iloc[0]

    assert row[
        "normalized_error"
    ] == pytest.approx(0.02)

    assert bool(row["within_tolerance"])


# ==========================================================
# PHASE 06: INTERPOLATION METHOD COMPARISON
# ==========================================================

@pytest.fixture
def method_comparison(history):
    data = pd.DataFrame({
        "history_psi": [5000] * 6,
        "measurement_pressure_psi": [5700] * 6,
        "rest_time_hr": [
            26.0, 26.0,
            100.0, 100.0,
            381.0, 381.0,
        ],
        "altered_radius_m": [1.0] * 6,
        "method": [
            "linear", "pchip",
            "linear", "pchip",
            "linear", "pchip",
        ],
        "productivity_ratio": [
            0.9, 0.9,
            0.8, 0.82,
            0.7, 0.7,
        ],
    })

    return history.compare_methods(data)


def test_method_comparison_record_count(
    method_comparison,
):
    pivot, summary = method_comparison

    assert len(pivot) == 3
    assert len(summary) == 1


def test_method_comparison_absolute_difference(
    method_comparison,
):
    pivot, _ = method_comparison

    np.testing.assert_allclose(
        pivot["absolute_difference"],
        [0.0, 0.02, 0.0],
        atol=1e-12,
    )


def test_method_comparison_percentage_points(
    method_comparison,
):
    pivot, _ = method_comparison

    np.testing.assert_allclose(
        pivot["difference_percentage_points"],
        [0.0, 2.0, 0.0],
        atol=1e-12,
    )


def test_method_comparison_mean(
    method_comparison,
):
    _, summary = method_comparison

    assert summary.iloc[0][
        "mean_difference_pp"
    ] == pytest.approx(
        2.0 / 3.0,
        abs=1e-12,
    )


def test_method_comparison_maximum(
    method_comparison,
):
    _, summary = method_comparison

    assert summary.iloc[0][
        "max_difference_pp"
    ] == pytest.approx(
        2.0,
        abs=1e-12,
    )


# ==========================================================
# PHASE 02: MATCHED-PRESSURE EXPERIMENTAL COMPARISON
# ==========================================================

@pytest.fixture
def protocol_data(project_root):
    path = (
        project_root
        / "data"
        / "public"
        / "permeability_observations.csv"
    )

    return pd.read_csv(path)


@pytest.fixture
def protocol_results(
    protocol,
    protocol_data,
    monkeypatch,
    tmp_path,
):
    # Redirect generated files to a temporary directory.
    # Existing scientific outputs must not be overwritten.

    monkeypatch.setattr(
        protocol,
        "OUTPUT",
        tmp_path,
    )

    return protocol.compare_at_equal_pressure(
        protocol_data.copy()
    )


def test_protocol_comparison_count(
    protocol_results,
):
    comparison, summary, selected, checks = (
        protocol_results
    )

    assert len(comparison) == 72
    assert len(summary) == 9
    assert len(selected) == 9


def test_protocol_internal_checks(
    protocol_results,
):
    _, _, _, checks = protocol_results

    assert len(checks) == 6
    assert all(checks.values())


def test_protocol_baseline_ratios(
    protocol_results,
):
    comparison, _, _, _ = protocol_results

    baseline = comparison.loc[
        comparison["stage"] == "initial_loading"
    ]

    assert len(baseline) == 8

    np.testing.assert_allclose(
        baseline["k_ratio"],
        1.0,
        atol=1e-12,
    )

    np.testing.assert_allclose(
        baseline["k_loss_pct"],
        0.0,
        atol=1e-12,
    )


def test_protocol_ratio_identity(
    protocol_results,
):
    comparison, _, _, _ = protocol_results

    expected = (
        comparison["permeability_mD"]
        / comparison["k_initial_mD"]
    )

    np.testing.assert_allclose(
        comparison["k_ratio"],
        expected,
        atol=1e-12,
    )


def test_protocol_loss_identity(
    protocol_results,
):
    comparison, _, _, _ = protocol_results

    expected = (
        100.0
        * (1.0 - comparison["k_ratio"])
    )

    np.testing.assert_allclose(
        comparison["k_loss_pct"],
        expected,
        atol=1e-12,
    )


def test_protocol_log_ratio_identity(
    protocol_results,
):
    comparison, _, _, _ = protocol_results

    np.testing.assert_allclose(
        comparison["log_k_ratio"],
        np.log(comparison["k_ratio"]),
        atol=1e-12,
    )


def test_protocol_reference_7000psi(
    protocol_results,
):
    _, _, selected, _ = protocol_results

    row = selected.loc[
        selected["stage"] == "7000psi_loading"
    ]

    assert len(row) == 1

    assert row.iloc[0][
        "permeability_mD"
    ] == pytest.approx(0.445)

    assert row.iloc[0][
        "k_ratio"
    ] == pytest.approx(
        0.445 / 0.822,
        abs=1e-12,
    )


def test_protocol_reference_730h_recovery(
    protocol_results,
):
    _, _, selected, _ = protocol_results

    row = selected.loc[
        (
            selected["stage"]
            == "rest_after_7000psi"
        )
        & (
            selected["rest_time_hr"] == 730
        )
    ]

    assert len(row) == 1

    assert row.iloc[0][
        "permeability_mD"
    ] == pytest.approx(0.589)

    assert row.iloc[0][
        "k_loss_pct"
    ] == pytest.approx(
        100.0 * (1.0 - 0.589 / 0.822),
        abs=1e-12,
    )


def test_protocol_duplicate_baseline_rejected(
    protocol,
    protocol_data,
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(
        protocol,
        "OUTPUT",
        tmp_path,
    )

    baseline = protocol_data.loc[
        protocol_data["stage"]
        == "initial_loading"
    ].iloc[[0]]

    data = pd.concat(
        [protocol_data, baseline],
        ignore_index=True,
    )

    with pytest.raises(ValueError):
        protocol.compare_at_equal_pressure(data)


def test_protocol_missing_baseline_rejected(
    protocol,
    protocol_data,
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(
        protocol,
        "OUTPUT",
        tmp_path,
    )

    index = protocol_data.loc[
        protocol_data["stage"]
        == "initial_loading"
    ].index[0]

    data = protocol_data.drop(index=index)

    with pytest.raises(ValueError):
        protocol.compare_at_equal_pressure(data)


def test_protocol_unmatched_pressure_rejected(
    protocol,
    protocol_data,
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(
        protocol,
        "OUTPUT",
        tmp_path,
    )

    data = protocol_data.copy()

    index = data.loc[
        data["stage"] != "initial_loading"
    ].index[0]

    data.loc[index, "pressure_psi"] = 9999

    with pytest.raises(ValueError):
        protocol.compare_at_equal_pressure(data)


# ==========================================================
# END OF TEST MODULE
# ==========================================================
