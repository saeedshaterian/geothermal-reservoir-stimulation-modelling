
# Model Assumptions and Parameter Definitions

**Project:** Laboratory-Informed Near-Wellbore Flow Modelling and Risk-Based Techno-Economic Assessment of Tight Geothermal Reservoir Stimulation

**Author:** Saeed Shaterian Bidgoli

**Version:** 1.0

**Date:** December 2026

## 1. Purpose and Classification

This document defines the principal assumptions, parameter values and modelling boundaries of the computational framework.

Model inputs are classified into five categories:

- Experimental observations.
- Physical constants and unit conversions.
- Assumed engineering parameters.
- Numerical configuration parameters.
- Hypothetical economic and uncertainty parameters.

Calculated model outputs are distinguished from measured experimental quantities.

## 2. Experimental Parameters

| Parameter | Value | Classification |
|---|---|---|
| Specimen | B9 | Experimental |
| Lithology | Carbonate limestone | Experimental |
| Permeability observations | 72 | Experimental |
| Measurement-pressure levels | 8 | Experimental |
| Historical loading pressures | 5000 and 7000 psi | Experimental |
| Experimental stage/time groups | 9 | Experimental |
| Reference permeability | 0.822 mD | Experimental |
| Reference measurement pressure | 5700 psi | Experimental |

The reference permeability originates from the initial loading stage.

Historical loading pressure and permeability measurement pressure are distinct quantities.

Neither is automatically interpreted as effective reservoir stress.

The dataset represents one laboratory specimen and does not establish a statistically representative reservoir-rock population.

## 3. Physical Constants and Unit Conversions

| Quantity | Value |
|---|---:|
| Millidarcy to square metre | 9.869233e-16 |
| Psi to pascal | 6894.757293 |
| Seconds per day | 86400 |
| Hours per year | 8760 |
| Watts per kilowatt | 1000 |
| Watt-hours per megawatt-hour | 1000000 |

The annual operating-hour convention excludes leap-year adjustments.

## 4. Reference Hydraulic Parameters

| Parameter | Symbol | Value | Unit |
|---|---|---:|---|
| Reservoir permeability | k0 | 0.822 | mD |
| Reservoir thickness | h | 50 | m |
| Well radius | rw | 0.1 | m |
| External reservoir radius | re | 500 | m |
| Dynamic viscosity | mu | 0.0003 | Pa s |
| Hydraulic pressure difference | dp | 5000000 | Pa |
| Reference altered-zone radius | rs | 1 | m |

The reservoir permeability is laboratory-informed.

The remaining geometric and operational parameters define an illustrative reference configuration.

They are not calibrated parameters of a specific geothermal field.

## 5. Hydraulic Model Assumptions

The hydraulic framework assumes:

- Steady-state flow.
- Single-phase incompressible fluid.
- Darcy-flow conditions.
- Radially symmetric reservoir geometry.
- Constant reservoir thickness.
- Constant fluid viscosity within each scenario.
- Piecewise homogeneous permeability.
- Concentric near-wellbore permeability alteration.
- Prescribed inner and outer boundary pressures.

The model does not explicitly resolve:

- Multiphase flow.
- Fracture-network geometry.
- Non-Darcy flow.
- Reservoir pressure transients.
- Spatially heterogeneous stress fields.
- Coupled geomechanical deformation.
- Wellbore storage.
- Full geothermal doublet hydraulics.

## 6. Permeability Alteration Assumptions

Experimentally observed permeability ratios are used to define illustrative near-wellbore permeability changes.

The background reservoir permeability remains fixed within each deterministic reference configuration.

The laboratory-to-model transfer is based on normalized permeability ratios rather than a calibrated physical upscaling law.

The principal stimulation design variables are:

| Design variable | Investigated values |
|---|---|
| Altered-zone radius | 0.2, 1, 5 and 20 m |
| Permeability multiplier | 2, 5 and 10 |

A multiplier of one represents the no-stimulation reference condition.

Hypothetical enhancement multipliers are not experimentally measured geothermal stimulation outcomes.

The altered-zone radius is a simplified radial model parameter rather than a directly measured fracture propagation distance.

## 7. Numerical Configuration

The finite-volume solver uses radial meshes with the permeability interface aligned to a cell face.

