# Resiliency Evaluation

The **resiliency module** (`sdom.resiliency`) evaluates how an *already-designed*
power system responds to user-defined outages and de-ratings. For every hour
of the year (or any user-supplied subset), it solves an independent
short-horizon economic-dispatch LP and records expected unserved energy and
related metrics.

This module is purely additive and does not modify any existing module under
`src/sdom/models/`. Capacities are read from prior SDOM design-run snapshots
and treated as fixed parameters.

```mermaid
flowchart TD
    Snapshot[Load design snapshot] --> Baseline[Build baseline dispatch]
    Inputs[Load prior inputs] --> Baseline
    Baseline --> SolveBase[Solve baseline LP]
    SolveBase --> Anchors[Select outage hours]
    Spec[Define outage specification] --> Outage[Build outage dispatch]
    Anchors --> Outage
    Outage --> SolveOutage[Solve outage LP]
    SolveOutage --> Metrics[Aggregate resiliency metrics]
```


---

## Two Optimization Problems

### Thermal minimum-dispatch compatibility

`NoRampsMinDispatchFormulation` is **not implemented for resiliency**, regardless
of fraction values. A small selection-only check in `load_designed_system`
rejects it before reading thermal profiles or snapshots, including with
`attach_cem_data=False`. Thus `evaluate_resiliency` fails before baseline
construction. Direct `build_baseline_dispatch`, `run_resiliency_evaluation`,
and `build_outage_dispatch` calls enforce the same restriction.

All-zero and missing profiles are rejected too: compatibility is determined by
the selected formulation, not by inspecting its time series. Canonical CEM
selections and explicit resiliency formulation overrides are checked; no
positive-profile provenance field or profile scanning is required. Legacy
resiliency behavior is unchanged. Planning and System-adapter support for
minimum dispatch remain available. No availability-scaled thermal outage floor
is implemented.

The module implements two coupled linear programs:

### Problem (B) - Baseline annual dispatch

A pure-LP, fixed-capacity, full-year (or shorter) economic-dispatch problem
that produces:

- Hourly trajectories for storage (`SOC`, `Pcha`, `Pdis`), thermal
  (`Pthermal`), VRE (`Psolar`, `Pwind`), imports (`Pimp`) and exports
  (`Pexp`).
- Monthly fixed and variable demand-charge variables
  $D^{fix}_m, D^{var}_m$ enforced as linear maxima of the tariff-weighted
  imports power inside each month.

Mathematically, problem (B) minimizes

$$
Z^{B} = Z^{B}_{thermal} + Z^{B}_{storage} + Z^{B}_{imp} + Z^{B}_{exp} + Z^{B}_{dem} + Z^{B}_{curt},
$$

subject to power balance, storage dynamics, capacity bounds and the monthly
demand-charge linking constraints

$$
D^{k}_{m} \ge \phi^{k}_{t} \cdot p^{imp}_{t}, \qquad \forall t \in \mathcal{T}_m, \; k \in \{fix, var\}.
$$

Tariffs are expressed in USD/MW, so $D^{k}_{m}$ has units of USD.

### Problem (O) - Per-hour outage dispatch

Anchored at hour $h$, problem (O) is a short-horizon LP defined on the
clipped horizon $\mathcal{T}^{out}_h = [h,\; h + \Delta^{out} + \Delta^{rec} - 1]$.
Three things change relative to (B):

1. Every capacity-bounded asset has a time-varying upper bound
   $\delta_{a,t} \cdot Cap_a$ that drops to the user-defined derating
   $\rho_a$ inside the outage window.
2. Must-run time-series sources (nuclear, hydro, other renewables) are
   scaled by $\delta^{m}_{t}$ directly in the power balance.
3. A non-negative slack $u_t$ (MWh) is added to the power balance and
   penalised at $\pi^{slack}$ (default $10^4$ USD/MWh):

   $$
   Z^{O}(h) = Z^{O}_{thermal} + Z^{O}_{storage} + Z^{O}_{imp} + Z^{O}_{exp} + \pi^{slack} \!\sum_{t} u_t + \pi^{soc} \!\sum_{s} \sigma^{rec}_s + Z^{O}_{curt} + Z^{O}_{FOM}(h).
   $$

Initial SOC is seeded from problem (B) via the boundary parameter
$SOC^{init}_{s} = SOC^{base}_{s,h}$, which feeds the storage dynamics
equation at the anchor hour as the prior state (see
{doc}`../formulation/resiliency_math` §5.3, §5.5). A recovery target
$SOC_{s,\, h + \Delta^{out} + \Delta^{rec}_s} + \sigma^{rec}_s \ge SOC^{rec}_s \cdot Cap^E_s$
is enforced at the end of each storage device's recovery window as a **soft
constraint** with non-negative slack $\sigma^{rec}_s$ priced at $\pi^{soc}$
(default $10^{3}$, below $\pi^{slack}$).

