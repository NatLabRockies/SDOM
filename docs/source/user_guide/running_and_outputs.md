# Running SDOM and Understanding Outputs

This guide covers how to run SDOM optimizations and the outputs/results it provides.

```{important}
For new work, use the [Infrasys System interface](infrasys_integration.md). In SDOM v0.3.0 it becomes the only supported workflow; the dict-based `load_data` and `initialize_model` interface is deprecated. The current v0.2.XX release continues to support existing dict-based scripts, including the legacy example below.
```

## Running an Optimization

### System-first interface

Install the optional integration dependencies before using this interface:

```bash
uv pip install "sdom[infrasys]"
```

The following copperplate example loads a scenario into an Infrasys `System`,
builds its Pyomo model, solves it, and attaches the results to the System for
querying and plotting. See [Infrasys System workflows](infrasys_integration.md)
for the zonal and parametric variants.

```python
from sdom import get_default_solver_config_dict, run_solver
from sdom.infrasys_integration import add_results_to_system, plot_system_results
from sdom.infrasys_integration.make_system import load_system
from sdom.infrasys_integration.pyomo_builder import (
    initialize_copperplate_model_from_system,
)

system = load_system("Data/no_exchange_run_of_river", name="copperplate")
model = initialize_copperplate_model_from_system(system, n_hours=24).create_instance()
solver_config = get_default_solver_config_dict(solver_name="highs", executable_path="")
results = run_solver(model, solver_config, case_name="copperplate")

if results.is_optimal:
    add_results_to_system(system, results, run_id="copperplate-24h")
    plot_system_results(
        system,
        run_id="copperplate-24h",
        output_dir="results/copperplate",
    )
else:
    print(f"Optimization failed: {results.termination_condition}")
```

```mermaid
flowchart TD
    Csv[Scenario CSV files] --> System[Load Infrasys System]
    System --> Model[Build Pyomo model]
    Model --> Config[Configure solver]
    Config --> Solve[Run solver]
    Solve --> Optimal{Optimal solution}
    Optimal -->|yes| Attach[Attach results to System]
    Attach --> Plot[Query and plot results]
    Optimal -->|no| Diagnose[Inspect termination condition]
```

### Legacy interface

This dict-based `load_data` and `initialize_model` workflow remains available
in SDOM v0.2.XX for existing scripts. It is deprecated beginning with v0.3.0;
use the System-first interface above for new work.

```python
from sdom import (
    configure_logging,
    load_data, 
    initialize_model, 
    run_solver,
    get_default_solver_config_dict,
    export_results
)
import logging

# 1. Configure logging (optional but recommended)
configure_logging(level=logging.INFO)

# 2. Load input data
data = load_data('./Data/my_scenario/')

# 3. Initialize the optimization model
model = initialize_model(
    data=data,
    n_hours=8760,  # Full year
    with_resilience_constraints=False,
    model_name="SDOM_MyScenario"
)

# 4. Configure solver
solver_config = get_default_solver_config_dict(
    solver_name="cbc",  # or "highs" or "xpress"
    executable_path="./Solver/bin/cbc.exe"
)

# 5. Run optimization - returns an OptimizationResults object
results = run_solver(model, solver_config)

# 6. Check results and export
if results.is_optimal:
    export_results(results, case="scenario_1", output_dir="./results_pyomo/")
    
    # 7. Access results directly from the OptimizationResults object
    print(f"Optimization Status: {results.termination_condition}")
    print(f"Total System Cost: ${results.total_cost:,.2f}")
    print(f"Total Wind Capacity: {results.total_cap_wind:.2f} MW")
    print(f"Total Solar Capacity: {results.total_cap_pv:.2f} MW")
    
    # Access detailed DataFrames
    generation_df = results.generation_df
    storage_df = results.storage_df
    summary_df = results.summary_df
else:
    print(f"Optimization failed: {results.termination_condition}")
```

```mermaid
flowchart TD
    Inputs[Load scenario data] --> Model[Build Pyomo model]
    Model --> Config[Configure solver]
    Config --> Solve[Run solver]
    Solve --> Optimal{Optimal solution}
    Optimal -->|yes| Results[Access results]
    Results --> Outputs[Export tables and plots]
    Optimal -->|no| Diagnose[Inspect termination condition]
```