The principal mesh-refinement configurations contain:

20, 40, 80, 160, 320 and 640 cells.

Two transmissibility formulations are investigated:

- Conventional radial face-area discretization.
- Logarithmically integrated radial resistance.

The prescribed relative-pressure boundary conditions are:

- Inner boundary pressure: 0 Pa.
- Outer boundary pressure: 5000000 Pa in the deterministic reference case.

The zero inner-boundary pressure is a mathematical reference pressure, not an absolute physical well pressure.

The numerical verification results apply to the investigated model configurations and boundary conditions.

## 8. Permeability Recovery Assumptions

Recovery observations are grouped by historical loading pressure and measurement pressure.

| Historical loading pressure | Measured recovery times |
|---|---|
| 5000 psi | 26, 294 and 381 hours |
| 7000 psi | 96, 197 and 730 hours |

Sixteen pressure-specific recovery curves are investigated.

Each curve contains three measured recovery-time observations.

Piecewise linear and PCHIP interpolation are restricted to the observed recovery-time intervals.

No extrapolation beyond the measured intervals is used.

Historical loading measurements are not interpreted as measured zero-time recovery observations.

The interpolated response is applied through a quasi-steady hydraulic model.

The framework does not resolve transient pressure diffusion or a coupled constitutive recovery mechanism.

## 9. Thermal Reference Parameters

| Parameter | Reference value | Unit |
|---|---:|---|
| Fluid density | 1000 | kg/m3 |
| Specific heat capacity | 4180 | J/(kg K) |
| Production temperature | 120 | degrees C |
| Injection temperature | 40 | degrees C |
| Temperature difference | 80 | K |
| Pump efficiency | 0.75 | dimensionless |
| Capacity factor | 0.90 | dimensionless |
| Pumping pressure proxy | 5 | MPa |

Density and specific heat capacity are simplified constant fluid-property assumptions.

The temperature difference is prescribed rather than predicted by a reservoir heat-transport model.

The pumping-pressure proxy does not represent a complete hydraulic assessment of production wells, injection wells and surface equipment.

Annual thermal energy is an annualized scenario estimate rather than a prediction of long-term sustainable heat extraction.

## 10. Deterministic Thermal Sensitivity Parameters

| Parameter | Investigated values |
|---|---|
| Production temperature (degrees C) | 80, 120, 160 |
| Injection temperature (degrees C) | 40, 60 |
| Pump efficiency | 0.60, 0.75, 0.85 |
| Capacity factor | 0.80, 0.90, 0.95 |

The thermal sensitivity analysis evaluates combinations of prescribed operating parameters and hydraulic scenarios.

These combinations are exploratory engineering cases rather than observations from operating geothermal installations.

## 11. Deterministic Economic Reference Parameters

| Parameter | Reference value |
|---|---:|
| Project lifetime | 20 years |
| Discount rate | 7 percent |
| Heat price | 70 EUR/MWh |
| Electricity price | 150 EUR/MWh |
| Base capital expenditure | 1500000 EUR |
| Stimulation expenditure | 75000 EUR |
| Base fixed annual OPEX | 30000 EUR |
| Annual reservoir decline | 0 percent |

Base fixed annual operating expenditure is represented as two percent of base capital expenditure.

Additional annual fixed operating expenditure associated with stimulation is represented as one percent of stimulation expenditure.

The economic parameters are hypothetical scenario assumptions.

They are not verified market quotations or site-specific commercial estimates.

## 12. Deterministic Economic Sensitivity Parameters

| Parameter | Investigated values |
|---|---|
| Project lifetime (years) | 15, 20, 30 |
| Discount rate | 0.04, 0.07, 0.10 |
| Heat price (EUR/MWh) | 40, 70, 100 |
| Electricity price (EUR/MWh) | 80, 150, 250 |
| Base CAPEX (EUR) | 500000, 1500000, 3000000 |
| Stimulation expenditure (EUR) | 25000, 75000, 150000, 300000 |
| Annual decline | 0, 0.01, 0.03 |

The deterministic economic model evaluates discounted heat revenues, pumping electricity expenditure, fixed operating expenditure and initial capital expenditure.

The model does not constitute a complete commercial project feasibility study.

