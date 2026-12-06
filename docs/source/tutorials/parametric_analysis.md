# Parametric & Sensitivity Analysis

SDOM's `ParametricStudy` class lets you run a multi-dimensional sensitivity
study with a single Python script.  You define which parameters to vary and
over what values, and SDOM automatically generates every combination
(Cartesian product), solves each one in a separate worker process, and
writes per-case CSV outputs plus a consolidated summary.

```{important}
For new work, use the [Infrasys System interface](../how_to/infrasys_integration.md). In SDOM v0.3.0 it becomes the only supported workflow; the dict-based `load_data` and `initialize_model` interface is deprecated. The current v0.2.xx release continues to support existing dict-based scripts, including the legacy `ParametricStudy` example below.
```

---

## When to use parametric analysis

The table below maps the most common analysis needs to the sweep type that
implements them. Each sweep type is documented in detail in the
**Sweep types** section below.

| Use case | Recommended approach | Typical parameters / inputs |
|---|---|---|
| Single scenario | `run_solver()` directly | — |
| Sensitivity on a scalar input | `ParametricStudy` + **Scalar sweep** (`add_scalar_sweep`) | Any row of `data["scalars"]` — e.g. `GenMix_Target`, `r` (discount rate), `LifeTimeVRE`, `EUE_max`, `AlphaNuclear`, `AlphaLargHy`, `AlphaOtheRe` |
| Sensitivity on storage costs or performance (uniform across all storage technologies) | `ParametricStudy` + **Storage factor sweep** (`add_storage_factor_sweep`) | Any row of `data["storage_data"]` — e.g. `P_Capex`, `E_Capex`, `Eff`, `FOM`, `VOM`, `Lifetime`, `Min_Duration`, `Max_Duration` |
| Sensitivity on a time-series profile (load growth, hydro availability, import/export limits or prices) | `ParametricStudy` + **Time-series sweep** (`add_ts_sweep`) | `load_data`, `large_hydro_data`, `large_hydro_max`, `large_hydro_min`, `cap_imports`, `price_imports`, `cap_exports`, `price_exports` |
| Full sensitivity across multiple parameters | `ParametricStudy` combining several of the sweep types above (every Cartesian combination is evaluated) | Any combination of the rows above |

---

## Quick-start example

Compare `GenMix_Target` values of 0.8 and 1.0 on the same 24-hour Copperplate
fixture. Only the target changes between cases. The script uses the optional
Infrasys extra and HiGHS; see the
[parametric API](../api/parametric.md) for the dictionary-based interface.

```mermaid
flowchart TD
  Inputs[Load base data] --> Define[Define parameter sweeps]
  Define --> Cases[Generate case combinations]
  Cases --> Solve[Run case solves]
  Solve --> Check{Case optimal}
  Check -->|yes| Export[Write outputs and plots]
  Check -->|no| Record[Record failed case]
  Export --> Summary[Create study summary]
  Record --> Summary
```

```{important}
**Windows users:** Every script that calls `study.run()` **must** guard
its entry point with `if __name__ == "__main__":`.  On Windows, Python
spawns child processes by re-importing the main script; without this
guard the script recurses infinitely.  This is a standard Python
requirement — see
[Safe importing of main module](https://docs.python.org/3/library/multiprocessing.html#the-spawn-and-forkserver-start-methods).
```

From the repository root, run the
{download}`sensitivity script <../../examples/sensitivity.py>`.
It uses `Data/no_exchange_run_of_river` and writes to the directory you supply.

```powershell
uv run --extra infrasys python docs/examples/sensitivity.py results/sensitivity-example
```

```{literalinclude} ../../examples/sensitivity.py
:language: python
:start-after: example-start
:end-before: example-end
```

Check for `2 optimal cases`, one CSV summary per target, and
`sensitivity_plots/cost_comparison.png`. Compare the two bars' cost components
and the installed capacity rows in the case summaries. This short result is
not an annual plan.

---

## Sample results of this example

