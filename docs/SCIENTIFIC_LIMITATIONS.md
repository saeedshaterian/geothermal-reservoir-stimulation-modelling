
# Scientific Limitations and Scope of Applicability

**Project:** Laboratory-Informed Near-Wellbore Flow Modelling and Risk-Based Techno-Economic Assessment of Tight Geothermal Reservoir Stimulation

**Author:** Saeed Shaterian Bidgoli

**Document version:** 1.0

**Date:** December 2026

## 1. Purpose of This Document

This document identifies the scientific, experimental, mathematical, numerical and economic limitations of the current computational research framework.

Its purpose is to distinguish demonstrated computational capabilities from assumptions, unresolved scientific questions and future validation requirements.

The framework is intended for exploratory research, methodological development and comparative scenario analysis.

It is not currently intended for operational geothermal reservoir forecasting or commercial investment decisions.

## 2. Classification of Scientific Evidence

The research framework contains several distinct categories of evidence.

| Evidence category | Current interpretation |
|---|---|
| Laboratory observations | Direct experimental permeability measurements |
| Analytical solutions | Mathematical predictions under defined assumptions |
| Numerical solutions | Computational approximations of the governing model |
| Thermal estimates | Derived engineering scenario calculations |
| Economic estimates | Conditional financial scenario calculations |
| Uncertainty analysis | Outcomes under assumed parameter distributions |
| Software verification | Consistency with implemented verification cases |
| Computational reproduction | Agreement between documented computational environments |
| External physical validation | Not yet established |

Agreement within one category does not automatically establish validity in another category.

## 3. Experimental Sample Limitations

The reconciled permeability dataset contains 72 observations from one carbonate limestone specimen, identified as B9.

Although the dataset contains multiple pressure levels, loading histories and recovery times, these observations do not represent 72 independent rock specimens.

The dataset does not establish:

- Population-level variability between reservoir rocks.
- Statistical representativeness of geothermal reservoirs.
- General applicability across different lithologies.
- Independent specimen-to-specimen reproducibility.
- Field-scale permeability distributions.

The experimental results must therefore be interpreted as specimen-specific observations.

## 4. Lithological Transfer Limitations

The original experimental specimen is carbonate limestone.

Geothermal reservoirs may contain sandstone, carbonate, crystalline basement, volcanic rocks or other geological formations.

Different lithologies may exhibit substantially different:

- Pore structures.
- Fracture characteristics.
- Stress-dependent permeability responses.
- Mineralogical compositions.
- Chemical reaction mechanisms.
- Thermal expansion behaviour.
- Mechanical deformation mechanisms.

The current framework does not establish that the measured carbonate permeability response is representative of sandstone or crystalline geothermal reservoirs.

Transfer to other geological formations requires independent experimental evidence.

## 5. Experimental Data Reconciliation Limitations

Historical dataset versions were reconciled for permeability observations.

Permeability values were consistent across the investigated versions.

However, historical column definitions associated with porosity, pore volume and compressibility require additional investigation.

These properties were deliberately excluded from the current modelling framework.

Consequently, the current project does not establish:

- A validated porosity-permeability relationship.
- A calibrated pore-volume evolution model.
- A verified compressibility constitutive law.
- A complete coupled petrophysical hysteresis model.

Further reconciliation against original laboratory records is required before incorporating these quantities.

## 6. Pressure and Effective-Stress Limitations

Historical hydrostatic loading pressure and permeability measurement pressure are treated as distinct experimental variables.

Neither quantity is automatically equivalent to in-situ reservoir effective stress.

A complete effective-stress interpretation would require additional information concerning:

- Total stress.
- Pore-fluid pressure.
- Stress boundary conditions.
- Biot effective-stress parameters.
- Rock mechanical properties.
- Experimental loading and unloading protocols.

The current framework does not solve a coupled effective-stress evolution problem.

The observed permeability changes are therefore described as pressure-history-dependent experimental responses.

## 7. Recovery-Time Limitations

The experimental recovery dataset contains three measured recovery times for each historical loading condition and measurement-pressure combination.

Sixteen pressure-specific recovery curves are constructed from these observations.

These curves are not independent specimen-level experiments.

The limited number of measured recovery times restricts the identification of:

- General recovery kinetics.
- Characteristic relaxation times.
- Long-term asymptotic permeability.
- Multiple competing recovery mechanisms.
- General constitutive recovery parameters.