## 13. Uncertainty Parameter Distributions

The principal uncertainty analysis uses independent triangular distributions.

Each distribution is defined by its minimum, mode and maximum.

| Parameter | Minimum | Mode | Maximum | Unit |
|---|---:|---:|---:|---|
| Reservoir permeability | 0.4 | 0.822 | 1.5 | mD |
| Reservoir thickness | 30 | 50 | 80 | m |
| Dynamic viscosity | 0.2 | 0.3 | 0.6 | mPa s |
| Hydraulic pressure difference | 3 | 5 | 8 | MPa |
| Production temperature | 80 | 120 | 160 | degrees C |
| Injection temperature | 30 | 40 | 60 | degrees C |
| Pump efficiency | 0.60 | 0.75 | 0.85 | dimensionless |
| Capacity factor | 0.80 | 0.90 | 0.95 | dimensionless |
| Heat price | 40 | 70 | 100 | EUR/MWh |
| Electricity price | 80 | 150 | 250 | EUR/MWh |
| Discount rate | 0.04 | 0.07 | 0.10 | dimensionless |
| Base capital expenditure | 500000 | 1500000 | 3000000 | EUR |
| Annual reservoir decline | 0 | 0.01 | 0.03 | annual fraction |
| Stimulation-effect decay | 0 | 0.02 | 0.08 | annual fraction |
| Cost-radius exponent | 0.5 | 1.0 | 2.0 | dimensionless |
| Cost-multiplier exponent | 0.3 | 0.7 | 1.2 | dimensionless |

The uncertainty-model project lifetime is fixed at 20 years.

The assumed distributions are exploratory and are not inferred from a calibrated geothermal field dataset.

Statistical dependence between input parameters is not explicitly represented.

Calculated outcome frequencies are conditional on these assumptions.

## 14. Sampling Configuration

| Parameter | Value |
|---|---:|
| Sampling method | Latin hypercube |
| Number of uncertain inputs | 16 |
| Principal sample size | 10000 |
| Principal random seed | 42 |
| Stimulated designs | 24 |
| Operating strategies | 2 |
| Project lifetime | 20 years |

The same sampled parameter combinations are used across alternative designs.

This common-sample approach supports paired comparisons and reduces sampling-related variation between design evaluations.

The principal uncertainty analysis contains 240000 design evaluations.

These evaluations are scenario-based analytical and economic calculations rather than independent finite-volume simulations.

## 15. Operating Strategy Assumptions

### Constant-Pressure Operation

The sampled hydraulic pressure difference remains fixed throughout the modelled project lifetime.

Permeability enhancement increases hydraulic productivity relative to the corresponding unstimulated baseline.

Additional heat production and pumping electricity requirements are evaluated.

### Matched-Baseline-Flow Operation

The stimulated flow rate matches the corresponding baseline flow rate for each modelled year.

The required pressure difference is calculated from the stimulated hydraulic resistance.

The baseline flow rate may decline over time.

Therefore, the operating strategy is not equivalent to maintaining a temporally constant flow rate throughout the project lifetime.

## 16. Reservoir Decline and Stimulation Decay

The uncertainty model represents reservoir permeability decline through an annual multiplicative reduction.

Stimulation enhancement progressively approaches the unstimulated permeability multiplier of one.

The decline and decay parameters are sampled from the assumed triangular distributions.

These simplified temporal representations are not calibrated constitutive or reservoir degradation models.

The framework does not independently predict chemical alteration, fracture closure, mineral precipitation or thermal depletion.

## 17. Stimulation-Cost Assumptions

For stimulated designs, the hypothetical expenditure includes:

- A fixed component of 25000 EUR.
- A variable reference component of 50000 EUR.
- Radius-dependent cost scaling.
- Permeability-enhancement-dependent cost scaling.

The reference radius is one metre.

The reference permeability multiplier is five.

The corresponding reference stimulation expenditure is 75000 EUR.

The no-stimulation baseline has zero stimulation expenditure.

The cost function is not calibrated against contractor quotations, field operations or commercial geothermal stimulation records.

## 18. Statistical Convergence Configuration

| Parameter | Investigated values |
|---|---|
| Sample sizes | 500, 1000, 2500, 5000, 10000, 20000 |
| Random seeds | 42, 123, 2026, 31415, 98765 |
| Selected design configurations | 4 |
| Convergence metrics | 5 |