The figures below are sample output from a **separate seven-day Zonal study**
(12 cases: `GenMix_Target` × 3, `P_Capex` × 2, `load` × 2), not from the
short Copperplate script above. The study copies `Data/zonal_test`, adds
hourly hydro bounds and uses strict daily hydro budgets. See the
[numeric provenance](../_static/parametric_example/provenance.json) and the
[developer regeneration instructions](../developer_guide/sdom_Developers_guide.md#regenerate-published-figures).
Generation and curtailment energy totals cover the modeled
seven days; capacity decisions remain in MW. The objective includes the
model's investment and operating costs and is not a weekly operating-cost bill.

### Cross-case sensitivity plots

**Installed capacity by technology**

![Capacity comparison](../_static/parametric_example/sensitivity_plots/capacity_comparison.png)

**Total generation by technology**

![Generation comparison](../_static/parametric_example/sensitivity_plots/generation_comparison.png)

**VRE curtailment (absolute, MWh)**

![Curtailment — absolute](../_static/parametric_example/sensitivity_plots/curtailment_absolute.png)

**VRE curtailment (percentage)**

![Curtailment — percentage](../_static/parametric_example/sensitivity_plots/curtailment_percentage.png)

### Per-case plots

For each optimal case, individual figures are generated.
The sample below is from case `GenMix_Target=1.0 | P_Capex×1.0 | load×1.0`.

**Installed capacity donut**

![Capacity donut](../_static/parametric_example/case_plots/capacity_donut.png)

**Capacity and generation donuts (side by side)**

![Capacity and generation donuts](../_static/parametric_example/case_plots/capacity_generation_donuts.png)

**Hourly dispatch heatmap — system VRE generation over seven days**

![Heatmap — VRE generation](../_static/parametric_example/case_plots/heatmap_vre_generation.png)

**Hourly dispatch heatmap — system net load over seven days**

![Heatmap — net load](../_static/parametric_example/case_plots/heatmap_net_load.png)

**Installed power capacity by zone**

![Installed power capacity by zone](../_static/parametric_example/case_plots/area_capacity_stacks_power.png)

**System load duration curve**

Each system metric has a separate standalone figure. Points retain their original
hour-of-day colors, with interpolated 5%, 50%, and 95% duration markers.

![System load duration curve](../_static/parametric_example/case_plots/duration_curve_system_load.png)

**Solar + wind curtailment percentage by zone**

Each panel independently sorts one zone's hourly percentages; both share the
00-23 hour color scale.

![Zonal curtailment percentage duration curves](../_static/parametric_example/case_plots/duration_curve_zonal_vre_curtailment_pct.png)

**Signed interregional flows over seven days**

The sign retains the line's defined direction; this is not zonal net interchange.

![Signed line-flow heatmap](../_static/parametric_example/case_plots/line_flow_heatmap.png)

Each optimal per-case plot directory also includes the applicable duration
curves. Copperplate cases produce thermal-generation, hydropower, load, net-load, and combined
solar + wind curtailment (MW and %) curves, plus conditional imports, exports,
and marginal-price curves. They
also produce the copperplate marginal-price heatmap when at least 24 priced
hours are available. Zonal cases produce system thermal-generation, hydropower, load, and
net-load, external import/export, and combined solar + wind curtailment curves,
with separate system and per-zone subplot figures for each metric;
per-line signed-flow and per-zone marginal-price subplot figures;
annual generation and installed-capacity stacks by area; and a signed
line-flow heatmap when exchange data is available. These are individual case
artifacts only; they are not cross-case comparison curves. Set
``plot_per_case=False`` to suppress all per-case plots, including duration
curves, copperplate price heatmaps, and zonal per-area figures.

Per-case duration curves inherit the single-run scatter contract: descending
values on a 0-100% `Duration (%)` axis, `jet` colors retaining each observation's
original hour of day, and interpolated 5%, 50%, and 95% reference markers.
Zonal/line grids use bounded, adaptive pages with 16 pt minimum text and one
shared 00-23 hour scale. Each case also includes a combined LMP duration
comparison: selected zonal curves overlaid, or one copperplate curve.
Hourly curtailment percentages use combined solar + wind availability; zero
availability stays at 0%, and system percentages use ratios of hourly sums
rather than averages of zonal percentages. See
[generated figures](../how_to/running_and_outputs.md#generated-figures) for the full
filename inventory and numerical definitions. Cross-case sensitivity plots
are unchanged.

The keyword-only `areas`, `page_size`, `max_panels_per_page`, `ncols`, and
`panel_aspect` options are forwarded to each per-case `plot_results` call.
Omitting `areas` includes all zones; supplying a sequence filters area-based
plots and the LMP overlay, not system totals or line plots. These options do not
change cross-case sensitivity charts and have no per-case effect when
`plot_per_case=False`. `max_cases_per_figure` remains the separate cap on
comparison bars. See
[grouped pages and area selection](../how_to/running_and_outputs.md#readable-grouped-pages-and-area-selection)
for presets, validation and the `_partN` / `.pages.json` filename convention.

---

## Sweep types

### Scalar sweep — `add_scalar_sweep(data_key, param_name, values)`

Replaces a single entry in a row-indexed DataFrame with discrete absolute values.

For example, vary the `GenMix_Target` row of `scalars`.

### Storage factor sweep — `add_storage_factor_sweep(param_name, factors)`

Multiplies the entire `data["storage_data"].loc[param_name]` row (all
storage technologies) by each factor uniformly.

For example, apply factors to the `P_Capex` row.

### Time-series sweep — `add_ts_sweep(ts_key, factors)`

Multiplies the numeric column of a time-series DataFrame by each factor.
The column name is resolved automatically:

| `ts_key` | Column scaled |
|---|---|
| `"load_data"` | `"Load"` |
| `"large_hydro_data"` | `"LargeHydro"` |
| `"large_hydro_max"` | `"LargeHydro_max"` |
| `"large_hydro_min"` | `"LargeHydro_min"` |
| `"cap_imports"` | `"Imports"` |
| `"price_imports"` | `"Imports_price"` |
| `"cap_exports"` | `"Exports"` |
| `"price_exports"` | `"Exports_price"` |

---

## Cartesian product and case naming

Every combination of all registered sweeps is evaluated.  A study with
3 scalar values, 2 storage factors, and 3 load factors produces
**3 × 2 × 3 = 18 cases**.

Each case receives a deterministic, filesystem-safe name derived from its
parameter values, for example:

```
GenMix_Target=0.90_P_Capexx0.8_load_datax1.05
```

This name is used as the `case_name` in `run_solver` and as the
sub-directory name under `output_dir`.

```{note}
If two combinations happen to produce the same safe name after character
substitution (e.g. both `1.0/2` and `1.0_2` collapse to `1.0_2`), SDOM
automatically appends the case's Cartesian-product index as a suffix
(`<name>_<index>`) so every case directory is always unique.
```

---

## Output structure

Illustrative output layout for a larger multidimensional study (not the
exact file listing of the quick start):

```
Data/no_exchange_run_of_river/results/
├── GenMix_Target=0.0_P_Capexx0.7_load_datax1.0/
│   ├── OutputGeneration_<case_name>.csv
│   ├── OutputStorage_<case_name>.csv
│   ├── OutputSummary_<case_name>.csv
│   ├── OutputThermalGeneration_<case_name>.csv
│   ├── OutputInstalledPowerPlants_<case_name>.csv
│   └── plots/
│       ├── capacity_donut.png
│       ├── capacity_generation_donuts.png
│       ├── heatmap_VRE_Generation_(MW).png
│       ├── heatmap_All_Thermal_Generation_(MW).png
│       ├── heatmap_Hydro_Generation_(MW).png
│       ├── heatmap_Nuclear_Generation_(MW).png
│       ├── heatmap_Other_Renewables_Generation_(MW).png
│       ├── heatmap_Storage_Charge_Discharge_(MW).png
│       ├── heatmap_Load_(MW).png
│       └── heatmap_Net_Load_(MW).png
│       ├── duration_curve_total_thermal_generation.png
│       ├── duration_curve_load.png
│       ├── duration_curve_net_load.png
│       ├── duration_curve_marginal_price.png
│       └── heatmap_marginal_price.png
├── GenMix_Target=0.0_P_Capexx0.7_load_datax1.4/
│   └── ...                                        # same structure, 11 more cases
├── ...
├── sensitivity_plots/
│   ├── capacity_comparison.png
│   ├── generation_comparison.png
│   ├── curtailment_absolute.png
│   ├── curtailment_percentage.png
│   └── cost_comparison.png
└── parametric_summary.csv
```

`parametric_summary.csv` has one row per case and always includes:

| Column | Description |
|---|---|
| `case_name` | Unique identifier |
| `<data_key>.<param_name>` | Value used for each scalar sweep |
| `storage_data.<param>_factor` | Factor used for each storage sweep |
| `<ts_key>_factor` | Factor used for each ts sweep |
| `is_optimal` | `True` if the solver found an optimal solution |
| `total_cost` | Objective value (USD) |
| `solver_status` | Solver status string |
| `termination_condition` | Solver termination condition |

---

## Performance guidance

- **`n_cores`** — Each worker process builds its own Pyomo model and runs
  the solver independently.  Memory consumption scales roughly linearly with
  the number of *concurrent* workers — not with the total sweep size — because
  each worker deep-copies the base data **inside its own process** (lazy copy),
  so the parent process holds only one copy of the data at all times.
  A safe starting point is 4 workers; increase only if memory usage is comfortable.
  Pass `n_cores=None` to use all available cores minus one.

- **Large sweeps** — For 50+ cases, consider whether `output_dir` is on a
  fast local disk; solver log files (HiGHS/CBC) are written per process and
  may create I/O contention on networked drives.

- **`n_hours=72` for debugging** — Use a short horizon to verify sweep
  logic and case naming before committing to a full 8760-hour run.

- **Failed cases** — `ParametricStudy.run()` never raises on individual case
  failures.  Inspect `result.is_optimal` and `result.termination_condition`
  per result, and check `parametric_summary.csv` for a consolidated view.
  Failed cases have `total_cost=NaN` in the summary so they are
  distinguishable from valid zero-cost results.

---

## Visualising parametric results

After calling `study.run()`, use `plot_parametric_results()` from the
`analytic_tools` sub-package to automatically produce:

- **Per-case plots** — capacity donut, capacity + generation donuts, and
  hourly dispatch heatmaps and applicable duration curves for every optimal case, saved under
  `<output_dir>/<case_name>/plots/`.
- **Cross-case comparison plots** — grouped stacked-bar charts for installed
  capacity, total generation, VRE curtailment, and CAPEX + OPEX costs by
  technology, saved under `<output_dir>/sensitivity_plots/`.

  | File | Description |
  |---|---|
  | `capacity_comparison.png` | Installed capacity by technology (GW) |
  | `generation_comparison.png` | Generation over the modeled hours by technology (TWh) |
  | `curtailment_absolute.png` | VRE curtailment in absolute terms (GWh) |
  | `curtailment_percentage.png` | VRE curtailment as percentage of total generation |
  | `cost_comparison.png` | CAPEX (solid) and OPEX (hatched) by technology ($M USD) |

The tutorial groups by `GenMix_Target`. In the larger Zonal study, the groups
combine `GenMix_Target` and `P_Capex`, with bars distinguished by `load_data`.

### Grouping strategy

Use `group_by`, `hue_by`, and `facet_by` to control how cases are arranged.
Pass the same name that was registered with the sweep methods.

| Parameter | Role |
|---|---|
| `group_by` | X-axis clusters — one cluster per unique combination of values (required) |
| `hue_by` | Bars within each cluster, colour-coded by this dimension (optional) |
| `facet_by` | One complete figure per unique value of this dimension (optional) |

```{tip}
Dimension names must match exactly the names registered with the sweep
methods.  Use `study.case_metadata[0].keys()` to inspect available names
after a run.
```

---

### Additional options

With the dictionary results plotter, set `plot_per_case=False` to skip individual
plots (including duration curves). Set `output_dir` to redirect the plots,
`max_cases_per_figure` to split comparisons into parts, and `facet_by` to create
a separate comparison for each value of a sweep dimension.

