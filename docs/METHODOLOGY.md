
# Scientific and Computational Methodology

**Project:** Laboratory-Informed Near-Wellbore Flow Modelling and Risk-Based Techno-Economic Assessment of Tight Geothermal Reservoir Stimulation

**Author:** Saeed Shaterian Bidgoli

**Document version:** 1.0

**Date:** December 2026

## 1. Methodological Overview

The research framework integrates laboratory permeability observations with analytical and numerical hydraulic modelling, thermal-performance estimation, discounted economic assessment, uncertainty quantification and multi-objective optimization.

The methodology distinguishes four categories of evidence:

1. Direct laboratory observations.
2. Analytical and numerical model predictions.
3. Hypothetical engineering and economic scenarios.
4. Computational verification and reproducibility evidence.

These categories are not interchangeable.

The current framework investigates physical and economic mechanisms under documented assumptions rather than providing a calibrated field-scale geothermal prediction.

## 2. Experimental Data Foundation

The experimental dataset originates from the author's 2017 MSc thesis:

*Hysteresis of Reservoir Rock Petrophysical Properties Due to Changes in Hydrostatic Pressure and Drilling Mud Weight.*

Islamic Azad University, Science and Research Branch, Tehran, Iran.

The reconciled dataset contains 72 permeability observations from carbonate limestone specimen B9.

The experimental structure consists of:

- Eight permeability measurement-pressure levels.
- Two historical hydrostatic loading pressures.
- Nine experimental stage/time combinations.
- Six recovery-time groups.

The measurement-pressure levels are:

800, 1500, 2200, 2900, 3600, 4300, 5000 and 5700 psi.

The historical loading pressures are 5000 and 7000 psi.

Recovery observations following the 5000 psi loading history were obtained at 26, 294 and 381 hours.

Recovery observations following the 7000 psi loading history were obtained at 96, 197 and 730 hours.

Historical loading pressure and permeability measurement pressure are treated as distinct experimental variables.

Neither quantity is automatically interpreted as reservoir effective stress.

## 3. Data Reconciliation and Unit Conversion

The computational workflow uses reconciled permeability observations.

Historical dataset versions were compared using specimen identifiers, measurement pressure, experimental stage and recovery time.

Permeability values were consistent across the investigated historical versions.

Porosity, pore volume and compressibility were excluded from the current framework because their historical column definitions require additional reconciliation.

Permeability is converted from millidarcies to square metres using:

$$
1\ \mathrm{mD}=9.869233\times10^{-16}\ \mathrm{m^2}
$$

Pressure conversion follows:

$$
1\ \mathrm{psi}=6894.757293\ \mathrm{Pa}
$$

The public experimental dataset is located at:

`data/public/permeability_observations.csv`

Dataset provenance and limitations are documented separately.

## 4. Matched-Pressure Permeability Analysis

Permeability observations from different experimental stages are compared at common measurement pressures.

The normalized permeability ratio is defined as:

$$
R_k(P_m,H,t)=
\frac{k(P_m,H,t)}{k_0(P_m)}
$$

where:

- $P_m$ is the permeability measurement pressure.
- $H$ represents the historical loading condition.
- $t$ is the recovery time.
- $k_0$ is the initial permeability at the same measurement pressure.

The relative permeability reduction is:

$$
D_k=100(1-R_k)
$$

At a common measurement pressure of 5700 psi:

| Experimental condition | Permeability (mD) |
|---|---:|
| Initial loading | 0.822 |
| 5000 psi historical loading | 0.534 |
| 7000 psi historical loading | 0.445 |
| Recovery after 730 hours following 7000 psi loading | 0.589 |

The corresponding permeability reduction following the 7000 psi loading history is approximately 45.86%.

The remaining reduction after 730 hours of recovery is approximately 28.35%.

These observations describe pressure-history-dependent permeability behaviour in one laboratory specimen.

## 5. Analytical Radial-Flow Model

The hydraulic framework assumes steady-state, single-phase, incompressible radial Darcy flow.

For a homogeneous reservoir:

$$
Q_0=
\frac{2\pi k_0 h\Delta p}
{\mu\ln(r_e/r_w)}
$$

where:

| Symbol | Definition | SI unit |
|---|---|---|
| $Q_0$ | Volumetric flow rate | m3/s |
| $k_0$ | Reservoir permeability | m2 |
| $h$ | Reservoir thickness | m |
| $\Delta p$ | Hydraulic pressure difference | Pa |
| $\mu$ | Dynamic viscosity | Pa s |
| $r_w$ | Well radius | m |
| $r_e$ | External reservoir radius | m |

The deterministic reference parameters are:

| Parameter | Value |
|---|---:|
| Reservoir permeability | 0.822 mD |
| Reservoir thickness | 50 m |
| Well radius | 0.1 m |
| External radius | 500 m |
| Dynamic viscosity | 0.0003 Pa s |
| Hydraulic pressure difference | 5 MPa |

These parameters define an illustrative modelling configuration rather than a calibrated geothermal reservoir.

## 6. Near-Wellbore Permeability Alteration

The reservoir is represented by two concentric hydraulic regions.

The inner region extends from the well radius to the altered-zone radius.

The outer region extends from the altered-zone radius to the external reservoir boundary.

The permeability distribution is:

$$
k(r)=
\begin{cases}
k_s,&r_w\leq r<r_s\\
k_0,&r_s\leq r\leq r_e
\end{cases}
$$

The corresponding Hawkins-type skin factor is:

$$
s=
\left(\frac{k_0}{k_s}-1\right)
\ln\left(\frac{r_s}{r_w}\right)
$$

The modified radial flow rate is:

$$
Q=
\frac{2\pi k_0h\Delta p}
{\mu[\ln(r_e/r_w)+s]}
$$

An equivalent formulation based on two-zone hydraulic resistance is:

$$
Q=
\frac{2\pi h\Delta p}
{\mu\left[
\frac{\ln(r_s/r_w)}{k_s}
+
\frac{\ln(r_e/r_s)}{k_0}
\right]}
$$

The two formulations provide an analytical consistency benchmark.

Positive skin represents reduced near-wellbore permeability.

Negative skin represents enhanced near-wellbore permeability.

Zero skin represents the homogeneous reference configuration.

## 7. Productivity Assessment

The relative productivity ratio under a common pressure difference is:

$$
R_J=\frac{Q}{Q_0}
$$

The relative productivity change is:

$$
\Delta J_{\%}=100(R_J-1)
$$

Experimentally observed permeability ratios are transferred to the altered-zone model through:

$$
k_s=k_0R_k
$$

This transfer is a modelling assumption.

It does not establish a direct laboratory-to-field scaling relationship.

Hypothetical stimulation scenarios are defined using:

$$
M=\frac{k_s}{k_0}
$$

The investigated stimulation multipliers include 2, 5 and 10.

These enhancement factors are hypothetical engineering scenarios rather than measured stimulation outcomes.

## 8. Finite-Volume Numerical Formulation

The steady radial-flow governing equation is:

$$
\frac{1}{r}
\frac{d}{dr}
\left(
r\frac{k(r)}{\mu}
\frac{dp}{dr}
\right)=0
$$

The numerical domain is discretized using radial finite-volume cells.

The permeability interface is aligned with a cell face.

Pressure is prescribed at the inner and outer boundaries.

The relative-pressure reference is:

$$
p(r_w)=0
$$

$$
p(r_e)=\Delta p
$$

These are relative modelling pressures rather than absolute reservoir pressures.

For each internal control volume, steady mass conservation requires:

$$
Q_{i+1/2}-Q_{i-1/2}=0
$$

Two transmissibility formulations are investigated:

1. Conventional radial face-area discretization.
2. Logarithmically integrated radial resistance.

The integrated hydraulic resistance between adjacent cell centres is:

$$
R_f=
\frac{\ln(r_f/r_i)}{k_i}
+
\frac{\ln(r_{i+1}/r_f)}{k_{i+1}}
$$

The corresponding transmissibility is:

$$
T_f=\frac{2\pi h}{\mu R_f}
$$