The convergence assessment considers three constant-pressure designs and one matched-baseline-flow design.

The selected designs use a one-metre altered-zone radius.

The investigated metrics include mean incremental NPV, fifth-percentile incremental NPV, ninety-fifth-percentile incremental NPV, positive incremental NPV share and mean LCOH.

The convergence tolerances are numerical research criteria rather than externally established industry acceptance standards.

The 20000-sample results provide a high-resolution comparison reference rather than an exact statistical population solution.

## 19. Optimization Assumptions

The final economic Pareto assessment considers four objectives:

1. Minimize mean stimulation expenditure.
2. Maximize mean incremental NPV.
3. Maximize fifth-percentile incremental NPV.
4. Minimize mean LCOH.

The investigated design set contains 24 stimulated configurations and two operating-mode-specific no-stimulation baselines.

The design space is discrete.

Pareto efficiency is conditional on the selected objectives, parameter distributions and investigated design alternatives.

No continuous global optimum is claimed.

A design with the highest mean incremental NPV is not necessarily the design with the lowest LCOH or lowest downside risk.

## 20. Interpretation of Economic Risk

A positive incremental NPV indicates an improvement relative to the corresponding modelled unstimulated baseline.

It does not necessarily indicate a commercially viable full geothermal project.

The positive incremental NPV share is a conditional frequency within the assumed uncertainty model.

It is not an empirically calibrated probability of commercial success.

The fifth-percentile incremental NPV is a model-based downside-risk indicator.

The no-stimulation baseline has zero incremental stimulation expenditure and zero incremental economic change by definition.

This does not imply that the unstimulated full geothermal project is risk-free.

## 21. Reproducibility Configuration

| Component | Verified configuration |
|---|---|
| Python | 3.12.10 |
| NumPy | 2.5.5 |
| pandas | 3.1.2 |
| SciPy | 1.18.1 |
| Matplotlib | 3.11.2 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| coverage | 7.18.0 |
| Complete pinned dependency set | requirements-lock.txt |

The final complete cleanroom reproduction was performed in an isolated Windows Python environment.

The verified software suite contains 470 passing tests.

The final regression assessment reproduced the contents of 43 selected scientific output files.

The documented environment supports computational reproducibility under the investigated configuration.

Full cross-platform reproducibility and independent third-party replication remain outstanding.

## 22. Assumption Traceability

| Scientific component | Principal implementation |
|---|---|
| Experimental protocol | analysis/02_experimental_protocol_audit.py |
| Analytical hydraulics | analysis/03_permeability_radial_benchmark.py |
| Numerical hydraulics | analysis/04_finite_volume_radial_solver.py |
| Extended numerical verification | analysis/05_extended_numerical_verification.py |
| Permeability recovery | analysis/06_permeability_history_integration.py |
| Thermal performance | analysis/07_geothermal_thermal_performance.py |
| Deterministic economics | analysis/08_techno_economic_assessment.py |
| Uncertainty analysis | analysis/09_global_sensitivity_uncertainty.py |
| Statistical convergence | analysis/10d_statistical_convergence.py |
| Pareto assessment | analysis/10e_pareto_optimization_audit.py |

The implementation files and generated configuration records provide the computational basis for parameter verification.

Any discrepancy between this document and the implemented configuration must be investigated and resolved before a formal research release.

## 23. Assumption Review Status

| Assumption category | Current status |
|---|---|
| Experimental permeability values | Reconciled |
| Analytical hydraulic formulation | Computationally verified |
| Numerical configuration | Computationally verified |
| Recovery interpolation | Verified within measured intervals |
| Thermal parameters | Illustrative |
| Economic parameters | Illustrative |
| Uncertainty distributions | Exploratory |
| Stimulation-cost scaling | Hypothetical |
| Laboratory-to-field transfer | Uncalibrated |
| Site-specific parameter validation | Pending |
| Independent literature verification | Pending |
| External field-scale validation | Pending |

The assumptions documented here define the current computational research scope.

They should not be interpreted as independently established parameters of a commercial geothermal reservoir.

---

**End of Model Assumptions and Parameter Definitions**