A prorated fixed O&M constant
$Z^{O}_{FOM}(h) = (H^{out}(h)/8760) \cdot Z^{B}_{FOM}$ is added to the
objective so that the reported `objective_value` reflects annualized fixed
costs for the assets carried through the outage horizon (capacities are
fixed in (O), so this term does not affect the optimal dispatch).

Demand-charge variables are excluded from (O) because the outage horizon is
sub-monthly.

See {doc}`../formulation/resiliency_math` for the complete formulation.

---

## Inputs

The resiliency module needs **two directories**:

### 1. Snapshot directory (`snapshot_dir`)

Output CSVs of a prior SDOM design run. Files containing `Phase1` in their
name are excluded automatically.

| File pattern | Used for |
|---|---|
| `*OutputSummary_*<year>*.csv` | Storage / thermal / aggregate VRE capacities (filtered by `scenario_id`). |
| `*OutputSelectedVRE_*<year>*.csv` | Per-plant VRE capacity = `Capacity (MW) x Selection`. |

`OutputGeneration_*.csv` and `OutputStorage_*.csv` are intentionally ignored;
storage SOC is recomputed by re-solving problem (B).

### 2. Previous-stage inputs directory (`inputs_dir`)

Plain time-series and parameter CSVs from the design run (no
`formulations.csv` is needed):

| File pattern | Description |
|---|---|
| `Load_hourly_<year>.csv` | Hourly demand (MW). |
| `CFSolar_<year>.csv`, `CFWind_<year>.csv` | Hourly capacity factors per plant. |
| `Nucl_hourly_<year>.csv` | Must-run nuclear injection (MW). |
| `lahy_hourly_<year>.csv` | Must-run hydro injection (MW). |
| `otre_hourly_<year>.csv` | Other-renewable must-run injection (MW). |
| `Import_Cap_<year>.csv`, `import_prices_<year>.csv` | Hourly grid-imports cap and price. |
| `Export_Cap_<year>.csv`, `export_prices_<year>.csv` | Hourly grid-exports cap and price. |
| `StorageData_<year>.csv` | Storage parameters (`Eff`, `VOM`, ...). |
| `Data_Balancing_units_<year>.csv` | Balancing-unit metadata (`HeatRate`, `FuelCost`, `VOM`). |
| `fixed_dem_charges.csv`, `var_dem_charges.csv` | Hourly $\phi^{fix}_t, \phi^{var}_t$ tariffs (USD/MW). $\phi^{fix}_t$ must be constant within each month. |

Sample fixtures used in the tests are available under
`Data/resiliency_eval/` in the repository.

---

## Outage Specification

`OutageSpec` is the user-facing dataclass that captures the outage scenario
and is broadcast to every anchor hour.

Select the affected assets, outage duration, and recovery duration. An outage
can remove imports entirely or derate selected assets. Use the asset and
technology identifiers from your design.

Components recognized via `VALID_COMPONENTS`:
`imports`, `wind`, `solar`, `balancing_units`, `hydro`, `nuclear`,
`other_renewables`. Must-run components (`hydro`, `nuclear`,
`other_renewables`) only accept `"all"` selectors in this iteration.

The full constructor is documented in the {doc}`API reference <../api/resiliency>`.

---

## Quickstart

### 1. End-to-end with `evaluate_resiliency`

The {download}`resiliency script <../../examples/resiliency.py>` loads the
checked-in MEA design and its original inputs under `Data/resiliency_eval`.
It solves 24 hours of baseline dispatch with HiGHS, then removes all imports
for two hours at each of three outage starts (hours 1, 5, and 10). The
critical load is 50 MW during the outage, followed by two recovery hours.
Run from the repository root; no optional extra is needed.

```powershell
uv run python docs/examples/resiliency.py results/resiliency-example
```

```{literalinclude} ../../examples/resiliency.py
:language: python
:start-after: example-start
:end-before: example-end
```

Check that `outages.csv` contains one `optimal` row per outage start.
`outage_eue.png` plots the distribution of energy unserved across those
starts. The terminal shows aggregate metrics; do not interpret three
selected starts as a full-year reliability estimate.

### 2. Step-by-step (more control, advanced)

To reuse the same baseline across outage specifications, follow the
[lower-level resiliency API](../api/resiliency.md): load the fixed design,
build and solve baseline dispatch, then pass the solved baseline to
`run_resiliency_evaluation`. To inspect just one outage model, use
`build_outage_dispatch` at the chosen start hour.

### 3. Constant critical load during the outage window

