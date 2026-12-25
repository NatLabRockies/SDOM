# Storage Deployment Optimization Model (SDOM)

[![Tests](https://github.com/NatLabRockies/SDOM/workflows/Run%20Python%20Tests/badge.svg)](https://github.com/NatLabRockies/SDOM/actions/workflows/test.yaml)
[![Codecov coverage on main](https://codecov.io/gh/NatLabRockies/SDOM/branch/main/graph/badge.svg)](https://app.codecov.io/gh/NatLabRockies/SDOM)
[![Documentation build](https://github.com/NatLabRockies/SDOM/actions/workflows/docs.yml/badge.svg)](https://github.com/NatLabRockies/SDOM/actions/workflows/docs.yml)
[![Stable documentation](https://img.shields.io/badge/docs-stable-blue.svg)](https://natlabrockies.github.io/SDOM/stable/)
[![Development documentation](https://img.shields.io/badge/docs-dev-blue.svg)](https://natlabrockies.github.io/SDOM/)
[![NLR SDOM Users Group on LinkedIn](https://img.shields.io/badge/LinkedIn-SDOM%20Users%20Group-0A66C2.svg)](https://www.linkedin.com/groups/40141002/)
[![OSTI Code 111266](https://img.shields.io/badge/OSTI%20Code-111266-blue)](https://www.osti.gov/biblio/code-111266)

SDOM is an open-source electricity capacity-expansion model developed by the National Laboratory of the Rockies (NLR). It finds a least-cost mix of storage, solar PV, wind, and balancing thermal capacity and schedules hourly operation to meet demand and a specified carbon-free generation target. Use it to determine the optimal portfolio of storage technologies (short-, long-duration, and seasonal), Variable Renewable Energy (VRE) and thermal generation sources required to meet future energy demand and observe how location and transmission limits affect dispatch and curtailment.

## How SDOM Works

At its core, SDOM models the gap between electricity demand and fixed generation by optimizing:

- **Variable Renewable Energy (VRE)**: Solar PV and wind capacity deployment
- **Energy Storage**: Installed capacity and operation of multiple storage technologies (Li-Ion Battery, Pumped Hydro storage-PHS, Compressed-air Energy Storage-CAES, Hydrogen - H2, etc)
- **Transmission Network Granularity**: User can choose either
   - **Copperplate model** (Neglect transmission constraints) with one system balance, or
   - **Zonal transportation model** with per-area balances and signed interregional flows constrained by hourly directional line capacities.
- **Thermal Generation**: Balancing thermal units capacity deployment and minimum dispatch constraints.
- **Hydropower**: can be configured as a fixed profile (Run-of-River) or operated flexibly with hydro-budget formulations.
- **Grid Exchange**: Optional import and export capacity and price inputs
- **System Operation**: Hourly dispatch over 8760 hours (1 year)
- **Fixed Generation**: Nuclear, biomass, geothermal, and other fixed-profile resources.


An illustrative figure below shows the flow from inputs to optimization results, enabling exploration of storage needs under varying renewable integration levels.

![SDOM workflow from inputs to optimization results](docs/source/concepts/sdom_illustration.png)

## Documentation

Visit the [stable documentation](https://natlabrockies.github.io/SDOM/stable/) for the latest release.
The [development documentation](https://natlabrockies.github.io/SDOM/) and the links below track `main`.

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

[![Monthly PyPI downloads](https://img.shields.io/pypi/dm/sdom?label=PyPI%20downloads)](https://pypistats.org/packages/sdom)
