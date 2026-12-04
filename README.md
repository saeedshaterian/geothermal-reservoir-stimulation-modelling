
# Laboratory-Informed Near-Wellbore Flow Modelling and Risk-Based Techno-Economic Assessment of Tight Geothermal Reservoir Stimulation

**Author:** Saeed ShaterianBidgoli, MSc Petroleum Engineering
**Research type:** Independent computational research  
**Development period:** November-December 2026  
**Release status:** Published research software (v1.0.0), archived in Zenodo


![Python](https://img.shields.io/badge/Python-3.12.10-blue)
![Tests](https://img.shields.io/badge/Tests-470%20passed-brightgreen)
![Reproducibility](https://img.shields.io/badge/Reproduced%20outputs-43%2F43-brightgreen)
![Scientific coverage](https://img.shields.io/badge/Scientific%20line%20coverage-65.75%25-blue)
![Field validation](https://img.shields.io/badge/Field%20validation-Pending-orange)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24827622.svg)](https://doi.org/10.5281/zenodo.24827622)

## 1. Research Overview

This repository presents a laboratory-informed computational framework for investigating the hydraulic, thermal and economic implications of near-wellbore permeability alteration in low-permeability geothermal reservoirs.

The framework integrates experimental permeability observations, analytical radial-flow modelling, finite-volume numerical simulation, permeability-history analysis, geothermal thermal-performance assessment, techno-economic modelling, uncertainty quantification and multi-objective optimization.

The experimental foundation originates from the author's MSc research on pressure-induced hysteresis of reservoir-rock petrophysical properties.

The framework is computationally reproducible within its documented assumptions but has not yet been independently validated against geothermal field-scale measurements.

## 2. Research Objectives

- Quantify the influence of near-wellbore permeability alteration on hydraulic productivity.
- Investigate the implications of experimentally observed permeability hysteresis and recovery.
- Develop and verify a finite-volume radial-flow solver.
- Estimate illustrative geothermal thermal performance.
- Evaluate full-project and incremental stimulation economics.
- Quantify uncertainty and investigate parameter sensitivity.
- Compare alternative operating strategies.
- Identify economic and risk-related stimulation design trade-offs.
- Establish a transparent and reproducible research workflow.

## 3. Experimental Foundation

The experimental dataset originates from the author's 2017 MSc thesis:

*Hysteresis of Reservoir Rock Petrophysical Properties Due to Changes in Hydrostatic Pressure and Drilling Mud Weight.*

Islamic Azad University, Science and Research Branch, Tehran, Iran.

| Experimental characteristic | Description |
|---|---|
| Rock specimen | B9 |
| Lithology | Carbonate limestone |
| Permeability observations | 72 |
| Measurement-pressure levels | 8 |
| Historical loading pressures | 5,000 and 7,000 psi |
| Experimental stage/time combinations | 9 |
| Reference permeability | 0.822 mD |

Historical loading pressure and permeability measurement pressure are treated as distinct experimental quantities.

Porosity, pore volume and compressibility were excluded because their historical column definitions require further reconciliation.

### Representative Experimental Observations

At a common measurement pressure of 5,700 psi:

| Experimental condition | Permeability (mD) |
|---|---:|
| Initial loading | 0.822 |
| Following 5,000 psi historical loading | 0.534 |
| Following 7,000 psi historical loading | 0.445 |
| After 730 hours of recovery following 7,000 psi loading | 0.589 |

The permeability reduction following the 7,000 psi loading history was approximately 45.86%.

After 730 hours of recovery, the remaining reduction relative to the initial permeability was approximately 28.35%.

These observations describe one laboratory specimen rather than direct measurements of geothermal stimulation performance.

The reconciled dataset and provenance documentation are available in `data/public/`.

## 4. Computational Framework

| Phase | Computational component |
|---|---|
| 02 | Experimental protocol audit |
| 03 | Analytical radial-flow benchmarking |
| 04 | Finite-volume radial-flow solver |
| 05 | Extended numerical verification |
| 06 | Permeability-history integration |
| 07 | Geothermal thermal-performance assessment |
| 08 | Techno-economic assessment |
| 09 | Global sensitivity and uncertainty analysis |
| 10D | Statistical convergence assessment |
| 10E | Multi-objective Pareto optimization |

The framework distinguishes experimentally informed permeability alteration from hypothetical stimulation-induced permeability enhancement.

Hypothetical enhancement factors are scenario assumptions rather than measured stimulation outcomes.

## 5. Hydraulic and Numerical Modelling

The hydraulic model represents steady-state, single-phase radial flow through a reservoir containing an altered near-wellbore region.

The analytical formulation incorporates radial Darcy flow, two-zone hydraulic resistance, permeability contrast, altered-zone radius and Hawkins-type skin factors.

The numerical verification programme includes:

- Analytical benchmark comparisons.
- Interface-aligned radial meshes.
- Mesh-refinement studies.
- Mass-conservation checks.
- Pressure-profile consistency.
- Limiting-case behaviour.
- Extended permeability-contrast scenarios.

The conventional radial discretization exhibited approximately second-order convergence in the investigated benchmark configurations.

The logarithmically integrated transmissibility formulation reproduced the analytical two-zone solution to near floating-point precision for interface-aligned meshes.

## 6. Permeability History and Recovery

Experimentally observed permeability ratios were incorporated into a quasi-steady hydraulic modelling framework.

The recovery analysis includes matched-pressure comparisons, piecewise linear interpolation, shape-preserving cubic interpolation, interpolation sensitivity and analytical-numerical productivity cross-checks.

Interpolation was restricted to measured recovery-time intervals.

Historical loading states were not treated as experimentally observed zero-time recovery measurements.

The recovery model is exploratory rather than a calibrated constitutive model for general reservoir rocks.

## 7. Geothermal Thermal Performance

Hydraulic productivity was translated into illustrative thermal-performance estimates using fluid density, specific heat capacity, production and injection temperatures, pumping-pressure assumptions and capacity factors.

| Reference-case quantity | Value |
|---|---:|
| Volumetric flow rate | 43.0895 m3/day |
| Mass flow rate | 0.4987 kg/s |
| Temperature difference | 80 K |
| Thermal power | 166.77 kW |
| Pumping power | 3.32 kW |
| Annual thermal energy | 1,314.83 MWh |
| Annual pumping electricity | 26.21 MWh |

These results describe a simplified reference scenario rather than an actual geothermal installation.

Transient heat depletion, thermal breakthrough and full geothermal doublet hydraulics are outside the current model scope.

## 8. Techno-Economic Assessment

The economic framework distinguishes full-project economics from incremental stimulation economics.

The assessment includes:

- Capital and stimulation expenditure.
- Fixed operating expenditure.
- Pumping electricity costs.
- Heat revenues.
- Discounted cash-flow analysis.
- Net present value (NPV).
- Levelized cost of heat (LCOH).
- Simple and discounted payback.
- Break-even stimulation expenditure.

For the deterministic unstimulated reference scenario:

| Metric | Value |
|---|---:|
| Full-project NPV | -884,420.83 EUR |
| LCOH | 133.49 EUR/MWh |

A positive incremental stimulation NPV does not necessarily imply a positive full-project NPV.

## 9. Global Sensitivity and Uncertainty

The uncertainty framework employs Latin hypercube sampling and scenario-based parameter distributions.

Sixteen uncertain parameters represent geological, hydraulic, thermal, operational and economic conditions.

Two operating strategies are investigated:

1. Constant-pressure operation.
2. Matched-baseline-flow operation.

Under matched-baseline-flow operation, stimulation reduces the pressure requirement relative to the corresponding declining baseline flow. Production is not assumed to remain temporally constant throughout the project lifetime.

The assumed uncertainty distributions are exploratory rather than empirically calibrated site-specific distributions.

## 10. Representative Optimization Results

Among the investigated constant-pressure stimulation designs, a fivefold permeability enhancement within a one-metre altered-zone radius achieved the highest mean incremental NPV.

| Metric | Result |
|---|---:|
| Altered-zone radius | 1 m |
| Permeability multiplier | 5 |
| Assumed stimulation expenditure | 75,000 EUR |
| Mean incremental NPV | 139,372 EUR |
| Positive incremental NPV share | 92.78% |
| Fifth-percentile incremental NPV | -8,424 EUR |

The positive incremental NPV share is conditional on the assumed parameter distributions and is not an empirically established probability of commercial success.

The negative fifth-percentile result indicates that downside economic risk remains.

The identified design is optimal only with respect to the investigated discrete design set and selected objective.

## 11. Computational Workload

| Computational component | Evaluations |
|---|---:|
| Analytical benchmark cases | 36 |
| Principal finite-volume simulations | 144 |
| Extended numerical simulations | 384 |
| Permeability-history FVM cross-checks | 192 |
| Thermal scenarios | 16,200 |
| Deterministic economic scenarios | 34,992 |
| Global uncertainty design evaluations | 240,000 |
| Statistical convergence design evaluations | 780,000 |
| Pareto design evaluations | 260,000 |

The uncertainty, statistical convergence and Pareto stages collectively involved 1,280,000 design evaluations.

This represents cumulative computational workload, including overlapping scenarios, rather than 1,280,000 unique finite-volume simulations.

## 12. Software Verification and Reproducibility

The final software verification suite contains 470 tests covering experimental data integrity, analytical formulations, numerical modelling, interpolation, thermal calculations, economic models, uncertainty analysis and optimization.

The workflow was reproduced in a newly created isolated Python environment using pinned dependencies and without transferring previously generated scientific outputs.

| Verification metric | Result |
|---|---:|
| Software tests passed | 470/470 |
| Cleanroom preparation checks | 18/18 |
| Scientific output files numerically matched | 43/43 |
| Scientific output contents matched exactly | 43/43 |
| Stored-file SHA-256 matches | 42/43 |
| Final regression checks | 6/6 |
| Potential scientific-function line coverage | 65.75% |

The single stored-file checksum difference concerned a compressed file whose decompressed content matched exactly.

Scientific-function classification is heuristic. Code coverage does not establish complete scientific correctness.

The complete assessment is documented in:

[Computational Reproducibility and Software Verification Report](reports/REPRODUCIBILITY_REPORT_V2.md)

## 13. Repository Structure

- `analysis/` - Scientific computational workflow.
- `tests/` - Software verification suite.
- `data/public/` - Reconciled experimental data and provenance.
- `reports/` - Research and reproducibility documentation.
- `requirements.txt` - Software requirements.
- `requirements-lock.txt` - Pinned reproduction dependencies.
- `.gitignore` - Local and generated-file exclusions.

Generated computational outputs, private experimental archives and local virtual environments are excluded from the public source repository.

## 14. Installation

The documented reproduction environment uses Python 3.12.10.

Clone the repository and enter its root directory.

Create a virtual environment:

```bash
python -m venv .venv312
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv312\Scripts\Activate.ps1
```

Install the pinned dependencies:

```bash
python -m pip install -r requirements-lock.txt
python -m pip check
```

The final complete cleanroom reproduction was conducted on Windows. Full cross-platform reproduction of all scientific outputs has not yet been established.

## 15. Reproducing the Scientific Workflow

Run the following stages sequentially from the repository root:

```bash
python analysis/02_experimental_protocol_audit.py
python analysis/03_permeability_radial_benchmark.py
python analysis/04_finite_volume_radial_solver.py
python analysis/05_extended_numerical_verification.py
python analysis/06_permeability_history_integration.py
python analysis/07_geothermal_thermal_performance.py
python analysis/08_techno_economic_assessment.py
python analysis/09_global_sensitivity_uncertainty.py
python analysis/10d_statistical_convergence.py
python analysis/10e_pareto_optimization_audit.py
```

The workflow generates processed data, scientific output tables and figures.

The later uncertainty and statistical convergence stages are computationally more demanding than the initial analytical and numerical stages.

## 16. Running the Software Tests

After generating the required scientific datasets, execute:

```bash
python -m pytest tests -q
```

Expected result for the verified configuration:

```text
470 passed
```

To reproduce the coverage assessment:

```bash
python -m pytest tests --cov=analysis --cov-branch --cov-report=term-missing --cov-report=json:coverage.json -q
python analysis/14c_function_coverage_audit.py
```

Software test success establishes consistency with the implemented verification cases rather than independent field-scale predictive accuracy.

## 17. Scientific Limitations

- Experimental observations originate from one carbonate limestone specimen.
- Hydraulic modelling assumes simplified steady-state radial flow.
- Laboratory permeability changes are not independently calibrated against geothermal field measurements.
- Stimulation enhancement factors are hypothetical.
- Fully coupled thermo-hydro-mechanical processes are not resolved.
- Transient thermal breakthrough and reservoir heat depletion are not simulated.
- Economic assumptions are not calibrated to a specific commercial geothermal project.
- Uncertainty distributions are exploratory.
- Scientific code coverage remains incomplete.
- Independent third-party replication remains outstanding.
- External field-scale validation remains outstanding.

The framework should therefore be interpreted as a reproducible computational research platform rather than a validated field-scale forecasting tool.

## 18. Future Research

The next research priorities include:

- Comprehensive geothermal stimulation literature verification.
- Acquisition of independent laboratory and field datasets.
- Calibration against observed geothermal hydraulic responses.
- Validation using held-out experimental or field measurements.
- Extension to transient thermal and coupled physical processes.
- Development of site-specific economic and uncertainty models.
- Scientific manuscript preparation for peer review.

## 19. Authorship and Research Background

**Saeed Shaterian Bidgoli**

MSc Petroleum Engineering - Drilling and Production.

Research interests include reservoir characterization, petrophysics, rock mechanics, geothermal reservoir engineering, computational geoscience, numerical modelling, energy-system analysis and reproducible scientific computing.

This project is an independent research extension of the author's previous experimental MSc work.

It is not presented as an institutional research project or an externally peer-reviewed publication.

## 20. Citation and Licensing

Formal citation metadata are provided in `CITATION.cff`.
Version 1.0.0 is permanently archived in Zenodo with a registered DOI.
Software is licensed under the MIT License, while public research data
and documentation are licensed under CC BY 4.0.

Experimental dataset provenance is documented in `data/public/`.

### Citation

If you use this research software, please cite:

ShaterianBidgoli, S. (2026).
*Laboratory-Informed Near-Wellbore Flow Modelling and Risk-Based
Techno-Economic Assessment of Tight Geothermal Reservoir Stimulation*
(Version 1.0.0) [Computer software]. Zenodo.

- Version-specific DOI: https://doi.org/10.5281/zenodo.24827622
- Concept DOI: https://doi.org/10.5281/zenodo.24827621

The software is computationally verified and laboratory-informed.
Independent experimental replication and external field-scale
validation remain pending.

## Research Status

| Research component | Status |
|---|---|
| Experimental permeability-data reconciliation | Completed |
| Analytical modelling | Completed within current scope |
| Numerical verification | Passed |
| Software verification | 470 tests passed |
| Computational reproduction | Passed |
| Scientific output regression | 43/43 matched |
| Comprehensive literature verification | Pending |
| Independent third-party replication | Pending |
| External field-scale validation | Pending |
| Peer-reviewed publication | Pending |

<!-- PROJECT-LICENSING-START -->
**Project licensing**

- Software and software tests: [MIT License](LICENSE).
- Public experimental data: [CC BY 4.0](LICENSE-DATA).
- Original scientific documentation and figures:
  [CC BY 4.0](LICENSE-DOCUMENTATION).

See [Project Licensing](LICENSING.md) for the complete licensing
scope and exclusions.

Third-party dependencies and materials retain their respective
license terms.
<!-- PROJECT-LICENSING-END -->

**Computationally reproducible. Laboratory-informed. External validation pending.**