```{tip}
The `OptimizationResults` object provides convenient properties like `is_optimal`, 
`total_cost`, `total_cap_wind`, `total_cap_pv`, and dictionaries for storage capacities.
See the [Results API Reference](../api/results.md) for full documentation.
```

### Shorter Time Horizons

For testing or sensitivity analysis, you can run shorter simulations:

```python
# 24-hour test run
model = initialize_model(data, n_hours=24)

# One week (168 hours)
model = initialize_model(data, n_hours=168)

# One month (~730 hours)
model = initialize_model(data, n_hours=730)
```

```{warning}
Budget formulations (monthly/daily hydro) require specific hour multiples. SDOM will automatically adjust and log a warning.
```

## Solver Configuration
Currently SDOM python package has been tested with the following solvers:

### CBC Solver (Open-Source)
This solver does not have a python package to make the interface, so you need to download the executable and indicate the path of such file:

```python
solver_config = get_default_solver_config_dict(
    solver_name="cbc",
    executable_path="./Solver/bin/cbc.exe"  # Windows
    # executable_path="./Solver/bin/cbc"     # Unix/MacOS
)

# Customize solver options
solver_config["options"]["ratioGap"] = 0.01  # 1% MIP gap
solver_config["solve_keywords"]["timelimit"] = 3600  # 1 hour limit
```

### HiGHS Solver (Open-Source)

```python
solver_config = get_default_solver_config_dict(
    solver_name="highs",
    executable_path=""  # Does not require the path if you import the python package highspy
)
```

### Xpress Solver (Commercial)

FICO Xpress is a high-performance commercial solver. Requires a valid license.

**Installation:**
```bash
# Install SDOM with the optional Xpress dependency (license required)
uv pip install "sdom[xpress]"
```

**Configuration:**
```python
solver_config = get_default_solver_config_dict(
    solver_name="xpress",
    mip_gap=0.002,      # MIP relative gap (0.2%)
    time_limit=3600,    # Time limit in seconds
)
```

**Xpress-specific options:**
```python
# The configuration automatically uses Xpress control names:
# - miprelstop: MIP relative gap tolerance
# - maxtime: Maximum solve time (seconds)
# - outputlog: Solver output (0=off, 1=on)

# Additional Xpress controls can be added:
solver_config["options"]["threads"] = 4  # Number of threads
solver_config["options"]["presolve"] = 1  # Enable presolve
```

```{note}
Xpress requires a valid license. The license file (xpauth.xpr) should be in your 
Xpress installation directory or specified via environment variables.
```

### Solver Option Reference

| Solver | MIP Gap Option | Time Limit | Notes |
|--------|---------------|------------|-------|
| CBC | `ratioGap` | via `solve_keywords["timelimit"]` | Requires executable path |
| HiGHS | `mip_rel_gap` | via `solve_keywords["timelimit"]` | Uses `appsi_highs` interface |
| Xpress | `miprelstop` | `maxtime` | Uses `xpress_direct` interface |


(sdom-outputs)=
## Outputs/Results

In the path specified by "output_dir", sdom will writhe the following output csv files:

`export_results` accepts only `OptimizationResults`, including results
reconstructed from an Infrasys System:

```python
results = run_solver(model, solver_config)
export_results(results, case, output_dir)
```

Legacy direct-model exports were deprecated and have been removed. Passing a raw
model or another unsupported object raises an explicit `TypeError` before any
output directory is created or any files are written. Existing structured-result
export arguments and CSV schemas are unchanged.

| File name                          | Description                                              |
|-------------------------------------|----------------------------------------------------------|
| OutputGeneration_CASENAME.csv      | Hourly system generation results aggregated by technology, curtailment, imports/exports and Load. In zonal runs, this has exactly one row per hour. |
| OutputGenerationPerArea_CASENAME.csv | Zonal-only hourly generation results with one row per area and hour. |
| OutputStorage_CASENAME.csv         | Hourly storage operation results (charging/discharging and SOC). |
| OutputSummary_CASENAME.csv         | Summary of key simulation results and statistics.        |
| OutputThermalGeneration_CASENAME.csv | Long individual thermal dispatch: `Hour`, `Area`, `Plant ID`, `Generation (MW)`. |
| OutputInstalledPowerPlants_CASENAME.csv | Installed capacity for each individual power plant (Solar PV, Wind, Thermal). |
| OutputInterregionalExchanges_CASENAME.csv | Zonal-only line flows (`line_id`, `from_area`, `to_area`, `hour`, signed and directional flows, directional capacity and utilization). |
| OutputMarginalPrices_CASENAME.csv | Fixed-decision LP hourly marginal prices. Copperplate has one `area_id=copperplate` row per hour; zonal runs have one row per area and hour. |