The resulting sparse linear system is solved using SciPy.

The numerical formulation is verified against the analytical two-zone radial-flow solution.

## 9. Numerical Verification

The numerical verification programme includes:

- Analytical flow-rate comparisons.
- Pressure-profile comparisons.
- Mesh refinement.
- Global and local mass conservation.
- Pressure monotonicity.
- Permeability-interface alignment.
- Limiting-case behaviour.
- Extended permeability-contrast scenarios.

The relative flow-rate error is:

$$
\varepsilon_Q=
\frac{|Q_{\mathrm{num}}-Q_{\mathrm{exact}}|}
{|Q_{\mathrm{exact}}|}
$$

The pressure root-mean-square error is:

$$
\mathrm{RMSE}_p=
\sqrt{
\frac{1}{N}
\sum_{i=1}^{N}
(p_i^{\mathrm{num}}-p_i^{\mathrm{exact}})^2
}
$$

The observed convergence order is estimated from successive grid refinements:

$$
p_{\mathrm{obs}}=
\frac{\ln(E_N/E_{2N})}{\ln(2)}
$$

The conventional discretization demonstrated approximately second-order convergence in the investigated configurations.

The logarithmically integrated formulation reproduced the analytical solution to near floating-point precision for interface-aligned meshes.

The latter agreement reflects the exact integration of radial resistance within the assumed model and should not be interpreted as independent physical validation.

## 10. Permeability Recovery Modelling

Recovery observations are grouped by historical loading condition and measurement pressure.

Sixteen pressure-specific recovery curves are investigated.

Each curve contains three measured recovery-time observations.

Two interpolation methods are used:

1. Piecewise linear interpolation.
2. Piecewise cubic Hermite interpolating polynomial (PCHIP).

Interpolation is restricted to the measured recovery-time intervals.

Extrapolation beyond the observed intervals is excluded.

Historical loading measurements are not treated as measured zero-time recovery observations.

Interpolated permeability ratios are incorporated into the quasi-steady radial-flow framework.

Analytical productivity predictions are cross-checked using the finite-volume solver at measured recovery times.

The resulting framework represents a laboratory-informed recovery sensitivity analysis rather than a general constitutive recovery law.

## 11. Geothermal Thermal-Performance Model

The volumetric flow rate is converted into mass flow rate:

$$
\dot{m}=\rho Q
$$

The useful thermal power is estimated as:

$$
\dot{Q}_{th}=
\dot{m}c_p(T_{prod}-T_{inj})
$$

The pumping power is estimated as:

$$
P_{pump}=
\frac{Q\Delta p_{pump}}{\eta_{pump}}
$$

The annual thermal energy in MWh is:

$$
E_{th}=
\frac{\dot{Q}_{th}\times8760\times CF}{10^6}
$$

The annual pumping electricity in MWh is:

$$
E_{pump}=
\frac{P_{pump}\times8760\times CF}{10^6}
$$

Power is expressed in watts in these annual-energy equations.

The reference thermal parameters are:

| Parameter | Value |
|---|---:|
| Fluid density | 1000 kg/m3 |
| Specific heat capacity | 4180 J/(kg K) |
| Production temperature | 120 degrees C |
| Injection temperature | 40 degrees C |
| Pump efficiency | 0.75 |
| Capacity factor | 0.90 |

The pumping-pressure requirement is represented using a simplified hydraulic pressure-difference proxy.

The model does not resolve full geothermal doublet hydraulics, injection-well losses, transient thermal depletion or thermal breakthrough.

## 12. Discounted Economic Assessment

The economic framework distinguishes full-project economics from incremental stimulation economics.

The general net present value formulation is:

$$
NPV=-C_0+
\sum_{t=1}^{L}
\frac{R_t-O_t}{(1+d)^t}
$$

where:

- $C_0$ is the initial capital expenditure.
- $R_t$ is annual revenue.
- $O_t$ is annual operating expenditure.
- $d$ is the discount rate.
- $L$ is the project lifetime.

Annual heat revenue is:

$$
R_t=E_{th,t}c_{heat}
$$