Piecewise linear and PCHIP interpolation are used only within measured recovery-time intervals.

No extrapolation beyond these intervals is performed.

Historical loading measurements are not treated as experimentally observed zero-time recovery measurements.

The interpolated curves should not be interpreted as independently validated recovery laws.

## 8. Laboratory-to-Field Scaling Limitations

Experimentally observed permeability ratios are transferred to an idealized near-wellbore region.

This transfer provides a laboratory-informed modelling assumption.

It does not constitute a validated physical upscaling procedure.

The framework does not explicitly account for:

- Representative elementary volume requirements.
- Scale-dependent permeability.
- Natural fracture networks.
- Reservoir-scale heterogeneity.
- Anisotropic permeability tensors.
- Spatially variable stress conditions.
- Geological discontinuities.
- Reservoir connectivity.

Independent laboratory and field-scale datasets are required to establish defensible scaling relationships.

## 9. Hydraulic Model Limitations

The hydraulic model assumes steady-state, single-phase, incompressible radial Darcy flow.

The reservoir is represented using two concentric regions with piecewise homogeneous permeability.

The model does not explicitly resolve:

- Transient pressure diffusion.
- Multiphase fluid flow.
- Non-Darcy flow.
- Complex well completion geometry.
- Wellbore storage.
- Fracture propagation.
- Discrete fracture networks.
- Three-dimensional reservoir heterogeneity.
- Hydraulic interference between multiple wells.
- Complete production-injection doublet behaviour.

The radial-flow solution is therefore applicable to the documented idealized configuration rather than arbitrary geothermal reservoir geometries.

## 10. Stimulation Mechanism Limitations

The investigated stimulation scenarios use hypothetical permeability multipliers and altered-zone radii.

These variables represent simplified hydraulic outcomes.

They do not explicitly simulate the physical or chemical processes responsible for permeability enhancement.

The current framework does not resolve:

- Hydraulic fracture initiation.
- Fracture propagation and closure.
- Mechanical shear stimulation.
- Chemical dissolution.
- Mineral precipitation.
- Reactive transport.
- Thermal cracking.
- Proppant transport.
- Induced seismicity.
- Stimulation-fluid chemistry.

The hypothetical permeability multipliers must not be interpreted as experimentally measured stimulation efficiencies.

The altered-zone radius must not be interpreted as a directly predicted fracture length.

## 11. Numerical Verification Limitations

The finite-volume solver was verified against analytical radial-flow solutions.

Verification includes mesh refinement, pressure-profile comparisons, mass conservation, permeability contrasts and limiting-case behaviour.

These checks establish numerical consistency within the investigated governing equations and configurations.

However, agreement with an analytical solution does not demonstrate that the governing equations adequately represent every physical process in an actual geothermal reservoir.

The logarithmically integrated transmissibility formulation reproduces the analytical radial resistance for interface-aligned meshes.

Its near floating-point agreement should not be interpreted as evidence of general numerical accuracy for arbitrary geological geometries.

Further verification is required when extending the solver to transient, multidimensional or coupled physical models.

## 12. Thermal Model Limitations

The thermal-performance model estimates useful thermal power from volumetric flow rate, assumed fluid properties and prescribed production and injection temperatures.

The temperature difference is an input rather than a prediction.

The framework does not explicitly simulate:

- Transient reservoir heat transport.
- Conductive and advective heat exchange.
- Thermal breakthrough.
- Reservoir heat depletion.
- Temperature-dependent fluid properties.
- Temperature-dependent rock properties.
- Wellbore heat losses.
- Surface heat-exchanger losses.
- Long-term thermal sustainability.

Annual thermal-energy estimates represent annualized operating scenarios.

They should not be interpreted as independently validated forecasts of sustainable geothermal heat production.

## 13. Pumping-Energy Limitations

The pumping-energy model uses a simplified hydraulic pressure-difference representation.

The deterministic reference case uses a pressure proxy of 5 MPa.

The model does not independently calculate:

- Production-well lift requirements.
- Injection-well hydraulic resistance.
- Wellbore friction losses.
- Surface pipeline losses.
- Heat-exchanger pressure losses.
- Auxiliary equipment electricity consumption.
- Complete pump operating characteristics.

The ratio of thermal power to modelled pumping power is not equivalent to the coefficient of performance of a complete geothermal energy system.

Additional engineering analysis is required for system-level energy-efficiency assessment.