Resiliency studies often size storage against a **constant critical load**
(hospital, data center, military base) rather than the original hourly load
profile, which represents normal operations. Pass
`critical_load_MW=X` to override the load parameter with the constant
`X` MW for every hour in the outage sub-horizon
$[h, h + \Delta^{out} - 1]$. Recovery-window hours continue to use the
original $D_t$ so storage replenishment toward the end-of-recovery target
reflects realistic post-outage operations.

The quick start demonstrates `critical_load_MW=50.0`. The same option is
available on `run_resiliency_evaluation` and `build_outage_dispatch`.

`critical_load_MW=None` (default) preserves the original behaviour: the
hourly load series is used everywhere. Negative or non-finite values
(NaN, ±inf) raise `ValueError`; the runner-level entry points
(`run_resiliency_evaluation`, `evaluate_resiliency`) validate the value
once in the parent process so a bad input fails fast instead of being
swallowed by the per-hour error-isolation wrapper. The value used (or
`None`) is recorded on the built model as
`model._sdom_outage_meta["critical_load_MW"]`.

### 4. Optional profiling

Each Pyomo-model builder accepts an opt-in `profile=True` flag that wraps
the build (and solve, in the case of the baseline) with the
{class}`~sdom.utils_performance_meassure.ModelInitProfiler` already used by
the capacity-expansion model. A formatted summary table is logged through
the module logger when profiling is enabled.

Set `profile_baseline=True` to include a profiler in `results.metadata`.
Set `profile_outages=True` with `n_workers=1` to profile outage models.

---

## Results

`run_resiliency_evaluation` (and therefore `evaluate_resiliency`) returns a
`ResiliencyResults` dataclass with one row per start in `per_hour` and run
settings in `metadata`.

### Per-hour DataFrame

`results.per_hour` is indexed by the anchor hour and has the following columns:

| Column | Description |
|---|---|
| `EUE` | $\sum_{t \in \mathcal{T}^{out}_h} u_t$ (MWh). |
| `USE_hours` | # of hours with $u_t > 10^{-6}$. |
| `max_unserved_MW` | $\max_{t} u_t$. |
| `objective_value` | Solver objective $Z^O(h)$. |
| `solver_status` | Pyomo termination condition (or `"error"`). |
| `solve_time_s` | Wall-clock time for that hour. |
| `truncated` | `True` when end-of-year clipping shortened $\mathcal{T}^{out}_h$. |
| `error_message` | Formatted traceback when a worker raised. |

Use `to_dataframe()` to promote the hour index to a column, as in the tutorial.

### Aggregate metrics

Call `results.metrics(level="aggregate")` for loss-of-load probability,
expected hours of unserved energy per scenario, EUE statistics, and
counts of successful and errored evaluations. See the
[results container](../api/resiliency.md#results-container) for the API.

#### Probability-weighted expected metrics (renormalize)

``EUE_expected`` and ``USE_hours_expected`` apply an outage-start
probability ``P(h)`` per evaluated anchor hour and report the expected
value:

``EUE_expected = sum_h P(h) * EUE(h)``,
``USE_hours_expected = sum_h P(h) * USE_hours(h)``.

The default convention is **renormalize**: ``P(h) = 1 / len(hours)`` over
the evaluated (non-errored) anchor set so the weights sum to ``1`` even
when only a subset of the year was simulated. With uniform weights this
identically equals the existing ``mean_EUE`` / ``LOLE`` values; the keys
are carried separately so future severity-weighted schemes can replace
the uniform weight without changing the persisted ``summary.json``
schema or the existing unweighted metric names.

The results container also provides `lolp()`, `lole()`, `eue(p=0.95)`, and
`eue_total()` accessors.

### Persistence

The tutorial's CSV export does not need a Parquet engine. To persist the full
result container, use `results.save(directory)` and `ResiliencyResults.load(directory)`.
`save()` writes `per_hour.parquet` and `summary.json` and requires `pyarrow`
or `fastparquet`. In a uv checkout, add one for the invocation with `uv run --with pyarrow`.

---

## Plotting

`plot_metric_distribution` renders the empirical distribution of any numeric
column of `results.per_hour`. Three styles are supported:

- `kind="hist"` - histogram of metric values.
- `kind="ecdf"` - empirical CDF, monotonically non-decreasing in $[0, 1]$.
- `kind="exceedance"` - exceedance curve $1 - \mathrm{ECDF}$.

Errored rows (`solver_status == "error"`) are dropped automatically before
plotting.

---

## Logging

Use `configure_logging` with `INFO` for high-level steps or `DEBUG` for
model-construction details.

INFO-level events: pipeline entry/exit, baseline LP build/solve termination,
runner start/finish, save target. DEBUG-level events: per-block
construction, scenario-id resolution, solver dispatch path (serial vs.
`ProcessPoolExecutor`), errored rows dropped before plotting.
