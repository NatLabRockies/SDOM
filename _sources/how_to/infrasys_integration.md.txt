# Infrasys System Workflows

The optional `sdom.infrasys_integration` adapters represent an SDOM case as
an infrasys `System` with typed components, time series, and attached results.
They support system-centric persistence, result inspection, and plotting while
delegating optimization to the established SDOM Pyomo and solver pipeline.

```mermaid
flowchart LR
    CSV[SDOM CSV inputs] --> System[infrasys System]
    System --> Builder[Pyomo AbstractModel builder]
    Builder --> Solver[Solver]
    Solver --> Attributes[System result attributes]
    Attributes --> Rebuild[Reconstructed OptimizationResults]
    Rebuild --> Plots[Plots]
```

## Hourly thermal minimum-dispatch profiles

With `Thermal = NoRampsMinDispatchFormulation`, each `SDOMThermalGenerator`
owns one `SingleTimeSeries` named `min_dispatch_fraction`, with
`source_key="thermal_min_dispatch_fraction"` and its plant ID as
`source_column`. Temporal values are stored in time-series storage, not scalar,
list, or supplemental-attribute fields.

Use public `System.get_time_series`, `remove_time_series`, and
`add_time_series` APIs to retrieve/replace a profile. Before construction,
`system_to_data_dict` projects the current series into a copied canonical frame;
the original input frame is unchanged. Series must be unique, finite fractions
in `[0,1]`, hourly, aligned to `2000-01-01 00:00`, and cover the original profile.
Extra values are validated too. Missing, ambiguous, or malformed edits fail
explicitly rather than falling back to retained source values.

Infrasys 1.2.1 requires at least two points per `SingleTimeSeries`; a one-hour
profile therefore raises a clear error at System conversion. One-hour dictionary
profile parsing remains supported (independent existing singleton storage-model
limitations still apply). Successful instance construction releases compatibility
source data as before. Both copperplate and zonal adapters use the shared floors.

## Data Model

An infrasys `System` owns the typed input components that define an SDOM
scenario. Every SDOM component inherits the shared `name`, optional `category`,
and JSON-serializable `ext` metadata fields from `SDOMComponent`. Loads,
generators, storage, and import/export interfaces connect to a bus; each bus
belongs to an area. Time series are attached to the components that use them.

```mermaid
classDiagram
    class Component
    class SDOMComponent
    class SDOMArea
    class SDOMBus
    class SDOMLoad
    class SDOMGenerator
    class SDOMStorage
    class SDOMImportInterface
    class SDOMExportInterface
    class SDOMTransmissionInterface
    Component <|-- SDOMComponent
    SDOMComponent <|-- SDOMArea
    SDOMComponent <|-- SDOMBus
    SDOMComponent <|-- SDOMLoad
    SDOMComponent <|-- SDOMGenerator
    SDOMComponent <|-- SDOMStorage
    SDOMComponent <|-- SDOMImportInterface
    SDOMComponent <|-- SDOMExportInterface
    SDOMComponent <|-- SDOMTransmissionInterface
    SDOMBus --> SDOMArea : belongs to
    SDOMLoad --> SDOMBus : connects to
    SDOMGenerator --> SDOMBus : connects to
    SDOMStorage --> SDOMBus : connects to
```

The generator subclasses are `SDOMThermalGenerator`, `SDOMSolarGenerator`,
`SDOMWindGenerator`, `SDOMHydroGenerator`, `SDOMNuclearGenerator`, and
`SDOMOtherRenewableGenerator`. `SDOMThermalGenerator` requires heat-rate and
fuel-cost inputs, while `SDOMHydroGenerator` can record a budget period.
`SDOMScalarParameter` and `SDOMFormulationConfig` store scalar input values
and formulation selections outside the physical network hierarchy.

### Units and Result Displays

Physical infrasys component fields carry `r2x-core` `Unit` metadata. This
metadata supports typed component validation and display; it does not change
the base numeric-unit conventions of SDOM optimization input CSV files.

Solved `OptimizationResults` objects optionally expose display metadata through
`attribute_units` and `get_attribute_unit(name)`. SDOM collectors populate
`MW` for installed and storage power capacities, `MWh` for storage energy and
generation totals, and `USD` for cost breakdowns. Plotting helpers use this
metadata when it is available and retain their existing labels for directly
constructed or legacy-deserialized result objects without it.

### Result Attributes

`add_results_to_system` stores a solved `OptimizationResults` instance as
typed supplemental attributes. Every `SDOMResultAttribute` includes `run_id`
and may include `scenario_name` and `case_name`; use `run_id` to keep several
result sets on one System. Attributes are owned by the System or the component
whose result they describe, then `optimization_results_from_system` rebuilds
the legacy-compatible result object.