## 14. Economic Model Limitations

The economic framework evaluates discounted heat revenues, pumping electricity expenditure, capital expenditure and simplified operating expenditure.

The economic assumptions are illustrative rather than site-specific.

The model does not provide a complete representation of:

- Exploration expenditure.
- Geological exploration risk.
- Detailed drilling and completion costs.
- Financing structures.
- Taxation.
- Government subsidies.
- Insurance expenditure.
- Regulatory compliance costs.
- Decommissioning obligations.
- Commercial heat-network infrastructure.
- Contractual heat-demand uncertainty.
- Unplanned operational interruptions.

The calculated NPV, LCOH and payback metrics are conditional on the implemented assumptions.

They should not be interpreted as bankable feasibility estimates.

## 15. Stimulation-Cost Limitations

The stimulation-cost model uses a hypothetical fixed component and a variable component dependent on altered-zone radius and permeability enhancement.

The cost-scaling exponents are uncertain scenario parameters.

The formulation has not been calibrated against:

- Commercial stimulation quotations.
- Actual geothermal stimulation campaigns.
- Site-specific drilling conditions.
- Chemical treatment costs.
- Equipment mobilization requirements.
- Regulatory and environmental compliance costs.

The calculated break-even stimulation expenditure is a conditional economic threshold within the model.

It does not establish an independently verified commercial stimulation budget.

## 16. Long-Term Performance Limitations

Annual reservoir permeability decline and stimulation-effect decay are represented using simplified multiplicative expressions.

These expressions are not derived from calibrated physical degradation mechanisms.

The model does not independently predict:

- Mineral precipitation rates.
- Fracture closure rates.
- Chemical stimulation persistence.
- Mechanical damage accumulation.
- Reservoir pressure depletion.
- Thermal depletion.
- Maintenance and restimulation schedules.

Long-term economic results are therefore conditional scenario projections rather than validated operational forecasts.

## 17. Uncertainty Distribution Limitations

The uncertainty framework uses independent triangular distributions for sixteen model inputs.

The distribution bounds and modes are exploratory assumptions.

They are not inferred from a statistically representative geothermal field dataset.

The framework does not explicitly represent:

- Correlation between geological properties.
- Dependence between temperature and fluid viscosity.
- Dependence between operating and economic parameters.
- Site-specific probability distributions.
- Extreme-event probability models.
- Structural model uncertainty.
- Bayesian posterior parameter distributions.

The calculated uncertainty intervals and outcome frequencies are conditional on the assumed input distributions and model structure.

They should not be interpreted as empirically calibrated confidence intervals or probabilities of commercial success.

## 18. Sensitivity Analysis Limitations

The global rank sensitivity analysis uses Spearman rank correlation.

Rank correlation identifies monotonic statistical associations between uncertain inputs and model outputs.

It does not establish causality.

It does not provide a complete decomposition of output variance.

Interactions between uncertain parameters may not be adequately represented by individual rank-correlation coefficients.

Additional sensitivity methods may be required to investigate:

- Non-monotonic relationships.
- Parameter interactions.
- Higher-order effects.
- Structural model uncertainty.
- Dependence between uncertain inputs.

The current sensitivity results should be interpreted as exploratory indicators of parameter importance.

## 19. Statistical Convergence Limitations

The statistical convergence assessment investigates six sample sizes and five random seeds for four selected design configurations.

The high-resolution comparison uses 20000-sample results.

These results provide a numerical reference rather than an exact statistical population solution.

Convergence of selected summary metrics does not establish that:

- All distribution tails are accurately resolved.
- All rare events are adequately represented.
- Every possible design configuration has converged.
- The assumed uncertainty distributions are physically valid.

The implemented convergence tolerances are project-specific numerical criteria.

They are not externally established geothermal industry acceptance standards.

## 20. Optimization Limitations

The optimization framework investigates a discrete design space.

The principal design variables are altered-zone radius and permeability multiplier.

The final Pareto assessment includes 24 stimulated designs and two operating-mode-specific no-stimulation baselines.

The identified Pareto-efficient configurations depend on:

- The investigated design alternatives.
- The selected economic objectives.
- The assumed parameter distributions.
- The stimulation-cost formulation.
- The hydraulic operating strategy.
- The modelled project lifetime.

The design with the highest mean incremental NPV is not necessarily the design with the lowest economic risk or lowest LCOH.

The current framework does not establish a continuous global optimum.

