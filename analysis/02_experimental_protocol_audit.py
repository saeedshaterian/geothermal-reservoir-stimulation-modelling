
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd


# ==========================================================
# CONFIGURATION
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

OUTPUT = PROJECT / "outputs/phase02"

OUTPUT.mkdir(parents=True, exist_ok=True)

KEYS = [
    "sample",
    "stage",
    "pressure_psi",
    "rest_time_hr",
]

REQUIRED_COLUMNS = KEYS + [
    "permeability_mD",
]

EXPECTED_PRESSURES = {
    800, 1500, 2200, 2900,
    3600, 4300, 5000, 5700,
}

EXPECTED_GROUPS = {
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

REFERENCE_PRESSURE_PSI = 5700


# ==========================================================
# FILE INTEGRITY
# ==========================================================

def sha256_file(path):

    hasher = hashlib.sha256()

    with path.open("rb") as file:

        for chunk in iter(
            lambda: file.read(65536),
            b"",
        ):

            hasher.update(chunk)

    return hasher.hexdigest()


# ==========================================================
# LOCAL DATA LOADING
# ==========================================================

def load_local_dataset():

    print("\nLOCAL DATASET INTEGRITY")
    print("=" * 75)

    if not DATA.is_file():

        raise FileNotFoundError(DATA)

    if not PROVENANCE.is_file():

        raise FileNotFoundError(PROVENANCE)

    metadata = json.loads(
        PROVENANCE.read_text(
            encoding="utf-8"
        )
    )

    actual_hash = sha256_file(DATA)

    if actual_hash != metadata["dataset_sha256"]:

        raise ValueError(
            "Dataset SHA-256 mismatch."
        )

    df = pd.read_csv(DATA)

    missing_columns = (
        set(REQUIRED_COLUMNS)
        - set(df.columns)
    )

    if missing_columns:

        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    df = df[REQUIRED_COLUMNS].copy()

    print("Dataset:", DATA)
    print("Records:", len(df))
    print("SHA-256:", actual_hash)
    print("Dataset integrity: PASSED")

    return df, metadata, actual_hash


# ==========================================================
# EXPERIMENTAL PROTOCOL AUDIT
# ==========================================================

def audit_experimental_protocol(df):

    print("\nEXPERIMENTAL PROTOCOL AUDIT")
    print("=" * 75)

    actual_groups = set(
        df[
            ["stage", "rest_time_hr"]
        ].itertuples(
            index=False,
            name=None,
        )
    )

    checks = {

        "expected_record_count": (
            len(df) == 72
        ),

        "unique_experimental_keys": (
            not df.duplicated(KEYS).any()
        ),

        "no_missing_values": (
            not df.isna().any().any()
        ),

        "finite_permeability": (
            np.isfinite(
                df["permeability_mD"]
            ).all()
        ),

        "positive_permeability": (
            (df["permeability_mD"] > 0).all()
        ),

        "expected_sample": (
            set(df["sample"]) == {"B9"}
        ),

        "expected_measurement_pressures": (
            set(df["pressure_psi"])
            == EXPECTED_PRESSURES
        ),

        "expected_stage_time_groups": (
            actual_groups == EXPECTED_GROUPS
        ),

        "complete_pressure_grid": (
            df.groupby(
                ["stage", "rest_time_hr"]
            )["pressure_psi"]
            .nunique()
            .eq(8)
            .all()
        ),

        "nonnegative_rest_times": (
            (df["rest_time_hr"] >= 0).all()
        ),

        "finite_measurement_pressures": (
            np.isfinite(
                df["pressure_psi"]
            ).all()
        ),

        "finite_rest_times": (
            np.isfinite(
                df["rest_time_hr"]
            ).all()
        ),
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
            "Experimental protocol audit failed."
        )

    rows = []

    for stage, group in df.groupby(
        "stage",
        sort=False,
    ):

        print(f"\nSTAGE: {stage}")
        print("Records:", len(group))

        for time, subgroup in group.groupby(
            "rest_time_hr"
        ):

            pressure_grid = sorted(
                subgroup[
                    "pressure_psi"
                ].unique()
            )

            print(
                f"Time = {time} h | "
                f"Records = {len(subgroup)} | "
                f"Pressure levels = {pressure_grid}"
            )

            rows.append({

                "stage": stage,

                "rest_time_hr": time,

                "records": len(subgroup),

                "unique_pressure_levels": (
                    len(pressure_grid)
                ),

                "pressure_grid_psi": json.dumps(
                    [
                        float(p)
                        for p in pressure_grid
                    ]
                ),
            })

    grid = pd.DataFrame(rows)

    grid.to_csv(
        OUTPUT
        / "experimental_protocol_grid.csv",
        index=False,
    )

    return grid, checks


# ==========================================================
# MATCHED-PRESSURE COMPARISON
# ==========================================================

def compare_at_equal_pressure(df):

    print("\nMATCHED-PRESSURE COMPARISON")
    print("=" * 75)

    baseline = df.loc[
        df["stage"] == "initial_loading",
        [
            "sample",
            "pressure_psi",
            "permeability_mD",
        ],
    ].copy()

    baseline = baseline.rename(
        columns={
            "permeability_mD": "k_initial_mD",
        }
    )

    keys = [
        "sample",
        "pressure_psi",
    ]

    if baseline.duplicated(keys).any():

        raise ValueError(
            "Baseline pressure keys are not unique."
        )

    if len(baseline) != 8:

        raise ValueError(
            "Unexpected baseline record count."
        )

    comparison = df.merge(
        baseline,
        on=keys,
        how="left",
        validate="many_to_one",
        indicator=True,
    )

    unmatched = comparison.loc[
        comparison["_merge"] != "both"
    ]

    print("Unmatched records:", len(unmatched))

    if not unmatched.empty:

        raise ValueError(
            "Unmatched baseline pressure records."
        )

    comparison["k_ratio"] = (
        comparison["permeability_mD"]
        / comparison["k_initial_mD"]
    )

    comparison["k_loss_pct"] = (
        100.0
        * (1.0 - comparison["k_ratio"])
    )

    comparison["log_k_ratio"] = np.log(
        comparison["k_ratio"]
    )

    baseline_rows = comparison.loc[
        comparison["stage"]
        == "initial_loading"
    ]

    checks = {

        "all_records_matched": (
            len(comparison) == len(df)
            and unmatched.empty
        ),

        "positive_permeability_ratios": (
            (comparison["k_ratio"] > 0).all()
        ),

        "finite_permeability_ratios": (
            np.isfinite(
                comparison["k_ratio"]
            ).all()
        ),

        "baseline_ratios_equal_one": (
            np.allclose(
                baseline_rows["k_ratio"],
                1.0,
                rtol=0.0,
                atol=1e-12,
            )
        ),

        "baseline_losses_equal_zero": (
            np.allclose(
                baseline_rows["k_loss_pct"],
                0.0,
                rtol=0.0,
                atol=1e-12,
            )
        ),

        "finite_log_permeability_ratios": (
            np.isfinite(
                comparison["log_k_ratio"]
            ).all()
        ),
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
            "Matched-pressure verification failed."
        )

    comparison = comparison.drop(
        columns=["_merge"]
    )

    comparison.to_csv(
        OUTPUT
        / "matched_pressure_comparison.csv",
        index=False,
    )

    summary = comparison.groupby(
        ["stage", "rest_time_hr"],
        sort=False,
    ).agg(

        records=("k_ratio", "size"),

        matched_records=("k_ratio", "count"),

        k_ratio_mean=("k_ratio", "mean"),

        k_ratio_min=("k_ratio", "min"),

        k_ratio_max=("k_ratio", "max"),

        k_loss_mean_pct=("k_loss_pct", "mean"),

    ).reset_index()

    print("\nSTAGE AND TIME SUMMARY")

    print(
        summary.round(6)
        .to_string(index=False)
    )

    summary.to_csv(
        OUTPUT
        / "matched_pressure_summary.csv",
        index=False,
    )

    selected = comparison.loc[
        np.isclose(
            comparison["pressure_psi"],
            REFERENCE_PRESSURE_PSI,
        ),
        [
            "stage",
            "rest_time_hr",
            "permeability_mD",
            "k_initial_mD",
            "k_ratio",
            "k_loss_pct",
        ],
    ].copy()

    if len(selected) != 9:

        raise ValueError(
            "Unexpected reference-pressure record count."
        )

    print("\nDETAILED RESULTS AT 5700 PSI")

    print(
        selected.round(6)
        .to_string(index=False)
    )

    selected.to_csv(
        OUTPUT
        / "comparison_at_5700psi.csv",
        index=False,
    )

    return (
        comparison,
        summary,
        selected,
        checks,
    )


# ==========================================================
# HISTORICAL REGRESSION VERIFICATION
# ==========================================================

def verify_historical_results(
    grid,
    comparison,
    summary,
    selected,
):

    print("\nHISTORICAL REGRESSION VERIFICATION")
    print("=" * 75)

    archive = (
        PROJECT
        / "data/private/provenance_archive"
        / "outputs/phase02"
    )

    if not archive.exists():

        print(
            "Historical regression: SKIPPED "
            "(private archive not available)."
        )

        return {}



    comparisons = {

        "protocol_grid": (
            grid,
            "experimental_protocol_grid.csv",
        ),

        "matched_pressure_records": (
            comparison,
            "matched_pressure_comparison.csv",
        ),

        "stage_summary": (
            summary,
            "matched_pressure_summary.csv",
        ),

        "reference_pressure_results": (
            selected,
            "comparison_at_5700psi.csv",
        ),
    }

    results = {}

    for name, (
        current,
        filename,
    ) in comparisons.items():

        historical_path = archive / filename

        if not historical_path.is_file():

            raise FileNotFoundError(
                historical_path
            )

        historical = pd.read_csv(
            historical_path
        )

        columns = list(current.columns)

        missing = (
            set(columns)
            - set(historical.columns)
        )

        if missing:

            raise ValueError(
                f"{name}: missing historical "
                f"columns {missing}"
            )

        historical = historical[
            columns
        ].copy()

        current = current[
            columns
        ].copy()

        sort_keys = [
            column
            for column in KEYS
            if column in columns
        ]

        if sort_keys:

            historical = (
                historical.sort_values(
                    sort_keys
                ).reset_index(drop=True)
            )

            current = (
                current.sort_values(
                    sort_keys
                ).reset_index(drop=True)
            )

        pd.testing.assert_frame_equal(
            historical,
            current,
            check_dtype=False,
            check_exact=False,
            rtol=1e-12,
            atol=1e-12,
        )

        results[name] = True

        print(f"{name}: PASSED")

    return results


# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 75)
    print("GEOTHERMAL RESERVOIR STIMULATION MODELLING")
    print("PHASE 02: INDEPENDENT EXPERIMENTAL PROTOCOL AUDIT")
    print("=" * 75)

    df, metadata, dataset_hash = (
        load_local_dataset()
    )

    grid, protocol_checks = (
        audit_experimental_protocol(df)
    )

    (
        comparison,
        summary,
        selected,
        comparison_checks,
    ) = compare_at_equal_pressure(df)

    historical_checks = (
        verify_historical_results(
            grid,
            comparison,
            summary,
            selected,
        )
    )

    checks = {
        "dataset_sha256_verified": True,
        **protocol_checks,
        **comparison_checks,
        **historical_checks,
    }

    checks = {
        name: bool(passed)
        for name, passed in checks.items()
    }

    report = {

        "phase": "02",

        "audit_type": (
            "Independent permeability protocol audit"
        ),

        "records": len(df),

        "samples": df["sample"].nunique(),

        "measurement_pressure_levels": (
            df["pressure_psi"].nunique()
        ),

        "stage_time_groups": len(grid),

        "matched_pressure_records": (
            len(comparison)
        ),

        "reference_pressure_psi": (
            REFERENCE_PRESSURE_PSI
        ),

        "dataset_sha256": dataset_hash,

        "external_repository_required": False,

        "historical_regression_executed": bool(historical_checks),

        "historical_regression_verified": (
            all(historical_checks.values()) if historical_checks else None
        ),

        "redistribution_permission": (
            metadata["redistribution_permission"]
        ),

        "excluded_properties": [
            "porosity",
            "pore_volume",
            "pore_compressibility",
        ],

        "checks": checks,

        "all_checks_passed": (
            all(checks.values())
        ),

        "limitations": [

            "Single carbonate sample B9.",

            "Laboratory hydrostatic measurement "
            "pressure is distinct from historical "
            "loading pressure.",

            "Hydrostatic measurement pressure is "
            "not interpreted as effective stress "
            "or reservoir pore pressure.",

            "Loading stages at zero recorded rest "
            "time are not recovery measurements.",

            "Porosity-related properties remain "
            "excluded pending original source-table "
            "verification.",

            "Historical regression demonstrates "
            "computational consistency, not independent "
            "experimental validation.",
        ],
    }

    report_path = (
        OUTPUT / "protocol_audit_report.json"
    )

    report_path.write_text(
        json.dumps(
            report,
            indent=4,
            allow_nan=False,
            default=lambda x: (
                x.item()
                if isinstance(x, np.generic)
                else str(x)
            ),
        ),
        encoding="utf-8",
    )

    print("\nAUDIT SUMMARY")
    print("=" * 75)

    print("Records:", len(df))
    print("Samples:", df["sample"].nunique())

    print(
        "Measurement pressures:",
        df["pressure_psi"].nunique(),
    )

    print("Stage-time groups:", len(grid))

    print(
        "Matched pressure records:",
        len(comparison),
    )

    print(
        "Historical regression checks:",
        len(historical_checks),
    )

    print("Total verification checks:", len(checks))

    print(
        "All checks passed:",
        all(checks.values()),
    )

    print("External repository required: False")
    print("Porosity calculations: EXCLUDED")
    print("Dataset source: PUBLIC")
    print("Historical regression:", "PASSED" if historical_checks else "SKIPPED")

    print("\nOUTPUT:", OUTPUT)

    print("=" * 75)
    print("PHASE 02 COMPLETED")
    print("=" * 75)


if __name__ == "__main__":

    main()
