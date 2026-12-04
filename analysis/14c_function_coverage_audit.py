
from pathlib import Path
import ast
import json

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

COVERAGE_FILE = ROOT / "coverage.json"

OUTPUT = ROOT / "outputs" / "phase14"

CORE_PHASES = {
    "02", "03", "04", "05",
    "06", "07", "08", "09",
    "10d", "10e",
}


def classify_function(name):
    name = name.lower()

    if any(
        token in name
        for token in [
            "figure", "plot", "visualiz"
        ]
    ):
        return "visualization"

    if name == "main":
        return "workflow"

    if name.startswith((
        "save_", "write_", "print_",
        "export_", "report_",
    )):
        return "reporting"

    if name.startswith((
        "verify", "validate", "check",
        "test_", "run_verification",
    )):
        return "verification"

    if name.startswith((
        "load_", "read_", "prepare_",
        "reconcile_", "inventory_",
    )):
        return "data_processing"

    return "scientific_candidate"


def audit_functions():
    coverage = json.loads(
        COVERAGE_FILE.read_text(
            encoding="utf-8"
        )
    )

    records = []

    for filename, details in coverage["files"].items():

        relative = Path(
            filename.replace("\\", "/")
        )

        source = ROOT / relative

        phase = source.name.split("_")[0]

        if phase not in CORE_PHASES:
            continue

        if not source.is_file():
            raise FileNotFoundError(source)

        tree = ast.parse(
            source.read_text(
                encoding="utf-8-sig"
            )
        )

        executed = set(
            details.get("executed_lines", [])
        )

        missing = set(
            details.get("missing_lines", [])
        )

        executable = executed | missing

        for node in tree.body:

            if not isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                continue

            start = node.lineno
            end = node.end_lineno

            # Exclude the function declaration itself.
            # Importing a function does not mean that
            # its body has been tested.

            function_lines = {
                line
                for line in executable
                if start < line <= end
            }

            covered = function_lines & executed

            uncovered = function_lines & missing

            total = len(function_lines)

            percentage = (
                100.0 * len(covered) / total
                if total
                else None
            )

            records.append({
                "phase": phase,
                "file": source.name,
                "function": node.name,
                "category": classify_function(
                    node.name
                ),
                "start_line": start,
                "end_line": end,
                "executable_lines": total,
                "covered_lines": len(covered),
                "missing_lines": len(uncovered),
                "line_coverage_pct": percentage,
                "uncovered_line_numbers": ",".join(
                    str(line)
                    for line in sorted(uncovered)
                ),
            })

    return pd.DataFrame(records)


def main():
    OUTPUT.mkdir(
        parents=True,
        exist_ok=True,
    )

    results = audit_functions()

    if results.empty:
        raise RuntimeError(
            "No scientific functions found."
        )

    results.to_csv(
        OUTPUT / "function_coverage_audit.csv",
        index=False,
    )

    summary = results.groupby(
        "category",
        as_index=False,
    ).agg(
        functions=("function", "count"),
        executable_lines=("executable_lines", "sum"),
        covered_lines=("covered_lines", "sum"),
        missing_lines=("missing_lines", "sum"),
    )

    summary["weighted_line_coverage_pct"] = (
        100.0
        * summary["covered_lines"]
        / summary["executable_lines"]
    )

    summary.to_csv(
        OUTPUT / "function_coverage_summary.csv",
        index=False,
    )

    candidates = results.loc[
        (
            results["category"]
            == "scientific_candidate"
        )
        & (results["missing_lines"] > 0)
    ].sort_values(
        ["line_coverage_pct", "missing_lines"],
        ascending=[True, False],
    )

    candidates.to_csv(
        OUTPUT / "scientific_coverage_gaps.csv",
        index=False,
    )

    print("=" * 75)
    print("SCIENTIFIC FUNCTION COVERAGE AUDIT")
    print("=" * 75)

    print(
        f"\nFunctions audited: {len(results)}"
    )

    print("\nCOVERAGE BY CATEGORY")

    print(
        summary.to_string(
            index=False,
            float_format=lambda x: f"{x:.2f}",
        )
    )

    columns = [
        "phase",
        "function",
        "executable_lines",
        "covered_lines",
        "missing_lines",
        "line_coverage_pct",
    ]

    print("\nSCIENTIFIC COVERAGE GAPS")

    print(
        candidates[columns].to_string(
            index=False,
            float_format=lambda x: f"{x:.2f}",
        )
    )

    print("\nOUTPUT:", OUTPUT)

    print(
        "\nNOTE: Categories are heuristic."
        "\nManual scientific review is required."
        "\nFunction coverage is line-based,"
        " not branch-based."
    )


if __name__ == "__main__":
    main()
