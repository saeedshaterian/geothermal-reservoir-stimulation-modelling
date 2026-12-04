
# Scientific Verification, Validation and Reproducibility

**Project:** Laboratory-Informed Near-Wellbore Flow Modelling and Risk-Based Techno-Economic Assessment of Tight Geothermal Reservoir Stimulation

**Author:** Saeed Shaterian Bidgoli

**Document version:** 1.0

**Date:** December 2026

## 1. Purpose

This document summarizes the verification, validation and computational reproducibility evidence supporting the current research framework.

It distinguishes mathematical consistency, numerical verification, software testing, computational reproduction and external physical validation.

These activities address different scientific questions and must not be interpreted as interchangeable forms of evidence.

## 2. Verification and Validation Framework

| Assessment category | Principal question |
|---|---|
| Data verification | Are the experimental inputs internally consistent? |
| Analytical verification | Are the mathematical formulations mutually consistent? |
| Numerical verification | Does the numerical solver reproduce the governing mathematical model? |
| Software verification | Does the implementation satisfy documented test cases? |
| Statistical convergence | Are selected uncertainty metrics stable with increasing sample size? |
| Computational reproduction | Can the documented workflow regenerate the scientific outputs? |
| Physical validation | Does the model adequately represent independently observed physical behaviour? |

The current framework provides evidence for the first six categories.

Independent external physical validation remains outstanding.

## 3. Experimental Data Integrity

The reconciled experimental dataset contains:

- 72 permeability observations.
- One carbonate limestone specimen.
- Eight measurement-pressure levels.
- Two historical loading pressures.
- Nine experimental stage/time combinations.

Historical dataset versions were compared using common experimental identifiers.

The permeability observations were reconciled across the investigated versions.

The public dataset excludes unresolved porosity, pore-volume and compressibility definitions.

The dataset is available at:

`data/public/permeability_observations.csv`

The corresponding SHA-256 checksum is:

```text
748e4376f47ca2e90be1f1fd2a3abca7898561d84a810daff1c747a1f3556bab
```

The checksum supports file-integrity verification.

It does not independently establish the accuracy of the original laboratory measurements.

## 4. Analytical Hydraulic Verification

The analytical hydraulic framework uses two equivalent formulations:

1. Hawkins-type skin-factor representation.
2. Explicit two-zone radial hydraulic resistance.

The verification programme investigates permeability reduction, permeability enhancement, altered-zone radius and limiting-case behaviour.

Thirty-six analytical benchmark combinations were evaluated.

The maximum reported relative difference between the equivalent analytical formulations was approximately:

$$
6.96\times10^{-16}
$$

This agreement is consistent with floating-point numerical precision.

The benchmark establishes mathematical consistency between the implemented formulations under their common assumptions.

It does not establish physical validity for arbitrary reservoir configurations.

## 5. Principal Finite-Volume Verification

The principal numerical verification programme contains 144 finite-volume simulations.

The investigated mesh sizes are:

20, 40, 80, 160, 320 and 640 cells.

Two transmissibility formulations are compared:

- Conventional radial face-area discretization.
- Logarithmically integrated radial resistance.

Verification metrics include:

- Relative flow-rate error.
- Pressure-profile error.
- Global mass conservation.
- Local conservation residuals.
- Pressure monotonicity.
- Observed numerical convergence order.

All seven principal numerical verification checks passed.

## 6. Mesh-Convergence Assessment

Representative maximum relative flow-rate errors for the conventional radial discretization are:

| Number of cells | Maximum relative flow-rate error |
|---:|---:|
| 20 | 7.793931e-3 |
| 40 | 1.907778e-3 |
| 80 | 4.774227e-4 |
| 160 | 1.183266e-4 |
| 320 | 2.962491e-5 |
| 640 | 7.379711e-6 |

The observed convergence orders were approximately between 1.998 and 2.004 in the principal benchmark configurations.

The results support approximately second-order convergence for the investigated conventional discretization.

This conclusion is restricted to the documented radial-flow problem and numerical configuration.

## 7. Logarithmically Integrated Transmissibility

The logarithmically integrated formulation evaluates radial hydraulic resistance using the analytical logarithmic dependence.

For interface-aligned meshes, this formulation reproduces the analytical two-zone radial-flow solution to near floating-point precision.

Representative maximum fine-grid errors from the principal verification programme include:

| Metric | Reported value |
|---|---:|
| Relative flow-rate error | 2.411e-12 |
| Pressure RMSE | 3.615e-6 Pa |
| Relative mass-balance error | 6.628e-12 |

The near-exact agreement reflects the integrated resistance formulation under the assumed piecewise homogeneous radial geometry.

It should not be interpreted as independent evidence of general numerical accuracy for arbitrary geological models.

