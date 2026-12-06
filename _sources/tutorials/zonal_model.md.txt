# Zonal Model Guide

This guide describes how to run and inspect the zonal SDOM model.

## When to Use Zonal Mode

Use zonal mode when you need:

- Multiple geographic areas with separate demand/resource profiles.
- Inter-area transfer limits.
- Area-level outputs and interregional flow outputs.

## Minimal Setup

Follow [Prepare a scenario](../how_to/prepare_scenario.md) with the Zonal
fixture. Use the [Zonal input specification](../data_inputs/zonal_inputs.md) for network
selection, area ownership, and the {ref}`interconnections columns <zonal-interface-orientation>`,
including optional directional hurdle rates.

## Run Example

Follow the [tested two-area Zonal tutorial](../tutorials/two_area_zonal.md).
It solves the first 24 hours of `Data/zonal_test` and explains how to check
signed flow against both directional capacity inputs.

## Pyomo Object Access

Use [Exploring the Pyomo Model](../how_to/exploring_model.md#inspecting-the-model) to
locate area balances and root-level flow constraints. See the
[Zonal block reference](../developer_guide/pyomo_model_structure.md#zonal-root) for ownership.

## Results and Outputs

Read the [Zonal result guide](../how_to/running_and_outputs.md#zonal-results-access)
for area tables, interregional exchanges, and plotting.

## Known Limits (Current Scope)

- Resiliency with `AreaTransportationModelNetwork` is not implemented.
- Imports/exports under zonal path are currently restricted to `NotModel`.
- Transmission expansion is deferred, with expansion costs currently a zero-cost
  placeholder. The `network_transmission_cost_rule` objective hook is retained
  for future expansion costs alongside active operating hurdle charges; no
  expansion decisions or investment charges are implemented yet.
- Per-area parametric sweeps are deferred.
