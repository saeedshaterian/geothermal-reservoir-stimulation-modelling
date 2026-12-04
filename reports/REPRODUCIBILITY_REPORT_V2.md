# Computational Reproducibility and Software Verification Report

## Laboratory-Informed Near-Wellbore Flow Modelling and Risk-Based Techno-Economic Assessment of Tight Geothermal Reservoir Stimulation

**Author:** Saeed Shaterian Bidgoli  
**Date:** 3 December 2026  
**Report version:** 2.0  
**Audit revision:** 2.1  
**Project:** geothermal-reservoir-stimulation-modelling  
**Status:** Computational Reproduction Passed

---

## 1. Executive Summary

This report documents the computational reproducibility and software verification of a laboratory-informed geothermal reservoir stimulation modelling framework.

The complete scientific workflow was reproduced in a newly created, isolated Python environment using a predefined set of source files, publicly releasable experimental permeability observations, and pinned software dependencies.

All 470 software tests passed in both the original development environment and the cleanroom reproduction environment.

All 43 predefined scientific output files matched their original counterparts numerically and at the uncompressed content level.

These results establish computational reproducibility within the investigated software configuration and modelling assumptions. They do not establish independent experimental or field-scale validation.

## 2. Experimental Data Provenance

The modelling framework uses permeability observations derived from the author's 2017 MSc research in petroleum engineering.

The experimental dataset contains:

- 72 permeability observations;
- One carbonate limestone specimen, identified as B9;
- Eight hydrostatic measurement-pressure levels;
- Two historical loading-pressure levels of 5,000 and 7,000 psi;
- Nine experimental stage and recovery-time combinations.

The dataset was reconciled against historical source records before being incorporated into the standalone modelling workflow.

Porosity, pore-volume and compressibility variables were excluded from the present framework because their historical column definitions require further reconciliation.

The public permeability dataset has the following SHA-256 checksum:

`748e4376f47ca2e90be1f1fd2a3abca7898561d84a810daff1c747a1f3556bab`

Historical hydrostatic loading pressure and permeability measurement pressure are treated as distinct experimental quantities.

## 3. Cleanroom Preparation

A second cleanroom reproduction environment was created independently of the original project's installed packages and generated scientific outputs.

The reproduction package contained:

| Component | Quantity |
|---|---:|
| Scientific and audit scripts | 11 |
| Test source files | 12 |
| Public data files | 3 |
| Project configuration and documentation files | 4 |
| Total transferred files | 30 |
| Total transferred bytes | 316,606 |
| Python source files verified | 23 |
| Pinned dependencies | 20 |

All 18 cleanroom preparation checks passed.

Private datasets, historical raw-data archives, existing virtual environments and previously generated scientific outputs were excluded.

The output directories were empty before scientific reproduction.

## 4. Software Environment

The reproduction environment used Python 3.12.10 on Windows with an isolated virtual environment.

Access to globally installed Python packages was disabled through the virtual environment configuration.

The principal software dependencies were:

| Package | Version |
|---|---|
| Python | 3.12.10 |
| NumPy | 2.5.5 |
| pandas | 3.1.2 |
| SciPy | 1.18.1 |
| Matplotlib | 3.11.2 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| coverage | 7.18.0 |
| Pillow | 13.0.0 |

The complete dependency configuration is recorded in `requirements-lock.txt`.

## 5. Scientific Workflow

The reproduced scientific workflow comprised ten computational stages:

1. Experimental protocol audit.
2. Analytical radial-flow benchmarking.
3. Finite-volume radial-flow solution.
4. Extended numerical verification.
5. Permeability-history integration.
6. Geothermal thermal-performance assessment.
7. Techno-economic assessment.
8. Global sensitivity and uncertainty analysis.
9. Statistical convergence assessment.
10. Multi-objective Pareto optimization.

The computational workload included:

| Computational component | Evaluations |
|---|---:|
| Analytical radial-flow benchmark cases | 36 |
| Principal finite-volume simulations | 144 |
| Extended numerical simulations | 384 |
| Permeability-history FVM cross-checks | 192 |
| Thermal scenarios | 16,200 |
| Deterministic economic scenarios | 34,992 |
| Global uncertainty design evaluations | 240,000 |
| Statistical convergence design evaluations | 780,000 |
| Pareto design evaluations | 260,000 |

The uncertainty, convergence and Pareto stages collectively involved 1,280,000 design evaluations.

This is a cumulative computational workload, not a count of unique simulations. Some evaluations overlap between stages.

## 6. Software Verification

The software verification suite was progressively expanded from 145 to 470 tests.

The final test suite covers:

- Experimental dataset integrity;
- Analytical radial-flow relationships;
- Hydraulic resistance and skin-factor calculations;
- Finite-volume numerical solutions;
- Mass conservation and mesh convergence;
- Permeability-history processing;
- Recovery-curve interpolation;
- Thermal-performance calculations;
- Discounted cash-flow calculations;
- Economic payback calculations;
- Uncertainty sampling;
- Hydraulic inverse relationships;
- Sensitivity analysis;
- Pareto dominance and optimization;
- Statistical convergence;
- Selected invalid-input and limiting-case behaviour.

The final software verification results were:

| Environment | Passed | Failed |
|---|---:|---:|
| Original development environment | 470 | 0 |
| Cleanroom V2 | 470 | 0 |

The same test suite was executed in both environments. These results should not be interpreted as 940 distinct tests.

## 7. Code Coverage Assessment

A function-level coverage audit identified 88 functions, including 53 classified as potential scientific functions.

| Metric | Original | Cleanroom V2 |
|---|---:|---:|
| Potential scientific functions | 53 | 53 |
| Scientific executable lines | 651 | 651 |
| Covered scientific lines | 428 | 428 |
| Scientific line coverage | 65.75% | 65.75% |
| Aggregate combined coverage | 25% | 33% |

The difference in aggregate coverage arises from differences in the included source-file inventory, particularly the exclusion of historical audit scripts from the cleanroom environment.

The scientific-function coverage summary matched between the two environments.

The scientific-function classification is heuristic. Coverage measures execution of source code and does not independently establish the scientific correctness of every executed statement.

## 8. Numerical Regression Methodology

A fixed manifest of 43 scientific output files was used for the final numerical regression audit.

The manifest included outputs from Phases 02–09, Phase 10D, Phase 10E and the reconciled processed permeability dataset.

The comparison procedure evaluated:

- File availability;
- Dataset dimensions;
- Column and row ordering;
- Numerical and non-numerical values;
- Stored-file SHA-256 checksums;
- Uncompressed-content SHA-256 checksums;
- Scientific-function coverage summaries.

Numerical comparisons used:

- Relative tolerance: 1 × 10⁻¹⁰;
- Absolute tolerance: 1 × 10⁻⁸.

Data-type equality was not required by the numerical comparison procedure.

The initial regression audit selected historical project audit files in addition to scientific outputs. This produced an inventory mismatch without numerical discrepancies in the 43 scientific files.

Audit revision 2.1 corrected the scope using an explicit scientific output manifest. Historical audit files were retained outside the comparison scope.

## 9. Final Numerical Regression Results

| Verification metric | Result |
|---|---:|
| Expected scientific files | 43 |
| Original scientific files available | 43 |
| Reproduced scientific files available | 43 |
| Numerically matched files | 43 |
| Failed comparisons | 0 |
| Missing files | 0 |
| Stored-file checksum matches | 42 |
| Uncompressed-content checksum matches | 43 |
| Function coverage comparison | PASSED |
| Final regression checks | 6/6 |

All 43 scientific outputs were reproduced with identical content, including the decompressed content of the compressed simulation-results file.

The single stored-file checksum difference concerns a compressed file. Its uncompressed content matched exactly. The specific compression-metadata difference was not separately investigated.

Nineteen historical or provenance-related CSV files in the original project were explicitly outside the final scientific comparison scope.