Annual pumping electricity expenditure is:

$$
C_{el,t}=E_{pump,t}c_{el}
$$

The deterministic reference assumptions include:

| Economic parameter | Reference value |
|---|---:|
| Project lifetime | 20 years |
| Discount rate | 7 percent |
| Heat price | 70 EUR/MWh |
| Electricity price | 150 EUR/MWh |
| Base capital expenditure | 1,500,000 EUR |
| Reference stimulation expenditure | 75,000 EUR |
| Base fixed annual operating expenditure | 30,000 EUR |

The annual additional fixed operating expenditure associated with stimulation is represented as one percent of stimulation expenditure.

These values are illustrative scenario assumptions.

## 13. Levelized Cost of Heat

The levelized cost of heat is calculated as:

$$
LCOH=
\frac{
C_0+\displaystyle\sum_{t=1}^{L}
\frac{O_t}{(1+d)^t}
}{
\displaystyle\sum_{t=1}^{L}
\frac{E_{th,t}}{(1+d)^t}
}
$$

The resulting unit is EUR/MWh.

The cost formulation includes capital expenditure and the modelled operating expenditures.

It does not represent a comprehensive commercial geothermal project cost estimate.

## 14. Incremental Stimulation Economics

Incremental stimulation NPV is defined as:

$$
\Delta NPV=
NPV_{\mathrm{stimulated}}-
NPV_{\mathrm{baseline}}
$$

An equivalent incremental cash-flow formulation is:

$$
\Delta NPV=
-C_s+
\sum_{t=1}^{L}
\frac{
\Delta R_t-\Delta O_t
}{(1+d)^t}
$$

where $C_s$ is stimulation expenditure.

The incremental economic assessment considers additional heat revenue, changes in pumping electricity expenditure and additional fixed operating expenditure.

Positive incremental NPV indicates an economic improvement relative to the modelled unstimulated baseline.

It does not necessarily indicate a positive full-project NPV.

Break-even stimulation expenditure is evaluated under the documented cost and operating assumptions.

## 15. Operating Strategies

Two hydraulic operating strategies are investigated.

### 15.1 Constant-Pressure Operation

The hydraulic pressure difference remains fixed at the sampled operating value.

Near-wellbore permeability enhancement increases the modelled flow rate.

The associated economic benefit primarily originates from additional thermal-energy production, subject to additional pumping electricity requirements.

### 15.2 Matched-Baseline-Flow Operation

The stimulated flow rate is constrained to match the corresponding baseline flow rate.

Permeability enhancement reduces the pressure requirement for that flow rate.

The potential economic benefit primarily originates from pumping electricity savings.

The matched flow may decline over the project lifetime.

Therefore, this operating strategy should not be interpreted as temporally constant production.

## 16. Long-Term Scenario Representation

The uncertainty framework incorporates illustrative annual reservoir productivity decline and stimulation-effect decay.

The effective reservoir permeability is represented as:

$$
k_t=k_0(1-\delta)^{t-1}
$$

The stimulation multiplier evolves according to:

$$
M_t=1+(M_0-1)(1-\lambda)^{t-1}
$$

where:

- $\delta$ is the assumed annual reservoir permeability decline parameter.
- $\lambda$ is the assumed annual stimulation-effect decay parameter.

These expressions are scenario-based representations rather than calibrated physical degradation laws.

## 17. Global Uncertainty Analysis

The uncertainty framework uses Latin hypercube sampling.

Sixteen input parameters represent geological, hydraulic, thermal, operational and economic uncertainty.

The parameters include:

- Reservoir permeability.
- Reservoir thickness.
- Dynamic viscosity.
- Hydraulic pressure difference.
- Production temperature.
- Injection temperature.
- Pump efficiency.
- Capacity factor.
- Heat price.
- Electricity price.
- Discount rate.
- Base capital expenditure.
- Annual reservoir decline.
- Stimulation-effect decay.
- Stimulation-cost radius exponent.
- Stimulation-cost multiplier exponent.

Independent triangular distributions are used for the exploratory uncertainty scenarios.

The principal uncertainty analysis uses 10,000 sampled parameter combinations.