It does not resolve operational constraints such as induced seismicity, fracture containment, equipment limitations or environmental restrictions.

## 21. Software Verification and Coverage Limitations

The final software verification suite contains 470 passing tests.

These tests address experimental data integrity, analytical formulations, numerical behaviour, interpolation, thermal calculations, economic calculations, uncertainty analysis and optimization.

The heuristic scientific-function coverage assessment identified 53 potential scientific functions.

The reported executable-line coverage within this classified subset was approximately 65.75 percent.

This classification is heuristic rather than an independently established scientific software standard.

Passing tests do not establish that every possible input, execution path or physical mechanism has been verified.

Uncovered code and untested parameter combinations remain.

Software verification does not substitute for external scientific validation.

## 22. Computational Reproducibility Limitations

The final isolated-environment reproduction demonstrated agreement across 43 selected scientific output files.

All 43 selected files matched at the content-byte level.

Forty-two stored files matched directly by SHA-256.

The remaining compressed file matched exactly after decompression.

The reproduction was conducted by the project author using a newly created isolated software environment.

It was not an independent third-party replication.

The selected output manifest does not represent every historical audit file or every generated project artifact.

Full cross-platform reproduction of the complete scientific workflow remains outstanding.

Computational reproducibility establishes repeatability of the documented implementation under the investigated configuration.

It does not establish that the underlying physical assumptions are universally valid.

## 23. External Validation Limitations

Independent geothermal field-scale validation has not yet been established.

The framework has not been calibrated and validated against a complete external geothermal stimulation dataset.

A future validation programme should investigate:

- Independent laboratory permeability measurements.
- Pre-stimulation and post-stimulation hydraulic observations.
- Production and injection pressure measurements.
- Flow-rate measurements.
- Reservoir geometry and geological properties.
- Thermal production histories.
- Stimulation treatment information.
- Independent economic and operational records.

Calibration and validation datasets should be separated where sufficient observations are available.

External validation should evaluate model discrepancies, parameter uncertainty and predictive performance.

## 24. Literature and Peer-Review Status

The current framework represents independent computational research.

Comprehensive geothermal literature verification remains outstanding.

The research has not yet completed external scientific peer review.

The originality of the complete research contribution must be assessed through a systematic comparison with existing geothermal stimulation, radial-flow modelling, uncertainty quantification and techno-economic studies.

The current project documentation should not be interpreted as a peer-reviewed journal publication.

## 25. Appropriate and Inappropriate Applications

| Application | Current suitability |
|---|---|
| Exploratory hydraulic modelling | Appropriate within assumptions |
| Analytical and numerical benchmarking | Appropriate |
| Comparative permeability scenarios | Appropriate |
| Illustrative thermal calculations | Appropriate |
| Conditional economic sensitivity analysis | Appropriate |
| Computational research training | Appropriate |
| Reproducible scientific workflow development | Appropriate |
| Hypothesis generation | Appropriate |
| Site-specific reservoir forecasting | Not yet established |
| Operational stimulation design | Not yet established |
| Commercial investment appraisal | Not established |
| Safety-critical geothermal decisions | Not appropriate |
| Generalized constitutive rock modelling | Not established |
| Independently validated field prediction | Not established |

## 26. Priority Research Requirements

The principal requirements for extending the scientific validity of the framework are:

1. Comprehensive and independently verified literature review.
2. Reconciliation of remaining original petrophysical records.
3. Acquisition of independent laboratory and geothermal field datasets.
4. Development of defensible calibration procedures.
5. Validation against held-out observations.
6. Investigation of laboratory-to-field scaling relationships.
7. Extension to transient hydraulic and thermal processes.
8. Investigation of coupled physical and chemical stimulation mechanisms.
9. Development of site-specific economic assumptions.
10. Independent computational replication and external peer review.

These activities represent future research requirements rather than completed project outcomes.

## 27. Final Scope Statement

The current project provides a laboratory-informed, computationally verified and reproducible research framework for investigating simplified near-wellbore permeability alteration and its conditional hydraulic, thermal and economic implications.

Its principal demonstrated strengths are methodological integration, numerical verification, transparent assumptions, software testing and computational reproducibility.

Its principal unresolved limitations concern experimental representativeness, physical upscaling, external calibration, field-scale validation and independent scientific review.

The framework should be used within these documented boundaries.

---

**End of Scientific Limitations and Scope of Applicability**