```mermaid
flowchart TD
    Results[OptimizationResults] --> Attach[Attach typed result attributes]
    Attach --> System[System owned attributes]
    Attach --> Assets[Area and asset owned attributes]
    System --> Rebuild[Rebuild OptimizationResults]
    Assets --> Rebuild
    Rebuild --> Query[Query or plot results]
```

| Result attribute | Owner | Key fields |
| --- | --- | --- |
| `SDOMScenarioMetadata` | System | Caller-supplied JSON-serializable `metadata`. |
| `SDOMOptimizationResult` | System | `total_cost`, `gen_mix_target`, `termination_condition`, `solver_status`. |
| `SDOMProblemInfoResult` | System | Solver problem-info `key` and scalar `value`. |
| `SDOMResultTopologyMetadata` | System | `is_zonal`, ordered `areas`, and transmission `lines`. |
| `SDOMCapacityResult` | System or area | `technology`, `capacity_type`, `value`, `unit`, and optional `area`. |
| `SDOMGenerationResult` and `SDOMCurtailmentResult` | System or area | `technology`, horizon total in MWh, and optional `area`. |
| `SDOMCostResult` | System or area | `cost_type`, optional `technology`, `value`, `unit`, and optional `area`. |
| `SDOMSummaryMetricResult` | System | Original `row_order`, `metric`, optional `technology`, `run`, `optimal_value`, and `unit`. |
| `SDOMInstalledCapacityResult` | Generator or storage | `plant_id`, `technology`, `row_order`, installed and maximum MW, and capacity fraction. |
| `SDOMAreaDispatchResult` | Area | Ordered `hours`, optional `scenario`, and metric series aligned with those hours. |
| `SDOMThermalGenerationResult` | Thermal generator | Ordered `hours` and aligned `generation_mw`. |
| `SDOMStorageDispatchResult` | Storage | Ordered `hours`, `row_order`, and aligned charge MW, discharge MW, and state-of-charge MWh. |
| `SDOMInterregionalExchangeResult` | Transmission interface | Ordered `hours`, signed and directional flow MW, capacities, and directional utilization. |
| `SDOMDualResult` | System or area | `constraint_name`, dual `value`, and optional `hour` and `area`. |

Hourly result vectors are validated to match their `hours` vector. Area dispatch
also rejects duplicate metrics. `GeographicInfo` is a separate supplemental
attribute for component location; it stores a GeoJSON `Point` and an optional
data source, rather than optimization output.

## Compatibility policy

In SDOM v0.2.XX, the System APIs are opt-in adapters and existing `load_data`,
`initialize_model`, `run_solver`, and legacy `ParametricStudy` dict/CSV
workflows remain supported. This is a planned migration notice: beginning with
SDOM v0.3.0, the System/Infrasys interface becomes the primary supported
interface and the dict-based `load_data`/`initialize_model` workflow is
deprecated. New scripts should use the System workflows below; this notice does
not change the runtime behavior of the current v0.2.XX release.

```mermaid
flowchart TD
    Start[Choose an SDOM workflow] --> System[Use System workflow]
    Start --> Legacy[Maintain legacy script]
    System --> Adapted[load_system to builder to run_solver]
    Legacy --> Existing[load_data to initialize_model to run_solver]
```

## First workflow

Choose the copperplate example for a single-area scenario and the zonal
example when the scenario defines areas and a network. If you have not solved
an SDOM case yet, start with the [first solve](../getting_started/index.md).
The workflow below takes an extra step: persist a solved System and recover
its result tables and plots.

## Copperplate workflow

From the repository root, run the {download}`System results script <../../examples/system_results.py>`
using HiGHS and the optional `infrasys` extra. The Copperplate run uses the
first 24 hours of `Data/no_exchange_run_of_river`. Use a dedicated output directory.

```powershell
uv run --extra infrasys python docs/examples/system_results.py results/system-copperplate --network copperplate
```

```{literalinclude} ../../examples/system_results.py
:language: python
:start-after: example-start
:end-before: example-end
```

`restored` is an `OptimizationResults` object reconstructed from the
supplemental attributes; `attributes` contains the corresponding typed result
attributes. Use a distinct `run_id` for each result set retained on a System.
Check for `optimal` in the terminal, `system.json`, 24 rows in the exported
dispatch CSV, and PNGs under `plots/`.

