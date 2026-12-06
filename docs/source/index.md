# SDOM Documentation

SDOM is an open-source electricity capacity-expansion model developed by the National Laboratory of the Rockies (NLR). It finds a least-cost mix of storage, solar PV, wind, and balancing thermal capacity and schedules hourly operation to meet demand and a specified carbon-free generation target. Use it to determine the optimal portfolio of storage technologies (short-, long-duration, and seasonal), Variable Renewables Energy (VRE) and thermal generation sources required to meet future energy demand and observe how location and transmission limits affect dispatch and curtailment. Start with [Getting Started](getting_started/index.md) to install SDOM
and verify a short solve.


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

![SDOM illustrative flow](concepts/sdom_illustration.png)

## Key Features

- Optimize investment in and operation of storage, renewables, and thermal generation.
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


## Documentation Contents

```{toctree}
:maxdepth: 2

getting_started/index
tutorials/index
how_to/index
concepts/index
formulation/index
data_inputs/index
api/index
developer_guide/index
Publications <publications/sdom_publications>
```

(sdom-installation)=
## Installation

### System Setup and Prerequisites

See the [supported Python versions and setup](getting_started/index.md#install-from-a-checkout).

### Installing SDOM python package

See [installing the published package](getting_started/index.md#install-the-package).

(sdom-quick-start)=
## Quick Start

### System-first quick start

Follow the [tested Copperplate tutorial](tutorials/copperplate.md)
or the [two-area Zonal tutorial](tutorials/two_area_zonal.md). For existing
dictionary-based scripts, see [running and outputs](how_to/running_and_outputs.md#legacy-interface).

## Publications and Use Cases

See the [publications page](publications/sdom_publications.md) for research using SDOM.

## Contributing

See the [Developer Guide](developer_guide/index.md) for setup, tests, and extension points.

## License

SDOM is released under the [MIT License](https://github.com/NatLabRockies/SDOM/blob/main/LICENSE.txt).

## Indices and tables

- {ref}`genindex`
- {ref}`modindex`
- {ref}`search`
