# B9 Laboratory Permeability Dataset

## Overview

This dataset contains 72 laboratory permeability observations
obtained from carbonate rock sample B9 during an experimental
investigation of pressure-dependent petrophysical hysteresis.

The dataset originates from the author's Master's thesis
completed in 2017 at the Science and Research Branch,
Islamic Azad University.

## Data Dictionary

| Column | Description | Unit |
|---|---|---|
| sample | Sample identifier | - |
| stage | Experimental loading or recovery stage | - |
| pressure_psi | Laboratory hydrostatic measurement pressure | psi |
| rest_time_hr | Recorded rest duration | h |
| permeability_mD | Measured permeability | mD |

## Experimental Structure

- One carbonate rock sample: B9
- 72 permeability observations
- Eight measurement pressure levels
- Nine experimental stage-time groups
- Historical loading pressures of 5000 and 7000 psi
- Recovery observations extending to 730 hours

## Data Integrity

SHA-256:

`748e4376f47ca2e90be1f1fd2a3abca7898561d84a810daff1c747a1f3556bab`

The permeability observations were reconciled against
historical dataset versions before preparation of this
public release.

## Scientific Limitations

This dataset does not constitute independent field-scale
validation of geothermal reservoir stimulation.

Laboratory hydrostatic measurement pressure is distinct
from historical loading pressure and must not be directly
interpreted as effective stress or reservoir pore pressure.

Hypothetical stimulation scenarios in the associated
computational models are not experimental observations.

Porosity, pore volume and pore compressibility have been
excluded pending verification of historical column definitions.

## Source and Attribution

Shaterian Bidgoli, S. (2017).
Hysteresis of Reservoir Rock Petrophysical Properties Due
to Changes in Hydrostatic Pressure and Drilling Mud Weight.
Master's thesis, Science and Research Branch,
Islamic Azad University.

## Redistribution and Licensing

Public redistribution permission has been confirmed
by the project author.

The dataset is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0).

<!-- PROJECT-LICENSING-START -->
**Data license:** CC BY 4.0

The public experimental dataset and original associated data
documentation are licensed under Creative Commons Attribution
4.0 International.

See [LICENSE-DATA](../../LICENSE-DATA).

Official license:
https://creativecommons.org/licenses/by/4.0/

Attribution to the original research and dataset author is required
under the applicable license terms.
<!-- PROJECT-LICENSING-END -->
