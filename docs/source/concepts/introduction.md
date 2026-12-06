# Introduction to SDOM

This page provides comprehensive introduction to the Storage Deployment Optimization Model.

## Overview

SDOM (Storage Deployment Optimization Model) is an open-source, high-resolution grid capacity-expansion framework developed by the National Laboratory of the Rockies (NLR). It’s purpose-built to optimize the storage portfolio considering diverse storage technologies, leveraging hourly temporal resolution and granular spatial representation of Variable Renewable Energy (VRE) sources such as solar and wind.

## How SDOM Works

At its core, SDOM models the gap between electricity demand and fixed generation by optimizing:

- **Variable Renewable Energy (VRE)**: Solar PV and wind capacity deployment
- **Energy Storage**: Multiple storage technologies (Li-Ion Battery, Pumped Hydro storage-PHS, Compressed-air Energy Storage-CAES, Hydrogen - H2, etc)
- **Transmission Network Granularity**: User can choose either 
   - **Copperplate model** (Neglect transmission contraints) with one system balance, or
   - **Zonal transportation model** with per-area balances and signed interregional flows constrained by hourly directional line capacities.
- **Thermal Generation**: Balancing thermal units capacity deployment and minimum dispatch constraints.
- **Fixed Generation**: Nuclear, hydropower, biomass, geothermal, and other fixed-profile resources. Hydropower can be configured as a fixed profile or operated flexibly with hydro-budget formulations.
- **Grid Exchange**: Optional import and export capacity and price inputs
- **System Operation**: Hourly dispatch over 8760 hours (1 year)


SDOM estimates technology portfolios required to meet a specified carbon-free generation mix target by:
- 📆 Evaluating required optimal short, long-duration and seasonal storage portfolios
- 🌦 Analyzing complementarity and synergies among diverse VRE resources and load profiles
- 📉 Assessing curtailment and operational strategies under various grid scenarios

An illustrative figure below shows the flow from inputs to optimization results, enabling exploration of storage needs under varying renewable integration levels.

![SDOM illustrative flow](sdom_illustration.png)


### Input Data
- Load profiles (hourly demand)
- Fixed generation profiles (nuclear, hydro, biomass, geothermal, and other fixed-profile resources). Hydropower can use flexible daily- or monthly-budget formulations.
- VRE capacity factors and cost data
- Storage technology characteristics
- Thermal generator parameters
- Areas and inter-regional transmission interfaces topology and limits
- Optional import/export capacity and price data
- System scalars (discount rate, carbon targets, etc.)
- [Click here for detailed input files description](../data_inputs/inputs.md)

### Outputs

- Optimal technology portfolio capacities
- Hourly dispatch profiles for each technology
- Operational metrics (curtailment, storage cycling, costs)
- System-level cost breakdowns (CAPEX, OPEX)

## Simplified Mathematical Formulation

SDOM is formulated as a **Mixed-Integer Linear Programming (MILP)** problem that minimizes total system cost:

```{math}
\begin{aligned}
\min\ \text{Total Cost}
    &= \text{CAPEX} + \text{Fixed O\&M} + \text{Variable O\&M} \\
    &\quad + \text{Fuel Costs} \\
    &\quad + \text{Optional Grid-Exchange Costs} \\
    &\quad + \text{Optional Demand-Charge Costs}.
\end{aligned}
```

Grid-exchange costs apply when import/export formulations are enabled. Demand
charges apply only when the applicable demand-charge formulation is selected.

Subject to:
- Energy balance constraints ($supply = demand every hour$)
- Capacity constraints ($generation ≤ installed capacity$)
- Storage state-of-charge constraints
- Carbon-free or renewable energy targets
- Technology-specific operational limits

## Model Components
SDOM uses at its core [Pyomo](https://pyomo.readthedocs.io/en/stable/index.html).
The SDOM Pyomo model groups technology components in blocks. See
[Pyomo Model Blocks and Input Provenance](../developer_guide/pyomo_model_structure.md) for the
inventory, or [Exploring the Pyomo Model](../how_to/exploring_model.md) to inspect one.

## Key Features

### Temporal Resolution
- Full chronological 8760-hour simulation
- No time-step aggregation or representative periods
- Captures diurnal, weekly, and seasonal patterns
- `n_hours` can select a shorter simulation horizon for testing or sensitivity analysis; the time step remains hourly.

### Storage Representation
- Optimize multiple storage technologies simultaneously
- Separate power (MW) and energy (MWh) capacity optimization
- Round-trip efficiency modeling
- Coupled vs. decoupled charge/discharge power

### Spatial Resolution
- Fine-grained VRE resource representation
- Multiple solar and wind plant locations
- Geographic diversity captured in capacity factors

### Flexibility
- Multiple hydropower formulations (run-of-river, monthly budget, daily budget). Daily and monthly hydro budgets can require full use of available energy (equality) or allow unused energy (upper bound) to represent spillage.
- Multiple thermal generation formulations to represent or neglect minimum dispatch requirements expressed as an hourly fraction of installed capacity.
- An optional hourly capacity margin imposes a minimum available capacity
  requirement, applied separately in each area in zonal mode.
- Optional import/export modeling
- Configurable carbon-free generation targets

### Transmission Network Representation
User can choose either:
   -  **Copperplate:** Use a single hourly system balance when internal transmission
  limits are outside the study scope. This mode supports optional external
  imports and exports.
   - **Zonal transportation:** Use separate hourly area balances when transfer
  limits matter. Signed interregional flows are bounded by hourly capacities
  in each direction, and optional hurdle rates charge for transfers.
  This is not an AC power-flow or transmission-expansion model, and external
  imports and exports are not supported in this mode. See the
  [zonal model guide](../tutorials/zonal_model.md) for current limits.

## Computational Considerations

- **Copper Plate Assumption**: No transmission constraints for computational efficiency
- **Solver Compatibility**: Tested with CBC (open-source), HiGHS (open-source), and Xpress (commercial, license required) solvers
- **Scalability**: 8760-hour problem with typical scenarios solves in minutes to hours
  - Close to 100% free carbon target scenarios tend to be the more complex problems to solve.
  - Also, scenarios where multiple storage technologies are being modelled and SDOM is optimizing both power and energy capacity tend to be harder to solve.

## Next Steps

- [Learn about input data requirements](../data_inputs/inputs.md)
- [Run your first SDOM optimization](../how_to/running_and_outputs.md)
- [Explore the Pyomo model structure](../how_to/exploring_model.md)