The system summary (`results.get_summary_dataframe()` and
`OutputSummary_CASENAME.csv`) includes these hydro rows:

| Metric | Technology | Unit |
| --- | --- | --- |
| `Total Hydro curtailment` | `Hydro` | `TWh` |
| `Hydro curtailment percentage` | `Hydro` | `%` |

Hydro curtailment is unused period-budget energy, not necessarily water spill.
It is the unscaled available budget minus actual dispatch over the effective,
budget-rounded horizon. TWh equals unused MWh divided by $10^6$; the percentage
is 100 times total unused energy divided by total budget. Zonal runs aggregate
energy across areas before division, not area percentages. Equality budgets
report zero within numerical tolerance, zero total budgets report `0%`, and
run-of-river reports zero. The rows are system-wide, not additions to per-area
summaries; existing VRE rows and units are unchanged. See
[hydro curtailment reporting](sdom_math_formulation.md#hydro-curtailment-reporting)
for the equations and residual-validation policy.

### Curtailment cost totals

System and per-area summaries add these rows with the unchanged columns
`Metric`, `Technology`, `Run`, `Optimal Value`, and `Unit`. The standard
`OutputSummary_CASENAME.csv` exporter includes the system rows automatically.

| Metric | Technology | Unit |
| --- | --- | --- |
| `Total Solar curtailment cost` | `Solar PV` | `$US` |
| `Total Wind curtailment cost` | `Wind` | `$US` |
| `Total Hydro curtailment cost` | `Hydro` | `$US` |

Each Optimal Value is the corresponding objective expression in USD over the
effective modeled horizon, not an annualized or per-MWh rate. All three rows
are emitted, including zeros for omitted/zero rates, absent resources, and
inapplicable hydro formulations. Negative rates produce signed costs; values
are not clamped or converted to absolute amounts. System costs sum area costs,
not percentages or averages. **Total cost already includes these contributions;
do not add them again.**

Cost reporting uses collected model expressions, not rounded summary energy.
Enabled missing or nonfinite expression values raise an explicit error.
Existing VRE MWh and hydro TWh/percentage metrics and their numerical-feasibility
checks remain unchanged. In particular, a reported TWh value is not directly
multipliable by a USD/MWh rate without multiplying by $10^6$, and tiny reporting
normalizations do not alter objective expressions. Hydro cost means unused
unscaled upper-bound period budgets, not water spill or hourly clipping.
See [curtailment equations](sdom_math_formulation.md#curtailment-costs) and
[structured cost access](../api/results.md#accessing-cost-breakdown).

### Individual thermal dispatch

`OutputThermalGeneration_CASENAME.csv` and
`results.get_thermal_generation_dataframe()` use the same long format in
copperplate and zonal runs:

```csv
Hour,Area,Plant ID,Generation (MW)
1,A1,T1,100.0
2,A1,T1,0.0
1,A2,T2,80.0
2,A2,T2,90.0
```

Each owned plant has one row per modeled hour, including zero dispatch,
zero-capacity plants, and areas with a single thermal plant. Copperplate uses
`Area="copperplate"`; zonal rows name the owning area. There are no placeholder
rows or plant columns for other areas. With $H$ hours and $P$ plants across the
system, the table has $H P$ rows and four columns. No thermal CSV is emitted when
there are no plants.

This intentionally replaces the previous one-column-per-plant thermal schema.
Other CSV schemas,
including aggregate thermal generation, are unchanged. Read `Plant ID` as text
when loading a CSV to preserve identifiers such as leading-zero numeric names:

```python
import pandas as pd

thermal = pd.read_csv("OutputThermalGeneration_case.csv", dtype={"Plant ID": str})
```

For consumers requiring a wide view, pivot the desired area's rows:

```python
local = thermal.loc[thermal["Area"] == "A1"]
wide = local.pivot(index="Hour", columns="Plant ID", values="Generation (MW)")
```

`results.area_thermal_generation_df[area]` contains the same long dispatch for
one area with the redundant `Area` column omitted.

### Marginal Prices

After every successful planning solve, SDOM clones the solved model, fixes its
investment, capacity, and discrete decisions to the incumbent values, and
re-solves the operational problem as a continuous LP with the configured
solver. The resulting `OutputMarginalPrices_CASENAME.csv` contains the fixed-decision
operational LMPs rather than duals from the planning MIP.

The CSV columns are `hour`, `area_id`, `marginal_price_USD_per_MWh`,
`generation_component_USD_per_MWh`, `congestion_component_USD_per_MWh`,
`supply_balance_dual`, `line_congestion_dual_sum`, `pricing_method`, and
`pricing_status`. `supply_balance_dual` is the raw imported solver dual; the
reported marginal price is its demand-derivative sign convention. A missing
pricing solve or dual is reported by `pricing_status` and uses missing numeric
values, never zeros.

For a zonal connected component, the lexicographically first area is the
reference area. Its LMP is reported as the generation component for every area
in that component, and each congestion component is the local LMP less that
reference LMP. Despite its name, `congestion_component_USD_per_MWh` can therefore
include hurdle-rate effects even without binding transmission limits. The pricing
LP retains the hurdle formulation. The directional `f_upper` and `f_lower` duals are available via
`results.get_line_congestion_duals_dataframe()` for KKT auditing. Copperplate
congestion components are zero.

## Zonal Results Access

When using `Network=AreaTransportationModelNetwork`, `run_solver` populates zonal fields in `OptimizationResults`:

- `results.is_zonal`
- `results.areas`, `results.lines`
- `results.area_generation_df`, `results.area_storage_df`, `results.area_thermal_generation_df`, `results.area_installed_plants_df`, `results.area_summary_df`
- `results.interregional_exchanges_df`
- `results.marginal_prices_df`, or its defensive-copy accessor
    `results.get_marginal_prices_dataframe()`
- `results.line_congestion_duals_df`, or its defensive-copy accessor
    `results.get_line_congestion_duals_dataframe()`

`results.summary_df` remains available in zonal runs for aggregate system-level
summary tables, exports, and plots. Use `results.area_summary_df` for
per-area summary tables.

### Directional hurdle costs

The zonal exchange CSV retains its existing columns and appends only
`hurdle_costFT_USD` and `hurdle_costTF_USD`, in that order. They are the
nonnegative directional transfers multiplied by their rates for each one-hour
period. Uncharged directions report zero; rates and combined costs are not
additional exchange columns.

Their sum over interfaces/hours equals `results.cost_breakdown["hurdle_cost"]`
and the system summary's `Total hurdle cost` (`$US`) within solver tolerance.
Collection rejects a material discrepancy with the optimized hurdle term.
`results.total_cost` already includes this charge exactly once:
system total = sum of area total costs + system hurdle cost. Area cost
dictionaries and summaries do not receive hurdle charges.

## Troubleshooting
### Solver Performance

For large problems:
- Increase MIP gap: `solver_config["options"]["mip_rel_gap"] = 0.01`
- Set time limit: `solver_config["solve_keywords"]["timelimit"] = 7200`

### Infeasible Solutions

... in progress...

---

## Visualising Results

After running a single optimisation, use `plot_results()` from the
`analytic_tools` sub-package to generate a standard set of publication-ready
figures in one call.

### Generated figures

| File | Description |
|---|---|
| `capacity_donut.png` | Installed capacity by technology (donut chart) |
| `capacity_generation_donuts.png` | Side-by-side capacity and total generation donuts |
| `heatmap_<column>.png` | One hourly dispatch heatmap per eligible generation column, spanning the modeled days |
| `duration_curve_total_thermal_generation.png` | Descending hourly total thermal generation (copperplate) |
| `duration_curve_hydro_generation.png` | Descending hourly hydropower generation in MW (copperplate) |
| `duration_curve_load.png` | Descending hourly load (copperplate) |
| `duration_curve_net_load.png` | Descending hourly net load (copperplate) |
| `duration_curve_imports.png`, `duration_curve_exports.png` | Descending imports or exports when the corresponding generation column is available |
| `duration_curve_vre_curtailment_mw.png`, `duration_curve_vre_curtailment_pct.png` | Combined solar + wind curtailment in MW and % (copperplate) |
| `duration_curve_marginal_price.png` | Descending available copperplate marginal prices; omitted when pricing is unavailable |
| `heatmap_marginal_price.png` | Available copperplate marginal prices by actual hour; omitted for fewer than 24 priced hours |
| `duration_curve_system_total_thermal_generation.png`, `duration_curve_system_load.png`, `duration_curve_system_net_load.png` | Descending system-level thermal generation, load, and net load for zonal results |
| `duration_curve_system_hydro_generation.png` | Hourly hydropower generation summed across all zones before descending sorting |
| `duration_curve_system_imports.png`, `duration_curve_system_exports.png` | System external imports and exports for zonal results, when available |
| `duration_curve_system_vre_curtailment_mw.png`, `duration_curve_system_vre_curtailment_pct.png` | System combined solar + wind curtailment in MW and % for zonal results |
| `duration_curve_zonal_total_thermal_generation.png`, `duration_curve_zonal_load.png`, `duration_curve_zonal_net_load.png` | One independently sorted panel per zone, in a separate figure for each metric |
| `duration_curve_zonal_hydro_generation.png` | Hydropower generation in independently sorted panels for all zones or the ordered `areas=` selection |
| `duration_curve_zonal_imports.png`, `duration_curve_zonal_exports.png` | External imports and exports in per-zone panels, when available |
| `duration_curve_zonal_vre_curtailment_mw.png`, `duration_curve_zonal_vre_curtailment_pct.png` | Combined solar + wind curtailment in per-zone panels, in MW and % |
| `duration_curve_interregional_signed_flows.png` | Independently sorted signed flows in one panel per line; original line directions are preserved |
| `duration_curve_zonal_marginal_prices.png` | One price panel per selected zone, with explicit missing/unavailable states |
| `duration_curve_system_marginal_prices.png` | Combined LMP comparison: selected zonal curves overlaid, or one copperplate curve; not an averaged system price |
| `area_generation_stacks.png` | Annual generation by area, stacked by technology, in zonal results |
| `area_capacity_stacks_power.png` | Installed power capacity by area in zonal results |
| `line_flow_heatmap.png` | Signed interregional line flow by hour when zonal exchange data is available |

Hour-colored duration curves are scatter points without connecting lines. Values are sorted
descending on a `Duration (%)` axis: observation `i` (zero-based) among `N > 1`
observations is at `100 * i / (N - 1)`, so maximum and minimum lie at 0% and 100%.
A single observation lies at 0%. Distinct reference markers and legends show
linearly interpolated values at 5%, 50%, and 95% duration, not ascending
distribution percentiles.

Points retain their original hour-of-day colors after sorting, using Matplotlib's
`jet` colormap and `(stored_hour - 1) % 24`. SDOM hours 1 and 25 are 00:00;
hours 24 and 8760 are 23:00. Each scatter page has one 00-23 hour colorbar;
grouped zonal and line figures use adaptive columns and pagination, with the
same normalization on every panel and page.
Generation and flow curves use MW; marginal-price curves use USD/MWh, preserving
negative prices and signed flows.

Hydropower curves use the collected `Hydro Generation (MW)` dispatch, not
available hydro energy or curtailment. For zonal results, the system curve
sums generation across all zones for each hour **before** sorting; it is not
the sum of independently sorted area curves. The grouped hydro figure follows
the same `areas`, page-size, panel-limit and pagination controls as other zonal
duration curves. Selecting areas does not filter or recompute the system curve.
These figures are included automatically by `plot_results()` and per-case
parametric plotting; no new API arguments or optimization runs are required.

Curtailment includes solar and wind only, not hydro. Hourly curtailment MW is
solar curtailment plus wind curtailment. Availability is solar and wind generation
plus their curtailment (equivalently installed capacities times hourly capacity
factors). Percentage curves use `100 * curtailment_MW / availability_MW`, retaining
zero-availability hours at 0%. System percentages divide summed hourly
curtailment across zones by summed hourly availability, never average zonal
percentages. Calculations precede sorting.

Missing or invalid data produces a warning. Known area/line identities remain
visible as status panels, rather than disappearing or becoming fabricated zero
curves. Real all-zero series remain plotted and labeled. Invalid value/hour pairs
are discarded together; partial panels report valid versus stored observations.
This count does not establish coverage of hours absent from the stored data.
Figures with no identifiable groups are omitted.

The additional `duration_curve_system_marginal_prices.png` restores the combined
price comparison: independently sorted curves use area-specific colors and line
styles, not hour colors, and therefore have no hour colorbar. Each selected area
has a legend entry; unavailable prices are labeled rather than drawn as zeros.
Colors/styles are assigned from the full sorted area inventory, so filtering or
reordering a subset does not change an area's identity. A warning identifies
style reuse for very large inventories. The comparison shares a price axis:
outliers remain visible but may flatten other curves. The separate zonal panels
use independent y scales to show local structure; similar-looking shapes can
represent different magnitudes. Neither view computes an aggregate system LMP.
The overlay uses the current 0-100% duration definition, not the one-based ranks
used by v0.2.13. Reference values remain available in the hour-colored panels.

### Readable grouped pages and area selection

These are plot-call options; no global Matplotlib configuration is required:

```python
# Replot collected zonal results without rerunning optimization.
plot_results(
    results,
    plots_dir="./figures/selected_areas/",
    areas=["ar", "bm", "it"],
    page_size="slide_16_9",
    max_panels_per_page=6,
)
```

Omit `areas` (or use `None`) to include **all zones**. An explicit nonempty
sequence selects and orders area generation/capacity plots, zonal duration
panels, and the combined LMP overlay. Unknown IDs, duplicates, empty sequences,
and bare strings raise `ValueError`. This is a plotting selection: full-system
generation/cost/capacity summaries, line duration curves, and line heatmaps are
not filtered or recomputed. Explicit area selection requires zonal results.

| Option | Default and behavior |
|---|---|
| `page_size` | `"slide_16_9"`: 13 1/3 x 7 1/2 inches, including annotations. Other presets: `"slide_4_3"` (10 x 7 1/2), `"a4_landscape"` (297 x 210 mm), `"letter_landscape"` (11 x 8 1/2 inches). A `(width, height)` tuple specifies inches. |
| `max_panels_per_page` | `None`: automatic capacity. A positive integer tightens the ceiling; it does not force that many panels to fit. |
| `ncols` | `None`: automatic columns. A positive integer fixes the column count; impossible settings raise an actionable error. |
| `panel_aspect` | `2.2`: target data-axis width/height ratio; readability and page bounds take precedence. |

The planner reserves annotation space, requires data axes of at least 2.9 x 1.2
inches, and chooses fewer feasible pages before optimizing panel aspect.
Visible grouped text is at least 16 pt at the exported physical size. Measured
title/legend collisions trigger fewer panels, not smaller text. Titles wrap
without truncation, and impossible labels or a complete overlay legend that
cannot fit produce an actionable error. Scaling an image down inside a slide
also scales its effective font size; use it at the intended placement size.

Grouped pages share one compact horizontal hour colorbar and a marker key.
Each valid panel has its own numeric 5%, 50%, and 95% duration values below the
data rectangle. These are duration-position references, not statistical
percentiles (under conventional linear quantiles, D05 corresponds to Q95).
All signed values and outliers remain present, without clipping, merging or
downsampling. Unused final-page cells have no axes, and panel dimensions remain
consistent across that metric's pages. Use the same full area order/options
across comparable cases to keep identities aligned.

The page controls affect grouped duration figures and the new LMP comparison;
existing system single-panel figures, donuts, category bars and heatmaps keep
their established sizing. The standalone area helpers also retain their
existing `areas=` interface.

**Filename migration:** one-page grouped figures retain the filenames above.
Multiple pages append `_part1`, `_part2`, etc. Each grouped family has a
`.pages.json` ownership manifest. On a successful replot, only stale files owned
by its previous manifest are removed. A failed render retains the last published
family and closes its figures. Conflicting base or part files not listed in the
manifest raise `FileExistsError`: move those files or use a fresh `plots_dir`.
If no manifest exists, a one-page export can still replace a lone legacy base
image. SDOM never broadly deletes matching user files. These grouped image
dimensions, outside reference rows, status panels and paginated filenames are
intentional changes from v0.2.14's fixed two-column layout.

### Basic usage

```python
from sdom import load_data, initialize_model, run_solver, get_default_solver_config_dict
from sdom.analytic_tools import plot_results

data = load_data("./Data/no_exchange_run_of_river/")
model = initialize_model(data, n_hours=8760)
solver_config = get_default_solver_config_dict(solver_name="highs", executable_path="")
results = run_solver(model, solver_config)

if results.is_optimal:
    # Save all plots to ./results_pyomo/my_scenario/plots/
    plot_results(results, output_dir="./results_pyomo/my_scenario/")
```

Plots are saved to `<output_dir>/plots/`.  To override the plots directory
explicitly, use the `plots_dir` parameter instead:

```python
plot_results(results, plots_dir="./my_output_dir/figures/")
```

```{note}
`plot_results()` silently skips the run and logs a warning if the result is
not optimal — it never raises on infeasible solutions.
```

### Controlling the output directory

| Parameter | Behaviour |
|---|---|
| `output_dir="./results/"` | Plots saved to `./results/plots/` |
| `plots_dir="./figures/"` | Plots saved directly to `./figures/` |

Both parameters are optional but at least one must be provided, otherwise a
`ValueError` is raised.

### Full workflow example

This repository-only example reproduces the **168-hour, two-zone strict daily
hydro-budget case** from `tests/test_zonal_daily_hydro_budget.py`. Run from a
repository checkout with development dependencies installed. The preparation
helper copies `Data/zonal_test/` into a temporary directory, adds the tested
hydro bounds, and leaves the canonical inputs unchanged.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.generate_zonal_documentation_examples import prepare_zonal_inputs
from sdom import (
    load_data, initialize_model, run_solver,
    export_results, get_default_solver_config_dict,
)
from sdom.analytic_tools import plot_results

OUTPUT_DIR = str(Path("results") / "zonal_168h")

with TemporaryDirectory(prefix="sdom_zonal_example_") as temporary:
    input_dir = prepare_zonal_inputs(
        Path("Data") / "zonal_test", Path(temporary) / "inputs"
    )
    data = load_data(str(input_dir))
    model = initialize_model(data, n_hours=168)
    solver_cfg = get_default_solver_config_dict(solver_name="highs", executable_path="")
    solver_cfg["solve_keywords"].update(tee=False, report_timing=False, keepfiles=False)
    results = run_solver(model, solver_cfg, case_name="zonal_168h")

if not results.is_optimal:
    raise RuntimeError(f"Optimization failed: {results.termination_condition}")

export_results(results, case="zonal_168h", output_dir=OUTPUT_DIR)
plot_results(results, output_dir=OUTPUT_DIR)

print(f"Model objective : ${results.total_cost:,.0f}")
print(f"Solar PV        : {results.total_cap_pv:.1f} MW")
print(f"Wind            : {results.total_cap_wind:.1f} MW")
```

### Seven-day zonal plot examples

These images are from the base case (`GenMix_Target=1.0`, storage power-CAPEX
factor `1.0`, load factor `1.0`) of the
[168-hour zonal sensitivity example](parametric_analysis.md#sample-results-of-this-example).
They use integration-test inputs, not a calibrated real-world power system.
Generation totals cover seven days, not a full year.

**System capacity and generation mix**

![System capacity and generation mix](../_static/parametric_example/case_plots/capacity_generation_donuts.png)

**System net-load heatmap: seven days of hourly observations**

![Seven-day system net-load heatmap](../_static/parametric_example/case_plots/heatmap_net_load.png)

**System net-load duration curve: one figure for this metric**

![System net-load duration curve](../_static/parametric_example/case_plots/duration_curve_system_net_load.png)

**Per-zone load duration curves: independent sorting and one shared hour colorbar**

![Per-zone load duration curves](../_static/parametric_example/case_plots/duration_curve_zonal_load.png)

**Per-zone available marginal prices**

![Zonal marginal-price duration curves](../_static/parametric_example/case_plots/duration_curve_zonal_marginal_prices.png)

**Signed flow duration curves: one panel per line**

![Signed line-flow duration curves](../_static/parametric_example/case_plots/duration_curve_interregional_signed_flows.png)

---

## Running Parametric & Sensitivity Studies

To run multi-dimensional parameter sweeps in parallel (e.g., sweeping `GenMix_Target`, storage CAPEX, or load growth factors), use the built-in `ParametricStudy` API.

See the dedicated guide: [Parametric & Sensitivity Analysis](parametric_analysis.md)

## Next Steps

- [Explore the Pyomo model structure](exploring_model.md)
- [Parametric & Sensitivity Analysis](parametric_analysis.md)
- [View API reference](../api/index.md)