## 8. Extended Numerical Verification

The extended numerical verification programme contains 384 simulations.

The investigated permeability ratios include:

0.01, 0.1, 0.5, 1, 2, 5, 10 and 100.

The investigated altered-zone radii include:

0.11, 0.2, 0.5, 1, 5, 20, 100 and 450 metres.

The numerical configurations investigate three mesh resolutions and both transmissibility formulations.

Additional physical-consistency assessments include sixteen monotonicity checks.

All ten extended numerical verification checks passed.

The mean observed convergence order across the extended conventional-discretization cases was approximately 1.994.

The extended results support numerical robustness across the investigated permeability contrasts and altered-zone geometries.

## 9. Permeability-History Verification

The recovery framework investigates sixteen pressure-specific recovery curves.

Each curve contains three measured recovery-time observations.

Verification addresses:

- Experimental anchor reproduction.
- Interpolation interval restrictions.
- Positive and finite permeability ratios.
- Interpolation bounds.
- Linear interpolation consistency.
- PCHIP interpolation behaviour.
- Analytical productivity consistency.
- Finite-volume productivity cross-checks.

A total of 192 finite-volume cross-checks were conducted at measured recovery times.

The maximum reported relative analytical-numerical flow-rate difference was approximately:

$$
5.14\times10^{-13}
$$

The maximum reported relative mass-balance error was approximately:

$$
1.36\times10^{-12}
$$

All eleven permeability-history integration checks passed.

These results establish consistency of the implemented interpolation and hydraulic calculations.

They do not establish independently validated recovery kinetics.

## 10. Thermal-Performance Verification

The thermal-performance model was evaluated using 16200 thermal scenarios.

Verification includes:

- Volumetric-to-mass-flow conversion.
- Thermal-power calculations.
- Pumping-power calculations.
- Annual energy conversion.
- Temperature-difference consistency.
- Capacity-factor scaling.
- Pump-efficiency response.
- Hydraulic scenario consistency.

All fourteen thermal-performance checks passed.

The deterministic reference results include:

| Quantity | Value |
|---|---:|
| Volumetric flow rate | 43.089463 m3/day |
| Mass flow rate | 0.498721 kg/s |
| Thermal power | 166.772183 kW |
| Pumping power | 3.324804 kW |
| Annual thermal energy | 1314.831888 MWh |
| Annual pumping electricity | 26.212757 MWh |

These values are computational reference results rather than independently measured geothermal plant performance.

## 11. Economic Model Verification

The deterministic economic assessment contains 34992 scenario evaluations.

Verification includes:

- Discounted cash-flow calculations.
- Present-value factors.
- Net present value.
- Levelized cost of heat.
- Incremental economic consistency.
- Break-even stimulation expenditure.
- Simple and discounted payback.

All twelve principal economic-model checks passed.

The incremental economic identity is:

$$
\Delta NPV =
NPV_{\mathrm{stimulated}}-
NPV_{\mathrm{baseline}}
$$

An additional software audit identified a floating-point boundary issue in the discounted payback calculation.

The implementation was corrected using a scale-aware numerical tolerance.

The subsequent regression audit confirmed that the selected deterministic economic output tables remained unchanged.

This correction demonstrates the role of targeted software testing in identifying numerical edge cases.

## 12. Uncertainty Model Verification

The principal uncertainty assessment contains 240000 design evaluations.

The framework uses 10000 Latin hypercube samples across 24 stimulated design configurations.

Verification includes:

- Sampling reproducibility.
- Parameter bounds.
- Sample consistency.
- Hydraulic flow-pressure relationships.
- Stimulation-cost behaviour.
- Economic identity checks.
- Operating-mode consistency.
- No-stimulation reference behaviour.

All eighteen principal uncertainty-model checks passed.

The calculated uncertainty outcomes remain conditional on the assumed parameter distributions.

Computational verification does not establish that these distributions represent actual geothermal-site uncertainty.

## 13. Statistical Convergence Verification

The statistical convergence programme investigates:

- Six sample sizes.
- Five random seeds.
- Four selected design configurations.
- Five statistical performance metrics.

The sample sizes are:

500, 1000, 2500, 5000, 10000 and 20000.

The programme contains 120 design runs and 780000 design evaluations.

All ten structural verification checks passed.

All twenty selected statistical stability comparisons satisfied the implemented numerical acceptance criteria at the 10000-sample resolution.

The high-resolution comparison uses 20000-sample results across five random seeds.

The comparison supports numerical stability of the selected metrics and investigated designs.

It does not establish convergence of every possible design or every distribution-tail characteristic.

## 14. Pareto Optimization Verification

The final Pareto assessment investigates 26 design configurations.

These consist of:

