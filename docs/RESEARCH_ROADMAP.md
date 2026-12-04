
# Scientific Research and Development Roadmap

**Project:** Laboratory-Informed Near-Wellbore Flow Modelling and Risk-Based Techno-Economic Assessment of Tight Geothermal Reservoir Stimulation

**Author:** Saeed Shaterian Bidgoli

**Document version:** 1.0

**Date:** December 2026

## 1. Research Vision

The long-term research objective is to develop a physically defensible, experimentally informed and computationally reproducible framework for investigating stimulation strategies in low-permeability geothermal reservoirs.

The current framework integrates laboratory permeability observations, analytical hydraulics, numerical modelling, thermal-performance assessment, techno-economic analysis, uncertainty quantification and multi-objective optimization.

Future research will progressively extend the framework toward externally validated geothermal reservoir modelling.

## 2. Current Research Baseline

The current research baseline includes:

| Research component | Current status |
|---|---|
| Experimental permeability reconciliation | Completed |
| Analytical radial-flow modelling | Completed within current scope |
| Finite-volume hydraulic modelling | Completed within current scope |
| Extended numerical verification | Passed |
| Permeability-history integration | Completed within measured intervals |
| Thermal-performance assessment | Exploratory model completed |
| Deterministic economic assessment | Exploratory model completed |
| Global uncertainty analysis | Completed under assumed distributions |
| Statistical convergence assessment | Passed for selected metrics and designs |
| Multi-objective optimization | Completed for investigated discrete designs |
| Software verification | 470 tests passed |
| Computational reproduction | 43 scientific output files matched |
| External physical validation | Pending |
| Independent third-party replication | Pending |
| Peer-reviewed publication | Pending |

The current implementation provides a computational foundation for subsequent research rather than a completed field-scale geothermal forecasting system.

## 3. Research Development Principles

Future development will follow the following principles:

- Preserve experimental data provenance.
- Distinguish measured quantities from assumed parameters.
- Maintain transparent governing equations.
- Verify numerical implementations before physical interpretation.
- Separate calibration and validation observations.
- Quantify parameter and structural uncertainty.
- Preserve reproducibility across research versions.
- Document unsuccessful results and model discrepancies.
- Avoid unsupported laboratory-to-field extrapolation.
- Maintain clear scientific limitations.

## 4. Work Package 1: Literature Review and Scientific Positioning

### Objective

Establish the scientific context and assess the originality of the current research contribution.

### Research activities

- Review geothermal reservoir stimulation literature.
- Investigate soft mechanical and chemical stimulation approaches.
- Review stress-dependent permeability and permeability hysteresis.
- Examine near-wellbore hydraulic resistance and skin-factor formulations.
- Review laboratory-to-field permeability scaling.
- Investigate geothermal thermal-performance modelling.
- Review stimulation techno-economic assessment.
- Examine uncertainty quantification and risk-based optimization methods.

### Expected deliverables

- Verified bibliographic database.
- Literature comparison matrix.
- DOI-verified reference collection.
- Research-gap assessment.
- Revised scientific research questions.
- Evidence-based assessment of methodological originality.

### Completion criteria

Bibliographic records and scientific claims must be checked against original publications or authoritative publisher records.

The originality of the research must not be inferred solely from the integration of existing computational methods.

## 5. Work Package 2: Experimental Data Reconciliation

### Objective

Extend the reliability and completeness of the experimental petrophysical foundation.

### Research activities

- Re-examine original laboratory records.
- Reconcile porosity, pore-volume and compressibility definitions.
- Confirm experimental units and measurement protocols.
- Investigate additional available rock specimens.
- Assess measurement uncertainty.
- Document experimental boundary conditions.
- Evaluate the availability of independent repeat measurements.

### Expected deliverables

- Audited experimental data dictionary.
- Reconciled petrophysical datasets.
- Updated experimental provenance documentation.
- Measurement-uncertainty assessment.
- Specimen-specific comparison report.

### Completion criteria

Additional petrophysical variables should only be incorporated after their definitions, units and experimental provenance have been resolved.

## 6. Work Package 3: Independent Data Acquisition

### Objective

Identify external laboratory and geothermal field datasets suitable for calibration and validation.

### Target observations