All four [hydro budget choices](../data_inputs/inputs.md#large-hydropower) are supported, retaining
the exact formulation selection as well as daily/monthly period metadata. The
system-wide hydro-curtailment rows are stored as `SDOMSummaryMetricResult`
attributes and reconstructed into `summary_df`, preserving technology `Hydro`
and units `TWh` / `%`. Explicit `scope` distinguishes system and area summaries
even when both are attached to an area component. Legacy summary attributes
without scope retain owner-based interpretation.

Optional global curtailment scalars pass through the System-to-model interface.
The signed `cost_breakdown["curtailment_cost"]` technology entries are preserved
as generic `SDOMCostResult` attributes with `cost_type="curtailment_cost"`;
system and area summary cost rows use `SDOMSummaryMetricResult`.
JSON serialization, reconstruction, and standard CSV re-export retain these
values and scopes without new result-container fields. Older stored results
without curtailment costs remain supported. See the
[cost contract](../api/results.md#accessing-cost-breakdown).

## Zonal workflow

Use `initialize_model_from_system` for data whose network formulation and
areas define the model, including the repository's `Data/zonal_test` example.
The solver, attachment, reconstruction, and plot APIs are the same. When
results are zonal, `plot_system_results` also emits area stacks and line-flow
plots.

```powershell
uv run --extra infrasys python docs/examples/system_results.py results/system-zonal --network zonal
```

Check `OutputInterregionalExchanges_zonal.csv` and `plots/line_flow_heatmap.png`
in addition to the System JSON and dispatch CSV.

## System persistence and builder lifecycle

The tested infrasys JSON persistence format is `System.to_json(path,
overwrite=True)` and `System.from_json(path)`. It round-trips System
components, associations, and queryable time-series metadata for both the
copperplate and zonal examples.

Full solved copperplate and zonal result JSON round trips preserve both the
hydro summary rows and individual thermal dispatch. The
[long thermal table](running_and_outputs.md#individual-thermal-dispatch) attaches
only each plant's owned rows to its `SDOMThermalGenerationResult`, including zero
dispatch and single-plant areas. This removes the cross-area placeholder values
that previously prevented mixed-thermal zonal JSON persistence. Existing valid
typed thermal attributes retain their schema and reconstruct into the new long
table; previously written invalid JSON payloads containing null dispatch are not
repaired automatically.

Build a model only after completing System adapter operations that require the
retained compatibility source data. Calling `create_instance()` releases that
backing source data from both the builder and System. Consequently,
`system_to_data_dict`, `SystemParametricStudy`, and the System sweep helpers
must be used before model instantiation. The script above reconstructs
*results* after JSON persistence; do not assume a deserialized System retains the adapter's
in-memory source-data dictionary.

## System parametric studies

`SystemParametricStudy` delegates case execution to the legacy
`ParametricStudy`, returning `list[OptimizationResults]`. Attach its results to
the original System before creating sensitivity plots. On Windows, place
`study.run()` behind an `if __name__ == "__main__":` guard because the legacy
study may start worker processes.

```mermaid
flowchart LR
    Cases[System parametric cases] --> Solve[Study run]
    Solve --> Attached[Attached scenarios and results]
    Attached --> Sensitivity[Sensitivity plots]
```

Follow the [tested sensitivity tutorial](../tutorials/parametric_analysis.md#quick-start-example)
to see how to run, attach, and plot two cases using a shared `run_id`.

## Migrating a dict workflow

Keep the legacy path unchanged, or replace only its loading and model-building
steps with their System equivalents. The solver still receives the concrete
Pyomo model, and result export remains available through existing SDOM APIs.

| Legacy dict/CSV workflow | Optional System workflow |
| --- | --- |
| `data = load_data(path)` | `system = load_system(path)` |
| `model = initialize_model(data, n_hours=...)` | `model = initialize_model_from_system(system, n_hours=...).create_instance()` |
| `results = run_solver(model, solver_config)` | Same `run_solver(model, solver_config)` call |
| Use `OptimizationResults` directly | Attach, query, reconstruct, and plot through System adapters |
| `plot_results(results, output_dir=...)` | `add_results_to_system(system, results, run_id=...)`, then `plot_system_results(system, run_id=..., output_dir=...)` |
| `plot_parametric_results(study, results, ...)` | `add_parametric_results_to_system(system, study, results=results, run_id=...)`, then `plot_system_parametric_results(system, run_id=..., group_by=..., output_dir=...)` |

Both System plotting adapters forward `areas`, `page_size`,
`max_panels_per_page`, `ncols`, and `panel_aspect` to the standard plotting
pipeline. Omit `areas` to include all zones, or supply an ordered subset for
area-based plots and the combined LMP duration overlay. The single-run adapter
uses the standard area order for all charts, including its legacy
`area_capacity_stacks.png` output. Full-system summaries and line plots remain
unchanged. See
[readable grouped pages](running_and_outputs.md#readable-grouped-pages-and-area-selection)
for layout presets, pagination and output ownership.

For an explicit dict-to-System transition, `load_system_from_data(data)` builds
a System from the dictionary returned by `load_data`. Before instantiation,
`apply_scalar_sweep_to_system` and `apply_time_series_sweep_to_system` create
new Systems with copied backing data; they do not mutate the source System.

See the [infrasys integration API](../api/infrasys_integration.md) for the
complete adapter reference.