- 24 stimulated configurations.
- Two operating-mode-specific no-stimulation baselines.

The assessment contains 260000 design evaluations.

Four economic objectives are considered:

1. Mean stimulation expenditure.
2. Mean incremental NPV.
3. Fifth-percentile incremental NPV.
4. Mean LCOH.

Verification includes dominance consistency, baseline comparisons, objective-set sensitivity and design classification.

All nineteen Pareto assessment checks passed.

The identified Pareto-efficient designs are conditional on the investigated discrete design space and selected objectives.

No continuous global optimum is claimed.

## 15. Software Test Development

The software verification suite was progressively expanded.

| Test development stage | Passing tests |
|---|---:|
| Initial software verification | 145 |
| Extended scientific-model tests | 186 |
| Permeability-history and interpolation tests | 315 |
| Core-model robustness tests | 384 |
| Optimization and sensitivity tests | 470 |

The expanded test suite investigates analytical calculations, numerical solutions, data integrity, recovery interpolation, thermal calculations, economic calculations, uncertainty sampling and optimization.

The final documented test result is:

```text
470 passed
```

The number of passing tests represents implemented test cases rather than independent physical experiments.

## 16. Software Test Organization

The final verification suite contains the following test modules:

| Test module | Principal scope |
|---|---|
| test_petrophysical_data.py | Experimental data integrity |
| test_radial_hydraulics.py | Analytical radial-flow calculations |
| test_finite_volume_solver.py | Numerical hydraulic verification |
| test_thermal_performance.py | Thermal and pumping calculations |
| test_economic_models.py | Discounted economic calculations |
| test_uncertainty_models.py | Sampling and uncertainty calculations |
| test_extended_scientific_models.py | Additional scientific and numerical checks |
| test_permeability_history.py | Experimental permeability-history processing |
| test_history_interpolation.py | Recovery interpolation and productivity |
| test_core_model_robustness.py | Analytical consistency and invalid-input checks |
| test_optimization_and_sensitivity.py | Optimization and statistical analysis |

Shared test fixtures are provided through `tests/conftest.py`.

The tests are executed using pytest.

## 17. Scientific-Function Coverage

A heuristic source-code classification was developed to distinguish potential scientific functions from other implementation components.

The assessment identified:

| Coverage quantity | Result |
|---|---:|
| Investigated functions | 88 |
| Potential scientific functions | 53 |
| Executable lines in classified scientific functions | 651 |
| Covered executable lines | 428 |
| Scientific-function line coverage | 65.75 percent |

The scientific-function classification is heuristic.

The reported coverage percentage applies to the classified subset of executable lines.

It is not the overall repository coverage percentage.

Coverage does not establish complete mathematical correctness, physical validity or verification of every possible execution path.

## 18. Isolated Computational Reproduction

A second cleanroom reproduction environment was prepared using an explicit file allowlist.

The preparation excluded:

- Previously generated scientific outputs.
- Previously generated figures.
- Private experimental archives.
- Existing virtual environments.
- Historical local migration artifacts.

The cleanroom preparation included 30 selected files and 23 Python source files.

The public experimental dataset contained 72 permeability observations.

Twenty software dependencies were pinned.

All eighteen cleanroom preparation checks passed.

The scientific workflow was executed in the isolated environment.

The final software verification suite again reported 470 passing tests.

The reproduction was conducted by the project author rather than an independent third party.

## 19. Scientific Output Regression

The final numerical regression audit used an explicit manifest of 43 scientific output files.

The comparison included:

- Experimental data processing.
- Analytical hydraulic calculations.
- Finite-volume results.
- Extended numerical verification.
- Permeability-history analysis.
- Thermal-performance assessment.
- Economic calculations.
- Global uncertainty analysis.
- Statistical convergence.
- Pareto optimization.

The regression assessment employed numerical comparison and SHA-256 checksums.

The numerical comparison tolerances were:

```text
Relative tolerance: 1e-10
Absolute tolerance: 1e-8
```

The final comparison results were:

| Regression metric | Result |
|---|---:|
| Selected scientific output files | 43 |
| Numerically matched files | 43 |
| Exact content-byte matches | 43 |
| Direct stored-file SHA-256 matches | 42 |
| Missing files | 0 |
| Failed comparisons | 0 |
| Final regression checks passed | 6/6 |

The remaining compressed file matched exactly after decompression.

The function-coverage summary comparison also passed.

The regression scope excludes historical audit artifacts that are not required to regenerate the selected scientific outputs.

## 20. Computational Workload Classification

