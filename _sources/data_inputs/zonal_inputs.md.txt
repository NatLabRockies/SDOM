# Zonal Inputs

This page documents all CSV inputs used when running SDOM with:

```csv
Component,Formulation
Network,AreaTransportationModelNetwork
```

Use this together with [Inputs](inputs.md).

See the {ref}`common file inventory <input-inventory>` for the root requirements.

(zonal-input-inventory)=
| Filename | Requirement | Applies when | Purpose |
| --- | --- | --- | --- |
| `areas.csv` | Optional | Explicit area declaration; otherwise infer from profiles and asset ownership | {ref}`Area identifiers <zonal-area-schema>` |
| `interconnections.csv` | Conditional | Zonal mode | {ref}`Interface orientation and hurdle rates <zonal-interface-orientation>` |
| `LineCap_FT.csv` | Conditional | Zonal mode | {ref}`Forward capacity <zonal-forward-capacity>` |
| `LineCap_TF.csv` | Conditional | Zonal mode | {ref}`Reverse capacity <zonal-reverse-capacity>` |
| `Thermal_MinDispatchFraction.csv` | Conditional | `Thermal = NoRampsMinDispatchFormulation` | {ref}`Common plant-hour profile <input-thermal-floor>` (not area-tagged) |

The base input guide provides field units and primary equation links for all
technology, profile, cost, and scalar inputs. In zonal mode, those equations
apply within each area's block unless noted otherwise. The additional
**Main use (math)** references below identify network and ownership uses.

## Zonal Conventions

- `@` is a reserved delimiter in wide CSV headers.
- Wide files use `<entity>@<area_id>@` columns.
- Within one file, non-key columns must be all tagged or all untagged.
- `area_id` values must be consistent across files.
- In row-oriented files (`CapSolar.csv`, `CapWind.csv`, `Data_BalancingUnits.csv`), IDs must be globally unique across areas.
- `StorageData.csv` allows repeated technology names across areas because headers are tagged (for example `Li-Ion@A1@`, `Li-Ion@A2@`).
- A demand-only area may omit its technology rows and profile columns, not
  the required root files. Missing local fleets produce empty sets; missing
  local nuclear and other-renewables profiles produce zero injections.
  To omit hydro, omit the area from all hydro profiles including both
  bounds under budget hydro. The area can be supplied through inter-area
  transfers. A missing demand column is not treated as zero demand.

## Network Selector

### formulations.csv

Add a `Network` row:

```csv
Component,Formulation
Network,AreaTransportationModelNetwork
```

Valid values:

- `CopperPlateNetwork`
- `AreaTransportationModelNetwork`

If `Network` is missing, SDOM defaults to `CopperPlateNetwork`.

## Optional Curtailment Rates

Use the global `SolarCurtailmentCost`, `WindCurtailmentCost`, and
`HydroCurtailmentCost` rows in the existing `scalars.csv` (`Parameter,Value`).
Each independently defaults to `0.0` USD/MWh and activates only when nonzero.
The same rates apply to every area; no tagged scalar columns, area-specific
rate files, or new formulation toggle are required. Empty resource fleets
contribute zero. Hydro rates apply only to unused upper-bound period budgets.