- Pre-stimulation pressure and flow-rate measurements.
- Post-stimulation pressure and flow-rate measurements.
- Production and injection well information.
- Reservoir geometry.
- Reservoir lithology and permeability.
- Stimulation treatment characteristics.
- Thermal production histories.
- Operational and economic information.

### Research activities

- Identify publicly accessible geothermal research datasets.
- Evaluate dataset licensing and redistribution conditions.
- Assess measurement completeness.
- Investigate temporal resolution and measurement uncertainty.
- Determine compatibility with the current model assumptions.
- Establish reproducible data-processing workflows.

### Expected deliverables

- External dataset inventory.
- Dataset suitability assessment.
- Data-quality and provenance reports.
- Reproducible external-data processing scripts.

### Completion criteria

Datasets must contain sufficient independent observations to support a defensible model comparison.

Public availability alone does not establish scientific suitability.

## 7. Work Package 4: Hydraulic Calibration and Validation

### Objective

Evaluate the predictive capability of the near-wellbore hydraulic framework against independent observations.

### Research activities

- Define identifiable calibration parameters.
- Investigate parameter sensitivity.
- Establish physically defensible parameter bounds.
- Separate calibration and validation observations.
- Estimate model parameters using calibration data.
- Predict held-out hydraulic observations.
- Evaluate prediction errors and systematic bias.
- Investigate model structural discrepancies.

### Potential validation metrics

- Mean absolute error.
- Root-mean-square error.
- Relative prediction error.
- Systematic prediction bias.
- Predictive interval coverage, where applicable.

### Expected deliverables

- Calibration methodology.
- Calibrated parameter estimates.
- Independent validation results.
- Prediction-versus-observation comparisons.
- Model applicability assessment.

### Completion criteria

Validation criteria must be defined according to the intended application and measurement uncertainty.

A successful calibration fit must not be interpreted as independent predictive validation.

## 8. Work Package 5: Transient Hydraulic Modelling

### Objective

Extend the steady-state radial-flow framework toward time-dependent reservoir pressure modelling.

### Research activities

- Introduce fluid and rock storage terms.
- Formulate transient radial pressure diffusion.
- Develop implicit time-integration methods.
- Investigate time-step convergence.
- Implement pressure-dependent operating conditions.
- Evaluate transient well response.
- Investigate variable permeability distributions.
- Compare numerical results with suitable analytical benchmarks.

### Expected deliverables

- Transient hydraulic governing equations.
- Verified time-dependent numerical solver.
- Spatial and temporal convergence assessments.
- Transient pressure and productivity predictions.
- Updated software verification suite.

### Completion criteria

The transient implementation must satisfy analytical benchmark comparisons, conservation checks and documented spatial and temporal convergence requirements.

## 9. Work Package 6: Thermo-Hydraulic Modelling

### Objective

Replace prescribed thermal-performance assumptions with a physically based transient heat-transport representation.

### Research activities

- Formulate conductive and advective heat transport.
- Introduce rock and fluid thermal properties.
- Investigate temperature-dependent fluid properties.
- Evaluate reservoir heat depletion.
- Investigate thermal breakthrough.
- Assess production-temperature evolution.
- Investigate production-injection well interactions.
- Quantify sustainable thermal-energy extraction.

### Expected deliverables

- Coupled thermo-hydraulic model.
- Verified heat-transport solver.
- Thermal breakthrough scenarios.
- Time-dependent production-temperature predictions.
- Revised long-term energy estimates.

### Completion criteria

The thermal model must be verified against appropriate heat-transport benchmarks before independent physical validation is attempted.

## 10. Work Package 7: Geomechanical and Chemical Stimulation

### Objective

Investigate physically based mechanisms responsible for permeability alteration in low-permeability geothermal reservoirs.

### Research activities

- Investigate effective-stress-dependent permeability.
- Develop experimentally informed constitutive relationships.
- Investigate fracture opening and closure.
- Evaluate mechanical shear stimulation.
- Investigate chemical dissolution and precipitation.
- Assess reactive-transport modelling requirements.
- Investigate interactions between thermal, hydraulic, mechanical and chemical processes.
- Evaluate stimulation-induced permeability evolution.

### Expected deliverables