The same sampled parameter combinations are applied across alternative designs to support paired design comparisons.

The assumed distributions are not empirically calibrated geothermal-site distributions.

Consequently, calculated outcome frequencies are conditional on the assumed uncertainty model.

## 18. Stimulation-Cost Representation

The hypothetical stimulation expenditure is represented using a radius-dependent and permeability-enhancement-dependent cost function:

$$
C_s=
25000+
50000
\left(\frac{r_s}{1\ \mathrm{m}}\right)^\alpha
\left(\frac{M-1}{4}\right)^\beta
$$

for stimulation multipliers greater than one.

For the no-stimulation baseline:

$$
C_s=0
$$

The exponents $\alpha$ and $\beta$ represent uncertain cost-scaling assumptions.

The reference design with a one-metre altered-zone radius and a permeability multiplier of five produces a stimulation expenditure of 75,000 EUR.

The cost function is illustrative and has not been calibrated against commercial stimulation quotations.

## 19. Sensitivity and Statistical Convergence

Global rank sensitivity is investigated using Spearman rank correlation.

The analysis examines relationships between uncertain inputs and economic performance metrics.

The investigated metrics include:

- Incremental stimulation NPV.
- Full-project NPV.
- Stimulated LCOH.

Rank correlation is used as an exploratory measure of monotonic association.

It does not provide a complete variance decomposition or establish causality.

Statistical convergence is investigated using sample sizes of:

500, 1000, 2500, 5000, 10000 and 20000.

Five random seeds are used.

The investigated convergence metrics include:

- Mean incremental NPV.
- Fifth-percentile incremental NPV.
- Ninety-fifth-percentile incremental NPV.
- Positive incremental NPV share.
- Mean LCOH.

The high-resolution sampling results provide a numerical comparison reference rather than an exact population solution.

## 20. Multi-Objective Optimization

The stimulation design variables are altered-zone radius and permeability multiplier.

The investigated altered-zone radii are:

0.2, 1, 5 and 20 metres.

The investigated permeability multipliers are:

2, 5 and 10.

A no-stimulation baseline is also included.

The final economic Pareto assessment considers:

1. Minimization of mean stimulation expenditure.
2. Maximization of mean incremental NPV.
3. Maximization of fifth-percentile incremental NPV.
4. Minimization of mean LCOH.

A design is Pareto dominated when another design is no worse in all selected objectives and strictly better in at least one objective, subject to the implemented numerical tolerance.

Pareto efficiency depends on the selected objective set.

The analysis is restricted to the investigated discrete design alternatives.

It does not establish a continuous global optimum.

## 21. Computational Verification and Reproducibility

The final software verification suite contains 470 tests.

The scientific workflow was reproduced in an isolated environment using pinned software dependencies and without transferring previously generated scientific outputs.

The final regression audit compared 43 selected scientific output files.

All 43 files matched numerically and at the content-byte level.

Forty-two stored files matched directly by SHA-256.

The remaining compressed file matched exactly after decompression.

The computational verification evidence is documented in:

[Reproducibility Report V2](../reports/REPRODUCIBILITY_REPORT_V2.md)

Computational reproducibility demonstrates consistency of the documented workflow under the investigated configuration.

It does not establish independent field-scale predictive accuracy.

## 22. Methodological Boundaries

The current framework is subject to the following principal boundaries:

- One experimental carbonate limestone specimen.
- Simplified steady-state radial hydraulics.
- Hypothetical near-wellbore stimulation enhancement.
- No calibrated laboratory-to-field scaling relationship.
- No fully coupled thermo-hydro-mechanical formulation.
- No transient reservoir heat-transport solution.
- No complete geothermal doublet hydraulic representation.
- Exploratory economic and uncertainty assumptions.
- Incomplete scientific code coverage.
- No independent field-scale validation.
- No independent third-party replication.

The current research contribution is a laboratory-informed, computationally verified and reproducible modelling framework.

Further external evidence is required before the framework can be used for site-specific geothermal engineering predictions.

---

**End of Scientific and Computational Methodology**