| Computational activity | Recorded evaluations |
|---|---:|
| Analytical benchmark cases | 36 |
| Principal finite-volume simulations | 144 |
| Extended numerical simulations | 384 |
| Permeability-history finite-volume cross-checks | 192 |
| Thermal scenarios | 16200 |
| Deterministic economic scenarios | 34992 |
| Principal uncertainty design evaluations | 240000 |
| Statistical convergence design evaluations | 780000 |
| Pareto design evaluations | 260000 |

The principal, extended and permeability-history finite-volume programmes collectively contain 720 recorded numerical simulations and cross-checks.

The uncertainty, statistical convergence and Pareto programmes collectively contain 1280000 design evaluations.

These design evaluations include overlapping scenarios and repeated computational assessments.

They are not 1280000 unique numerical reservoir simulations.

## 21. Verification Evidence Summary

| Verification component | Recorded outcome |
|---|---|
| Experimental permeability reconciliation | Passed |
| Analytical benchmark consistency | Passed |
| Principal numerical verification | 7/7 checks passed |
| Extended numerical verification | 10/10 checks passed |
| Permeability-history integration | 11/11 checks passed |
| Thermal-performance verification | 14/14 checks passed |
| Economic-model verification | 12/12 checks passed |
| Uncertainty-model verification | 18/18 checks passed |
| Statistical convergence verification | 10/10 checks passed |
| Pareto optimization verification | 19/19 checks passed |
| Final software verification | 470/470 tests passed |
| Cleanroom preparation | 18/18 checks passed |
| Scientific output regression | 43/43 matched |
| Final regression verification | 6/6 checks passed |

These checks address different aspects of computational consistency.

They are not necessarily statistically independent.

Their counts should not be combined into a single measure of physical model validity.

## 22. Reproduction Instructions

The scientific workflow should be executed using the documented pinned software environment.

Installation and execution instructions are provided in:

[Project README](../README.md)

After generating the required scientific datasets, the verification suite can be executed using:

```bash
python -m pytest tests -q
```

The coverage assessment can be reproduced using:

```bash
python -m pytest tests --cov=analysis --cov-branch --cov-report=term-missing --cov-report=json:coverage.json -q
python analysis/14c_function_coverage_audit.py
```

The expected test result for the verified configuration is 470 passing tests.

Full reproduction of the complete scientific workflow requires execution of the documented computational stages.

## 23. External Physical Validation Status

Independent external physical validation remains outstanding.

The experimental permeability observations provide the laboratory foundation of the research.

However, these observations are also used as inputs to the modelling framework.

They do not constitute an independent validation dataset for geothermal field-scale predictions.

The current framework has not yet been calibrated and validated against an independent geothermal stimulation campaign.

Future validation should investigate:

- Independent pre-stimulation hydraulic measurements.
- Independent post-stimulation hydraulic measurements.
- Pressure and flow-rate histories.
- Reservoir geometry and geological characteristics.
- Thermal production histories.
- Stimulation treatment information.
- Independent economic and operational records.

Calibration and validation datasets should be separated where sufficient observations are available.

## 24. Proposed External Validation Framework

The proposed validation programme consists of the following stages:

1. Identification of suitable external laboratory and field datasets.
2. Assessment of dataset provenance and measurement quality.
3. Evaluation of compatibility with the current governing equations.
4. Definition of calibration parameters.
5. Calibration using a designated subset of observations.
6. Prediction of held-out observations.
7. Quantification of predictive errors.
8. Investigation of parameter and structural uncertainty.
9. Assessment of model applicability.
10. Documentation of unsuccessful as well as successful validation outcomes.

Potential validation metrics include mean absolute error, root-mean-square error, relative prediction error and systematic prediction bias.

The selection of metrics and acceptance criteria must depend on the characteristics and intended application of the external dataset.

No external validation result is claimed at the present stage.

## 25. Supporting Documentation

The verification framework should be interpreted together with:

- [Scientific Methodology](METHODOLOGY.md)
- [Model Assumptions](MODEL_ASSUMPTIONS.md)
- [Scientific Limitations](SCIENTIFIC_LIMITATIONS.md)
- [Computational Reproducibility Report V2](../reports/REPRODUCIBILITY_REPORT_V2.md)

The public repository is intended to provide the computational implementation, experimental dataset, test suite and supporting research documentation.

Selected verification evidence and scientific figures will be included in the documented release structure.

## 26. Final Verification and Validation Statement

The current research framework demonstrates mathematical consistency, numerical verification, software verification, statistical stability within the investigated configurations and computational reproducibility.

The final documented verification suite contains 470 passing software tests.

The isolated reproduction regenerated the contents of all 43 selected scientific output files.

These results provide evidence of computational consistency and methodological transparency.

They do not establish independent field-scale predictive validity.

External physical validation, independent third-party replication and formal scientific peer review remain outstanding.

---

**End of Scientific Verification, Validation and Reproducibility**