- Constitutive permeability models.
- Mechanical stimulation modelling framework.
- Chemical stimulation modelling framework.
- Coupled-process sensitivity assessment.
- Experimental calibration requirements.
- Updated physical validation strategy.

### Completion criteria

Constitutive relationships must be supported by appropriate experimental observations.

Hypothetical permeability multipliers should not be presented as mechanistic stimulation predictions.

## 11. Work Package 8: Laboratory-to-Field Upscaling

### Objective

Develop defensible approaches for transferring laboratory observations into reservoir-scale modelling.

### Research activities

- Investigate representative elementary volume requirements.
- Examine permeability anisotropy.
- Investigate geological heterogeneity.
- Assess fracture-network contributions.
- Evaluate scale-dependent hydraulic properties.
- Investigate effective permeability representations.
- Compare alternative upscaling approaches.
- Quantify uncertainty introduced by scale transfer.

### Expected deliverables

- Upscaling methodology.
- Scale-sensitivity assessment.
- Laboratory-to-reservoir parameter mapping.
- Uncertainty bounds.
- Applicability criteria.

### Completion criteria

Upscaling relationships must be evaluated using independent experimental or field-scale evidence.

Direct transfer of specimen-scale permeability ratios should remain an explicitly documented assumption until validated.

## 12. Work Package 9: Advanced Techno-Economic Assessment

### Objective

Extend the current illustrative economic framework toward site-specific geothermal stimulation assessment.

### Research activities

- Investigate actual stimulation expenditure.
- Assess drilling and completion costs.
- Incorporate production and injection well costs.
- Improve pumping-energy estimates.
- Include maintenance and restimulation scenarios.
- Investigate heat-demand constraints.
- Evaluate alternative operating strategies.
- Assess site-specific economic uncertainty.
- Investigate long-term thermal-production economics.

### Expected deliverables

- Evidence-based economic parameter database.
- Revised stimulation-cost formulation.
- Site-specific economic scenarios.
- Updated NPV and LCOH assessments.
- Break-even stimulation analyses.
- Economic risk assessment.

### Completion criteria

Commercial conclusions must be supported by defensible cost information, documented operational assumptions and appropriate uncertainty analysis.

## 13. Work Package 10: Advanced Uncertainty Quantification

### Objective

Improve the representation of parameter uncertainty, dependence and model structural uncertainty.

### Research activities

- Investigate empirically supported input distributions.
- Assess parameter correlations.
- Investigate Bayesian calibration methods.
- Evaluate alternative sampling strategies.
- Examine variance-based sensitivity methods.
- Investigate parameter interactions.
- Assess model structural uncertainty.
- Evaluate predictive uncertainty using independent observations.

### Expected deliverables

- Revised uncertainty model.
- Parameter-dependence assessment.
- Global sensitivity comparison.
- Predictive uncertainty estimates.
- Statistical convergence documentation.

### Completion criteria

Uncertainty distributions should be supported by data or explicitly documented expert assumptions.

Conditional model outcome frequencies must remain distinguishable from empirically established probabilities.

## 14. Work Package 11: Advanced Optimization

### Objective

Extend the discrete stimulation-design comparison toward physically constrained and risk-aware optimization.

### Research activities

- Investigate continuous design variables.
- Introduce operational constraints.
- Evaluate stimulation feasibility constraints.
- Investigate robust optimization.
- Examine downside-risk objectives.
- Investigate multi-objective optimization algorithms.
- Assess sensitivity to objective selection.
- Evaluate design performance under alternative model assumptions.

### Expected deliverables

- Extended optimization framework.
- Physically constrained design space.
- Robust design comparisons.
- Risk-aware Pareto frontiers.
- Optimization verification tests.

### Completion criteria

Optimization results must be interpreted within the investigated model assumptions and feasible design space.

No claim of a globally optimal physical stimulation strategy should be made without sufficient mathematical and physical evidence.

## 15. Work Package 12: Software Quality and Reproducibility

### Objective

Maintain and improve the reliability, transparency and reproducibility of the computational implementation.

### Research activities

- Refactor reusable scientific functions.
- Improve input validation.
- Extend automated software tests.
- Increase coverage of critical scientific calculations.
- Introduce continuous integration.
- Investigate cross-platform reproducibility.
- Maintain pinned reproduction environments.
- Establish version-controlled scientific output manifests.
- Facilitate independent computational replication.

