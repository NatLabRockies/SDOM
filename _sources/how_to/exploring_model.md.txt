# Exploring the Pyomo Model

Use this how-to to locate a variable or constraint on a built model and
inspect its indices, bounds, or expression. You do not need to run a solver.

## Model Architecture

Start at the **host**: `model` in Copperplate, or `model.area[area_id]` in
Zonal. Inspect a technology under its host, for example `host.storage`.
Use [Pyomo Model Blocks and Input Provenance](../developer_guide/pyomo_model_structure.md)
to look up ownership, component types, and source CSV fields.

## Zonal Model Structure (`AreaTransportationModelNetwork`)

Choose an existing area ID from `model.A`. Its hourly balance is
`model.area[area_id].SupplyBalance[hour]`. Transmission variables and their
directional constraints live on the root, not under an area. See the
[Zonal root inventory](../developer_guide/pyomo_model_structure.md#zonal-root).

## Model Components

### Sets

Iterate `model.h` to get valid hour indices. Iterate an indexed component such
as `host.storage.SOC` to get the actual keys rather than guessing index order
or hard-coding a technology ID.

### Parameters

Use `pyo.value(host.demand.ts_parameter[hour])` to read the load input at a
valid hour. A `Param` does not require a solved model.

### Variables

Index the variable first, then inspect `.bounds` on the resulting row.
`None` means that side has no explicit variable bound; separate constraints
may still limit the variable.

### Expressions

An expression such as `host.wind.total_installed_capacity` depends on other
components. Inspect its definition before solving; read its numeric value
after a solve has assigned the variables it uses.

### Constraints

Use `component_objects` with `descend_into=False` to list only components
owned directly by the current block. Move to a technology block to list
its constraints, or opt into recursive traversal.

## Inspecting the Model

From the repository root, run the {download}`inspection script <../../examples/inspect_model.py>`
against both checked-in fixtures, `Data/no_exchange_run_of_river` and
`Data/zonal_test`. The script builds 24 hours and writes to the terminal only.

```powershell
uv run python docs/examples/inspect_model.py --network copperplate
uv run python docs/examples/inspect_model.py --network zonal
```

```{literalinclude} ../../examples/inspect_model.py
:language: python
:start-after: example-start
:end-before: example-end
```

### Print Model Summary

Check that the reported horizon is 24 hours. To inspect more than the scripted
summary, call `.pprint()` on a specific component first; the entire model can
produce a large listing.

### Examine Specific Constraints

Compare `SupplyBalance[1]` in Copperplate with `area[A1].SupplyBalance[1]` in
Zonal. The printed `.expr` is the symbolic row, not a post-solve residual;
`.lb` and `.ub` are the bounds on the constraint body. The Zonal run also
shows both directional constraint rows for `L_A1_A2`.

### Display Variable Bounds

Compare the storage SOC bounds in both runs. In Zonal, the signed flow has
no direct bounds; `f_lower` and `f_upper` impose the limits. See the
[network equations](../formulation/zonal_math_formulation.md#network-constraints).

## Model Modifications

### Changing Parameters Between Runs

Use a [sensitivity study](../tutorials/parametric_analysis.md) to vary inputs and compare
separately solved cases.

### Adding Custom Constraints

Before adding a rule, identify whether it applies to the whole system, an area,
or a technology. For a permanent extension, follow the
[contributor extension points](../developer_guide/sdom_Developers_guide.md#where-to-make-changes).

## Debugging Model Issues

### Check for Infeasibility

Use the [solver troubleshooting steps](running_and_outputs.md#infeasible-solutions).
Do not evaluate variable values or constraint residuals as if a failed solve
had loaded a solution.

### Validate Model Construction

Check block ownership, set membership, and active constraints before debugging
coefficients. If a component is missing, compare the scenario's selectors
with the {ref}`input specification <input-selectors>`.

## Advanced: Direct Pyomo Operations

To inspect the algebra outside Python, use Pyomo's `model.write` with symbolic
solver labels. For economic interpretation of duals, use SDOM's
[fixed-decision operational prices](running_and_outputs.md#marginal-prices).

## Model Formulation Files

See the [model-builder API](../api/models.md) and the
[Developer Guide](../developer_guide/index.md) for source ownership.

## Next Steps

Use the [formulation reference](../formulation/index.md) for the equations or
the [block reference](../developer_guide/pyomo_model_structure.md#inspecting-actual-ownership)
to trace a field back to its input.
