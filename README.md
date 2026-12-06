# Storage Deployment Optimization Model (SDOM)

[![Tests](https://github.com/NatLabRockies/SDOM/workflows/Run%20Python%20Tests/badge.svg)](https://github.com/NatLabRockies/SDOM/actions/workflows/test.yaml)
[![Documentation](https://github.com/NatLabRockies/SDOM/actions/workflows/docs.yml/badge.svg)](https://natlabrockies.github.io/SDOM/)
[![OSTI Code 111266](https://img.shields.io/badge/OSTI%20Code-111266-blue)](https://www.osti.gov/biblio/code-111266)

SDOM is an open-source electricity capacity-expansion model developed by the National Laboratory of the Rockies (NLR). It finds a least-cost mix of storage, solar PV, wind, and balancing thermal capacity and schedules hourly operation to meet demand and a specified carbon-free generation target. Use it to determine the optimal portfolio of storage technologies (short-, long-duration, and seasonal), Variable Renewables Energy (VRE) and thermal generation sources required to meet future energy demand and observe how location and transmission limits affect dispatch and curtailment.

## How SDOM Works

At its core, SDOM models the gap between electricity demand and fixed generation by optimizing:

- **Variable Renewable Energy (VRE)**: Solar PV and wind capacity deployment
- **Energy Storage**: Installed capacity and operation ofmultiple storage technologies (Li-Ion Battery, Pumped Hydro storage-PHS, Compressed-air Energy Storage-CAES, Hydrogen - H2, etc)
- **Transmission Network Granularity**: User can choose either 
   - **Copperplate model** (Neglect transmission contraints) with one system balance, or
   - **Zonal transportation model** with per-area balances and signed interregional flows constrained by hourly directional line capacities.
- **Thermal Generation**: Balancing thermal units capacity deployment and minimum dispatch constraints.
- **Hydropower**: can be configured as a fixed profile (Run-of-River) or operated flexibly with hydro-budget formulations.
- **Grid Exchange**: Optional import and export capacity and price inputs
- **System Operation**: Hourly dispatch over 8760 hours (1 year)
- **Fixed Generation**: Nuclear, biomass, geothermal, and other fixed-profile resources. 


An illustrative figure below shows the flow from inputs to optimization results, enabling exploration of storage needs under varying renewable integration levels.

![SDOM illustrative flow](sdom_illustration.png)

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