**Final status: CLEANROOM V2 REGRESSION PASSED.**

## 10. Representative Reproduced Scientific Results

| Parameter | Reproduced value |
|---|---:|
| Reference permeability | 0.822 mD |
| Baseline volumetric flow | 43.089463 m³/day |
| Baseline thermal power | 166.772183 kW |
| Baseline pumping power | 3.324804 kW |
| Annual thermal energy | 1,314.831888 MWh |
| Baseline project NPV | −884,420.8329 EUR |
| Baseline LCOH | 133.4933 EUR/MWh |

Under the assumed uncertainty distributions, the stimulation design with a fivefold permeability enhancement and a one-metre altered-zone radius achieved the highest mean incremental NPV among the investigated designs.

Its reproduced mean incremental NPV was approximately EUR 139,372.08 under the constant-pressure operating scenario.

The positive incremental NPV share was 92.78%, conditional on the assumed parameter distributions.

This result does not represent an empirically established probability of field-scale economic success.

## 11. Statistical Robustness

Statistical convergence was investigated using six sample sizes ranging from 500 to 20,000 and five random seeds.

All 20 selected stability metrics satisfied their predefined tolerances at the 10,000-sample resolution relative to the 20,000-sample reference.

The fivefold permeability-enhancement design retained the highest mean incremental NPV among the four convergence-study designs across all 30 sample-size and seed combinations.

The convergence thresholds remain exploratory, and the 20,000-sample reference is not an exact statistical solution.

## 12. Supporting Audit Evidence

The following machine-readable records support the reproducibility assessment:

- `outputs/phase15/cleanroom_v2_preparation_report.json`
- `outputs/phase15/cleanroom_v2_file_manifest.csv`
- `outputs/phase15/cleanroom_v2_syntax_audit.csv`
- `outputs/phase15/cleanroom_v2_regression_scope.json`
- `outputs/phase15/cleanroom_v2_numerical_regression.csv`
- `outputs/phase15/cleanroom_v2_numerical_regression_report.json`
- `outputs/phase14/function_coverage_summary.csv`
- `outputs/phase14/function_coverage_audit.csv`
- `outputs/phase14/coverage_470_tests.json`

Historical audit evidence is retained separately from the final scientific output manifest.

## 13. Limitations

The following limitations remain:

1. The experimental permeability dataset represents a single carbonate specimen.
2. The analytical and numerical hydraulic models use simplified radial-flow assumptions.
3. Laboratory permeability changes are not independently calibrated against geothermal field-scale stimulation measurements.
4. Thermal calculations do not resolve transient reservoir heat depletion or thermal breakthrough.
5. Pumping-energy calculations use simplified pressure-loss assumptions.
6. Economic parameters and uncertainty distributions are scenario-based rather than site-calibrated.
7. The statistical analysis does not establish real-world probability distributions.
8. Scientific-function line coverage is incomplete.
9. The final cleanroom reproduction was conducted within the author's computing environment rather than by an independent third party.
10. The final regression scope covers selected scientific CSV outputs rather than every generated figure, report and intermediate artifact.
11. Independent field-scale validation remains outstanding.

## 14. Conclusion

The laboratory-informed geothermal reservoir stimulation modelling framework has successfully completed its second cleanroom computational reproduction.

The final verification evidence includes:

- 18 successful cleanroom preparation checks;
- 470 successful software tests in each of two environments;
- 43 numerically matching scientific output files;
- 43 matching uncompressed scientific output contents;
- Six successful final regression checks;
- Identical scientific-function coverage summaries.

The framework is therefore computationally reproducible within the documented configuration and assumptions.

The next research priorities are comprehensive literature verification, external experimental and field-data acquisition, model calibration, independent validation and scientific manuscript development.

---

**Computational reproducibility:** PASSED

**Software verification:** PASSED

**Numerical regression:** PASSED

**Independent third-party replication:** NOT COMPLETED

**External field-scale validation:** NOT COMPLETED