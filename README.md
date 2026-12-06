# Storage Deployment Optimization Model (SDOM)

[![Tests](https://github.com/NatLabRockies/SDOM/workflows/Run%20Python%20Tests/badge.svg)](https://github.com/NatLabRockies/SDOM/actions/workflows/test.yaml)
[![Documentation](https://github.com/NatLabRockies/SDOM/actions/workflows/docs.yml/badge.svg)](https://natlabrockies.github.io/SDOM/)
[![OSTI Code 111266](https://img.shields.io/badge/OSTI%20Code-111266-blue)](https://www.osti.gov/biblio/code-111266)

SDOM is an open-source electricity capacity-expansion model developed by the
National Laboratory of the Rockies (NLR). It finds a least-cost mix of storage,
solar PV, wind, and balancing thermal capacity and schedules hourly operation
to meet demand and a specified carbon-free generation target. Use it to compare
short-, long-duration, and seasonal storage portfolios and see how resource
location and transmission limits affect dispatch and curtailment.

## How SDOM works

The mixed-integer linear planning model minimizes annualized investment,
fixed operation and maintenance costs. It
enforces hourly power balance, interregional transmission capacity and operating limits, and storage
state-of-charge constraints. Optional costs depend on the formulation, such
as external trade or interregional transfer charges.

- 🕒 **Temporal Resolution:** Full chronological annual 8760-hour simulation allowing capturing diurnal, weekly, and seasonal patterns.
- 🔋 **Storage Representation:**
  - Optimize power (MW) and energy (MWh) capacity
    for multiple technologies together, such as lithium-ion batteries, pumped
    hydro, compressed-air energy storage, and hydrogen.
  - Specify charging and discharging efficiencies and equal or separate charging and discharging power ratings.
- 🗺️ **Spatial Resolution:** Represent geographic differences in solar and wind
  availability with site-specific capacity factors.
- 🔀 **Transmission Network Representation:**
  - **Copperplate** uses one system balance with no internal transfer limits and supports optional external
    imports and exports.
  - **Zonal Transportation model** uses separate area balances and hourly directional transfer limits.
- ⚙️ **Flexibility:**
  - 💧 Model hydro as a fixed profile (Run of River) or dispatch it within daily or monthly energy budgets, usually from SDDP runs.
  - 🔥 Include minimum thermal dispatch requirements by plant.
  - 🛡️ Include resource adequacy requirements by incorporating hourly capacity margin constraints
  - 🎯 Configure a annual carbon-free generation target.

![SDOM workflow from inputs to optimization results](docs/source/concepts/sdom_illustration.png)

## Documentation

Visit the [SDOM documentation](https://natlabrockies.github.io/SDOM/) for the
full model description and worked examples.

- [Getting Started](https://natlabrockies.github.io/SDOM/getting_started/index.html):
  install SDOM and verify a 24-hour HiGHS solve using a repository fixture.
- [Tutorials](https://natlabrockies.github.io/SDOM/tutorials/index.html) and
  [How-To Guides](https://natlabrockies.github.io/SDOM/how_to/index.html):
  run a study, prepare inputs, or work with results. See the
  [published Zonal sensitivity figures](https://natlabrockies.github.io/SDOM/tutorials/parametric_analysis.html#sample-results-of-this-example)
  for example outputs.
- [Input specification](https://natlabrockies.github.io/SDOM/data_inputs/index.html),
  [formulation](https://natlabrockies.github.io/SDOM/formulation/index.html), and
  [Python API](https://natlabrockies.github.io/SDOM/api/index.html).
- [Developer Guide](https://natlabrockies.github.io/SDOM/developer_guide/index.html)
- [publications](https://natlabrockies.github.io/SDOM/publications/sdom_publications.html).

SDOM is released under the [MIT License](LICENSE.txt).