### Expected deliverables

- Improved modular software architecture.
- Expanded scientific verification suite.
- Automated test workflows.
- Cross-platform reproduction evidence.
- Versioned research releases.
- Updated reproducibility reports.

### Completion criteria

Software changes must be accompanied by appropriate regression checks and documented scientific verification.

Independent replication must be distinguished from author-conducted reproduction.

## 16. Work Package 13: Scientific Manuscript Development

### Objective

Develop a scientifically defensible manuscript suitable for external peer review.

### Proposed manuscript structure

1. Introduction and research context.
2. Literature review and research gap.
3. Experimental data and provenance.
4. Analytical and numerical methodology.
5. Verification and validation strategy.
6. Hydraulic and thermal results.
7. Techno-economic assessment.
8. Uncertainty and optimization results.
9. Scientific discussion.
10. Limitations and applicability.
11. Conclusions.
12. Data and code availability.

### Research activities

- Establish the manuscript's principal scientific contribution.
- Verify all bibliographic references.
- Compare results with existing research.
- Identify necessary external validation evidence.
- Prepare publication-quality figures.
- Audit equations, units and reported numerical results.
- Establish data and code availability statements.
- Select an appropriate journal based on the completed contribution.

### Completion criteria

The manuscript should clearly distinguish verified computational results from experimentally validated physical predictions.

Journal submission should follow a documented scientific readiness assessment.

## 17. Research Prioritization

| Priority | Research activity | Principal dependency |
|---|---|---|
| P0 | Public research repository release | Documentation, licensing and publication audit |
| P1 | Literature and DOI verification | Access to original publications |
| P1 | Independent dataset acquisition | Data availability and permissions |
| P1 | Experimental data reconciliation | Original laboratory records |
| P2 | Hydraulic calibration and validation | Suitable independent observations |
| P2 | Transient hydraulic modelling | Verified governing equations |
| P3 | Thermo-hydraulic extension | Thermal parameters and benchmark data |
| P3 | Geomechanical and chemical stimulation | Experimental and constitutive evidence |
| P3 | Laboratory-to-field upscaling | Independent multi-scale observations |
| P4 | Advanced economic and uncertainty modelling | Site-specific evidence |
| P4 | Advanced optimization | Verified physical and economic models |
| P5 | Manuscript submission | Scientific readiness assessment |

These priorities represent a proposed development sequence rather than fixed completion dates.

Several research activities may proceed in parallel when their prerequisites are satisfied.

## 18. Research Release Strategy

The initial public research release will document the current computationally verified framework.

Subsequent research releases may incorporate:

- Verified literature references.
- Additional experimental datasets.
- Independent hydraulic validation.
- Transient hydraulic modelling.
- Coupled thermo-hydraulic modelling.
- Mechanistic stimulation models.
- Improved economic assumptions.
- Advanced uncertainty quantification.
- Independent reproduction evidence.

Each release should identify its scientific scope, changes, verification results and unresolved limitations.

The initial public release does not imply completion of external scientific validation.

## 19. Potential Research Collaboration

The framework provides a basis for future collaboration in:

- Geothermal reservoir engineering.
- Experimental rock physics.
- Petrophysics.
- Reservoir geomechanics.
- Mechanical and chemical stimulation.
- Computational geoscience.
- Numerical reservoir modelling.
- Energy-system analysis.
- Techno-economic assessment.
- Scientific uncertainty quantification.

Potential collaboration may support access to independent datasets, laboratory facilities, field observations, specialist numerical methods and external scientific expertise.

No existing institutional collaboration or external endorsement is claimed.

## 20. Final Research Development Statement

The current project establishes a laboratory-informed, computationally verified and reproducible foundation for investigating near-wellbore permeability alteration in low-permeability geothermal reservoirs.

The next scientific development priorities are literature verification, independent data acquisition, experimental reconciliation and external hydraulic validation.

Longer-term development will investigate transient processes, coupled physical mechanisms, laboratory-to-field scaling and site-specific techno-economic performance.

The ultimate research objective is to develop a scientifically defensible framework capable of supporting validated geothermal stimulation assessments.

---

**End of Scientific Research and Development Roadmap**