Supplied blank, nonnumeric, nonfinite, and duplicate rates fail with a
parameter-naming error. Finite negative rates reward curtailment and may
materially alter dispatch and investment. See
[validation and append-only example](inputs.md#optional-curtailment-cost-scalars),
[area objective contributions](../formulation/zonal_math_formulation.md#objective), and
[area/system cost reporting](../how_to/running_and_outputs.md#curtailment-cost-totals).

## Optional Local Capacity Margin

Add `Reserves,CapacityMarginFormulation` to `formulations.csv` and optionally
`capacity_marging_fraction,0.04` to the existing `scalars.csv` under its
`Parameter,Value` header. The exact spelling is intentional. This is one
global dimensionless fraction (4% in this example), applied independently
to every area's gross demand at every hour, not a per-area input.

The default fraction is `0.0`; enabled blank, nonnumeric, nonfinite, and negative
values fail model construction. Values are fractions, never implicitly divided
by 100. Only the exact enabled selection adds equations. A missing row,
`notModel`, or any other nonmatching selection leaves reserves disabled and
does not require or consume this scalar; a scalar row alone cannot enable them.
See [scalar validation and examples](inputs.md#optional-capacity-margin-scalar).

No new files are required. The adequacy duration is fixed at one hour and
cannot be configured. Existing scheduled inter-area net imports count toward
the capability requirement: imports are credited and exports deducted using
the same signed flows as the supply balance. No new inputs or transfer
variables are needed. A demand-only area can meet an enabled zero margin
through scheduled imports, but a positive margin still requires local upward
headroom. Unused remote capability and spare line capacity do not provide
additional reserve transfers. External imports/exports remain unsupported in
zonal mode. Existing network and energy-balance equations are unchanged.
See [capability equations](../formulation/zonal_math_formulation.md#optional-local-capacity-margin).

| Parameter | Meaning | Units | Expected type | Main use (math) |
| --- | --- | --- | --- | --- |
| `capacity_marging_fraction` | Shared optional margin, default `0.0`; applies to each area's gross hourly demand when enabled. | Dimensionless fraction | float | $m$ in the [local capacity-margin requirement](../formulation/zonal_math_formulation.md#optional-local-capacity-margin). |

Storage contributes credited supply MW bounded by installed discharge power
and beginning-of-hour SOC. This is not an upward reserve award and does not
depend on scheduled charging/discharging or add another charging obligation.
No new storage input columns are required.

## New Zonal Files

### Conditional thermal minimum-dispatch profile

The [hourly thermal profile](inputs.md#optional-hourly-thermal-minimum-dispatch)
uses the same root `Thermal_MinDispatchFraction.csv` in zonal mode.
Headers are globally unique plant IDs, **not** `plant@area@` columns.
Ownership comes only from `Data_BalancingUnits.csv`'s existing `area_id`.
The global profile is validated before selecting each area's plant columns;
an area without thermal plants receives an hour-only slice. Static global
and per-area ownership/capacity views must agree for directly supplied data.
Copperplate aggregation preserves each plant's fractions separately without
averaging or capacity weighting. No additional per-area profile registry exists.

See the [column and unit table](inputs.md#optional-hourly-thermal-minimum-dispatch)
and [per-area thermal minimum-dispatch equations](../formulation/zonal_math_formulation.md#optional-thermal-minimum-dispatch).

### areas.csv

(zonal-area-schema)=
Optional in zonal mode. When present, it declares the allowed `area_id` values.
When omitted, SDOM infers areas from tagged wide-file headers and `area_id`
columns in row-oriented files, or falls back to `default` without area
encoding. Use one row per unique, nonblank `area_id`. The optional
`description` is stored as empty text when omitted or blank. Topology
endpoints reference the declared or inferred IDs; they do not create areas.

| Column | Meaning | Units | Expected type | Main use (math) |
| --- | --- | --- | --- | --- |
| `area_id` | Area identifier (primary key). | Not applicable; identifier | string | Defines index $a$ in the [area set](../formulation/zonal_math_formulation.md#sets) and [per-area supply balance](../formulation/zonal_math_formulation.md#per-area-supply-balance). |
| `description` | Free-text area description. | Not applicable; metadata | string | No optimization equation; descriptive metadata for the [area set](../formulation/zonal_math_formulation.md#sets). |

Example:

```csv
area_id,description
A1,North area
A2,South area
```

### interconnections.csv

(zonal-interface-orientation)=
Required in zonal mode. One row per interface; `line_id` is the primary
key. Endpoints must be distinct known areas, and an ordered
(`from_area`, `to_area`) pair cannot repeat. This is a reference orientation,
not a one-way restriction. See the {ref}`signed-flow bounds <zonal-flow-bounds>`.

| Column | Meaning | Units | Expected type | Main use (math) |
| --- | --- | --- | --- | --- |
| `line_id` | Unique line identifier matching line-capacity columns. | Not applicable; identifier | string | Defines index $l$ in the [line set](../formulation/zonal_math_formulation.md#sets) and [network capacity constraints](../formulation/zonal_math_formulation.md#network-constraints). |
| `from_area` | Stored origin area of the line's positive-flow direction. | Not applicable; identifier | string | Defines $\mathcal L_{out}(a)$ and signed outflow in [per-area supply balance](../formulation/zonal_math_formulation.md#per-area-supply-balance). |
| `to_area` | Stored destination area of the line's positive-flow direction. | Not applicable; identifier | string | Defines $\mathcal L_{in}(a)$ and signed inflow in [per-area supply balance](../formulation/zonal_math_formulation.md#per-area-supply-balance). |
| `hurdle_rateFT` | Optional charge for positive (from-to) transfers; default zero. | USD/MWh | finite nonnegative float | $r_l^{FT}$ in {ref}`directional hurdle costs <zonal-hurdle-costs>`. |
| `hurdle_rateTF` | Optional charge for negative (to-from) transfers; default zero. | USD/MWh | finite nonnegative float | $r_l^{TF}$ in {ref}`directional hurdle costs <zonal-hurdle-costs>`. |

Example:

```csv
line_id,from_area,to_area,hurdle_rateFT,hurdle_rateTF
L_A1_A2,A1,A2,3.0,5.0
```

The two rate columns are independently optional. Missing columns and explicit
zeros disable their direction's charge without warning. Blank cells become zero
with a warning naming the interface and column. Supplied negative, nonnumeric,
NaN, and infinity values fail validation, including when inputs are supplied as
Python dictionaries. Errors identify the file, interface, column, and value.
Rates are constant over the hourly horizon. Equal rates give symmetric charges;
there is no symmetric `hurdle_rate` column, new file, or activation toggle.
Costs are reported at system and interface/hour levels, never allocated to areas.

### LineCap_FT.csv

(zonal-forward-capacity)=
Required in zonal mode. The numeric `<line_id>` field is the nonnegative
forward power limit (MW) from `from_area` to `to_area`, used as the
{ref}`upper bound <zonal-flow-bounds>` on signed flow.

### LineCap_TF.csv

(zonal-reverse-capacity)=
Required in zonal mode. The numeric `<line_id>` field is the nonnegative
reverse power limit (MW) from `to_area` to `from_area`; its **negative**
is the {ref}`lower bound <zonal-flow-bounds>` on signed flow.

Each file has one row per hour and one column per topology `line_id`.
The first column (conventionally `*Hour`) supplies the integer hour key;
column position after that does not determine line ownership. Use unique
one-based hours and a numeric value in every cell: there is no default
for a missing hour, blank capacity, or missing line. Zero closes that
direction for that hour. With nonempty topology, the CSV loader checks for
8,760 rows, even for a short solve; the model looks up its effective hours by `(hour, line_id)`
in the tables and stores the limits as `(line_id, hour)` parameters.

| File | Column | Meaning | Units | Expected type | Main use (math) |
| --- | --- | --- | --- | --- | --- |
| Both line-cap files | `*Hour` | One-based hourly index. | Hour index; one-hour steps | int | Index $h$ in [network capacity constraints](../formulation/zonal_math_formulation.md#network-constraints). |
| `LineCap_FT.csv` | `<line_id>` | Maximum power in the stored `from_area` to `to_area` direction. | MW | float | $\overline F^{FT}_{l,h}$ in [network limits](../formulation/zonal_math_formulation.md#network-constraints): $f_{l,h} \le \overline F^{FT}_{l,h}$. |
| `LineCap_TF.csv` | `<line_id>` | Maximum power in the reverse direction. | MW | float | $\overline F^{TF}_{l,h}$ in [network limits](../formulation/zonal_math_formulation.md#network-constraints): $-f_{l,h} \le \overline F^{TF}_{l,h}$. |

Excerpt from both directional files in `Data/zonal_test` (the two limits
happen to be equal). At hour 1, `L_A1_A2` can carry up to 500 MW in either
direction: `+500` is A1 to A2 and `-500` is A2 to A1.

```csv
*Hour,L_A1_A2
1,500.0
2,500.0
```

## Modified Existing Files in Zonal Mode

### Row-oriented files with area column

- `CapSolar.csv`
- `CapWind.csv`
- `Data_BalancingUnits.csv`

For multi-area ownership, add a nonblank `area_id` on every asset row.
An untagged legacy table is assigned to `default`, not broadcast to all
areas. Do not use blank owners: they are not assigned to an area.

| Column | Meaning | Units | Expected type | Main use (math) |
| --- | --- | --- | --- | --- |
| `area_id` | Owner of each VRE site or thermal plant; other fields retain the [base input schemas](inputs.md). | Not applicable; identifier | string | Assigns plants to each area in [supply balance](../formulation/zonal_math_formulation.md#per-area-supply-balance), [thermal floors](../formulation/zonal_math_formulation.md#optional-thermal-minimum-dispatch), and [capacity margin](../formulation/zonal_math_formulation.md#optional-local-capacity-margin). |

For `CapSolar.csv` and `CapWind.csv`, `capacity` (lowercase) remains the installed-capacity upper bound in MW. The optional canonical `MinCapacity` column is the installed-capacity lower bound in MW. If the column is omitted or its value is blank or `NaN`, SDOM uses `0` MW. Provided values must be finite and satisfy `0 <= MinCapacity <= capacity`; `capacity = 0` is valid only when `MinCapacity` is omitted, blank, `NaN`, or `0`. In the Infrasys System interface, this lower bound maps to `min_active_power`.

Example:

```csv
sc_gid,area_id,capacity,MinCapacity,CAPEX_M,trans_cap_cost,FOM_M
132876,A1,430.68,100,708.55,5323.33,8.29
Nordeste,A2,1.0,,6209.28,0,94.08
```

### Wide files with tagged headers

Typical files:

- `Load_hourly.csv`
- `Nucl_hourly.csv`
- `otre_hourly.csv`
- `lahy_hourly.csv`
- `lahy_max_hourly.csv`, `lahy_min_hourly.csv` (if budget hydro)
- `StorageData.csv`

Use the canonical value names (`Load`, `Nuclear`, `OtherRenewables`,
`LargeHydro`) before `@<area_id>@`, one value column per area and profile.
The Zonal builder also accepts `LargeHydro_Max@<area_id>@` and
`LargeHydro_Min@<area_id>@` in the corresponding bound files; use
`LargeHydro@<area_id>@` if the same directory must work with Copperplate
aggregation. A tagged bound joins its area's reference profile on `*Hour`.
Storage uses `<technology>@<area_id>@`, with property rows unchanged.
Fully untagged legacy files belong to `default`; tags are not added
to the first column (`*Hour` or the storage property key).

Tagged profiles retain the [base file units and equation references](inputs.md).
The [hydro formulation choices](inputs.md#large-hydropower) apply independently
to every area: existing daily/monthly names enforce energy equality, while
explicit `UpperBound` names allow unused period energy. Area budgets remain
unscaled; `AlphaLargHy` scales hourly bounds only.
`@area_id@` assigns each profile or storage technology to an area in
[per-area supply balance](../formulation/zonal_math_formulation.md#per-area-supply-balance)
and [local capacity margin](../formulation/zonal_math_formulation.md#optional-local-capacity-margin).
The clean-share target still uses the
[system-wide clean-share constraint](../formulation/zonal_math_formulation.md#system-wide-clean-share-constraint).

Example:

```csv
*Hour,Load@A1@,Load@A2@
1,800,600
2,820,590
```

### Capacity-factor files

- `CFSolar.csv`
- `CFWind.csv`

These remain plant-keyed and do not require `@area_id@` tags. Each capacity
factor column is assigned to an area through the matching `sc_gid` record in
`CapSolar.csv` or `CapWind.csv`; those capacity tables therefore require an
`area_id` column in zonal mode.

The capacity-factor units and [PV/wind availability equations](../formulation/sdom_math_formulation.md#vre-balance-constraints)
are unchanged; each area's factors also enter
[local capacity margin](../formulation/zonal_math_formulation.md#optional-local-capacity-margin).

## Zonal Support Boundaries

External import/export files are not Zonal inputs: select `NotModel` for
both components. Zonal initialization also rejects
`with_resilience_constraints=True`; this is an API flag, not a CSV selector.

## CopperPlate Aggregation Fallback

If zonal data is loaded while `Network=CopperPlateNetwork`, SDOM aggregates all areas into a single synthetic `default` area.

High-level behavior:

- Hourly demand, fixed generation, hydro profiles and bounds, and external
  trade capacities (when loaded) are summed across areas.
- External trade prices are averaged at each hour using the corresponding
  directional capacities as weights.
- VRE and thermal assets retain their IDs and individual properties; area
  ownership is dropped. Storage columns remain distinct technologies after
  stripping tags; duplicate resulting technology names are an error.
- Interconnection and line-cap files are ignored, and aggregation is logged.

## Validation Summary

Common validation errors in zonal mode:

- Missing required files (`interconnections.csv`, `LineCap_FT.csv`, `LineCap_TF.csv`).
- Unknown area IDs in tagged columns or topology.
- Mixed tagged and untagged columns in a single wide file.
- Duplicate `line_id` or duplicate `(from_area, to_area)` pairs.
- Negative line capacities.
- Duplicate plant IDs across areas for row-oriented VRE and balancing-unit files.
