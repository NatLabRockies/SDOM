# Zonal Math Formulation

This page documents the zonal SDOM formulation used when:

- `Network = AreaTransportationModelNetwork`

It extends the base formulation in [SDOM Formulation](sdom_math_formulation.md).
It uses the same {ref}`hourly horizon <planning-horizon>` and scalar rows.

| Family | Zonal treatment |
| --- | --- |
| VRE, thermal, storage | Retains the shared {ref}`VRE <planning-vre>`, {ref}`thermal <planning-thermal>`, and {ref}`storage <planning-storage>` equations on each area's owned assets, adding index $a$. Empty fleets contribute zero. Storage wraps within its own area and across the same effective horizon. |
| Hydro, nuclear, other renewables | Retains shared {ref}`fixed injections <planning-fixed-generation>` and {ref}`hydro budgets <planning-hydro-budget>` locally. Each budget uses that area's unscaled profile; budgets are not pooled and activation multipliers are shared. |
| Supply balance and network | Replaces the system balance with one balance per area and hour; adds lossless, bounded signed transfers. |
| Clean-energy target | Retains one constraint over system-wide totals, with no external import term. No per-area target or line-flow term is added. |
| Capacity margin | When enabled, applies the shared capability calculation locally, plus scheduled net inter-area imports. No separate reserve transfer. |
| Cost | Sums shared area investment, operating and curtailment costs, then adds system directional hurdle costs. |
| External trade and legacy planning resiliency | Unsupported: set both trade selectors to `NotModel` and leave `with_resilience_constraints=False`. |

See the {ref}`zonal CSV requirements <zonal-input-inventory>` for area ownership
and the network-specific inputs.

## Sets

- $\mathcal{A}$: areas (`model.A`)
- $\mathcal{L}$: interconnections (`model.L`)
- $\mathcal{H}$: hours (`model.h`)

For each area $a \in \mathcal{A}$:

- $\mathcal{L}_{in}(a)$: lines ending in $a$ (`model.L_in[a]`)
- $\mathcal{L}_{out}(a)$: lines starting in $a$ (`model.L_out[a]`)

## Parameters

- $\overline{F}^{FT}_{l,h}$: capacity in `from -> to` direction (`model.LineCap_FT[l,h]`)
- $\overline{F}^{TF}_{l,h}$: capacity in `to -> from` direction (`model.LineCap_TF[l,h]`)

## Variables

- $f_{l,h} \in \mathbb{R}$: signed line flow (`model.f[l,h]`)

Reporting expressions:

- $f^{FT}_{l,h} = f_{l,h}$ (`model.f_FT[l,h]`)
- $f^{TF}_{l,h} = -f_{l,h}$ (`model.f_TF[l,h]`)

In reports, SDOM clips directional values to non-negative values.

## Network Constraints

(zonal-flow-bounds)=
For each $l\in\mathcal L$ and $h\in\mathcal H$ (one-based hourly keys),
$f_{l,h}$ is signed power in MW. The
{ref}`interface orientation <zonal-interface-orientation>` defines positive
flow as `from_area` to `to_area`; negative flow goes the other way.
The {ref}`FT capacity field <zonal-forward-capacity>` supplies the upper
bound, and the {ref}`TF capacity field <zonal-reverse-capacity>` supplies
the magnitude of the lower bound. Both are looked up at row $h$ and column
`line_id` $l$ in their respective CSVs.

```{math}
:label: zonal-directional-flow-limits
-\overline{F}^{TF}_{l,h} \leq f_{l,h} \leq \overline{F}^{FT}_{l,h}
```

The two inequalities are separate constraints (`model.f_lower[l,h]` and
`model.f_upper[l,h]`); the limits need not be symmetric.

## Per-Area Supply Balance

(zonal-balance)=
For each $a\in\mathcal A$ and $h\in\mathcal H$, SDOM enforces the
lossless balance below. All terms are MW: demand is the
{ref}`area demand column <input-demand>`; charge and discharge sum the
owned storage technologies; generation sums dispatched PV, wind, thermal
and hydro plus the scaled nuclear and other-renewable injections.

```{math}
:label: zonal-supply-balance
\text{Demand}_{a,h} + \text{Charge}_{a,h} - \text{Discharge}_{a,h} - \text{Gen}_{a,h}^{all} - \sum_{l \in \mathcal{L}_{in}(a)} f_{l,h} + \sum_{l \in \mathcal{L}_{out}(a)} f_{l,h} = 0
```

Implemented as `model.area[a].SupplyBalance[h]`.

Sign convention:

- Positive $f_{l,h}$ means flow in `from -> to` direction.
- Net inflow to area $a$ is subtracted from the left-hand side in the implementation.

## Optional Thermal Minimum Dispatch

Under `Thermal = NoRampsMinDispatchFormulation`, apply the
{ref}`shared dispatch floor and capacity-factor qualifications <planning-thermal-floor>`
for each area's owned units $k\in\mathcal K_a$ and every $h\in\mathcal H$.
Add $a$ to the capacity, dispatch and minimum-fraction indices; hourly
fractions come from the {ref}`global plant-keyed profile <input-thermal-floor>`.
No new transfer variables or sinks are introduced: scheduled bounded transfers
can relieve a surplus, while congestion can make the obligations infeasible.
An area without thermal assets has an empty $\mathcal K_a$ and no floor rows.

## Optional Local Capacity Margin

When `Reserves = CapacityMarginFormulation`, apply the same global scalar
$m=$ `capacity_marging_fraction` independently to every area and modeled hour:

$$
\begin{aligned}
&\sum_{k\in\mathcal{K}_a}P^{bal}_{a,k}
+\sum_{j\in\mathcal{J}_a}C^{stor}_{a,jh}\\
&\quad+\sum_{p\in\mathcal{P}_a}\sigma_{a,ph}\bar p^{pv}_{a,p}F^{pv}_{a,p}
+\sum_{w\in\mathcal{W}_a}\zeta_{a,wh}\bar p^{wind}_{a,w}F^{wind}_{a,w}\\
&\quad+G^{hyd}_{a,h}+\alpha^{nuc}\nu_{a,h}+\alpha^{oth}\omega_{a,h}
+N^{net}_{a,h}
\ge(1+m)d_{a,h}.
\end{aligned}
$$

Here $a\in\mathcal{A}$ extends the
[base capability notation and assumptions](sdom_math_formulation.md#optional-hourly-capacity-margin).
Scheduled net imports use the same signed flows as the supply balance:

$$
N^{net}_{a,h}:=
\sum_{l\in\mathcal{L}_{in}(a)}f_{l,h}
-\sum_{l\in\mathcal{L}_{out}(a)}f_{l,h}.
$$

| Symbol | Meaning | Units |
|---|---|---|
| $N^{net}_{a,h}$ | Scheduled inter-area imports minus exports; shorthand, not a new variable | MW |
| $f_{l,h}$ | Existing signed scheduled flow on line $l$ | MW |
| $\mathcal{L}_{in}(a),\mathcal{L}_{out}(a)$ | Lines whose stored destination/origin is area $a$ | Set |

Use the {ref}`same storage capability bounds <planning-capacity-margin>`
with an area index, for each local storage technology and modeled hour.

Each area's `reserves.storage_capacity_contribution[h,j]` is one nonnegative
variable used in the capability inequality and both storage bounds.
It is credited supply capacity, not an upward dispatch award. No baseline
charge/discharge terms, extra activated-output Expression, or defining equality
are needed. Beginning SOC is cyclic; same-hour charging cannot fund capacity.
Baseline mode binaries and all dispatch/SOC constraints remain unchanged.

Scheduled imports support demand and scheduled exports reduce available
capability. Signed flows handle both directions, including reverse flow.
Exports are deducted in the sending area, so exchanges cancel when summing
requirements across areas. The margin still applies to gross customer demand.
The baseline supply balances and directional network limits remain unchanged.

These are **scheduled exchanges, not shared reserves**: activation retains
the baseline flows, with no new flow variable or transfer headroom award.
Subtracting baseline supply balance leaves a local upward-headroom requirement
of $m d_{a,h}$; unused remote capability or line capacity cannot meet it.
A demand-only area can meet an enabled zero margin using scheduled imports,
but cannot meet a positive margin without local upward headroom.
An area without incident lines retains the local-only inequality.
External imports/exports remain unsupported in zonal mode.
No per-area margin file is introduced. Missing or
nonmatching reserve selections default locally to `notModel` and add no equations.

## System-Wide Clean Share Constraint

(zonal-clean-share)=
Apply the {ref}`shared clean-share inequality <planning-clean-share>`
once, summing thermal output and adjusted demand over $a\in\mathcal A$
as well as $h\in\mathcal H$, with thermal and storage sums restricted
to owned assets. Drop the external import term. Internal transfers cancel
system-wide and do not appear on either side. The target is the shared
{ref}`GenMix_Target scalar <input-scalars>`.

## Objective

Zonal objective is the sum of area costs plus directional operating hurdle costs:

$$
\min Z = \sum_{a \in \mathcal{A}} \left(Z^{fixed}_a + Z^{variable}_a
+ Z^{curt,pv}_a + Z^{curt,wind}_a + Z^{curt,hyd}_a\right) + Z^{trans}
$$

The area fixed terms use the same annualized CAPEX and annual FOM as the
Copperplate objective {eq}`planning-system-cost`; variable, curtailment
and hurdle costs cover only the modeled hours, with no short-run scaling.

Each area's [curtailment contributions](sdom_math_formulation.md#curtailment-costs)
use the same global optional solar, wind, and hydro rates in USD/MWh.
Hydro cost applies only to unused unscaled daily/monthly upper-bound budgets.
The period constant is retained; alpha scales hourly hydro bounds only.
Missing/zero rates, absent resources, and inapplicable hydro contribute zero.
Negative rates reward curtailment and remain signed in the objective and reports.

System cost rows are the sum of corresponding area costs, each counted once,
not averages or recomputations from percentages. Area and system summaries
include all three technology rows in modeled-horizon USD; Total cost already
includes them. No variables, constraints, or transmission changes are added.

The transmission-cost hook is reserved for both operating and future expansion
costs:

$$
Z^{trans}=Z^{hurdle}+Z^{expansion},\qquad Z^{expansion}=0.
$$

Transmission expansion remains a zero-cost placeholder; no expansion decisions
or investment charges are implemented yet. Future expansion costs belong in
`network_transmission_cost_rule` alongside, not in place of, operating hurdle costs.

### Directional Hurdle Costs

(zonal-hurdle-costs)=
The optional `hurdle_rateFT` and `hurdle_rateTF` fields are read from the
{ref}`interface row <zonal-interface-orientation>`.

Let $r_l^{FT},r_l^{TF}\geq0$ be directional rates in USD/MWh and
$\mathcal L^+=\{l:r_l^{FT}+r_l^{TF}>0\}$ (`model.L_hurdle`).
For SDOM's fixed hourly periods, $\Delta t=1$ hour:

$$
Z^{hurdle}=\sum_{l\in\mathcal L}\sum_{h\in\mathcal H}
\left(r_l^{FT}\max(f_{l,h},0)+r_l^{TF}\max(-f_{l,h},0)\right)\Delta t.
$$

The optimization uses a linear epigraph, not nonlinear `max` expressions.
For each charged interface/hour, introduce $c_{l,h}\geq0$ in USD
(`model.hurdle_cost[l,h]`) and impose only positive-rate bounds:

$$
c_{l,h}\geq r_l^{FT}f_{l,h}\Delta t\quad(r_l^{FT}>0),\qquad
c_{l,h}\geq-r_l^{TF}f_{l,h}\Delta t\quad(r_l^{TF}>0).
$$

Minimization makes $Z^{hurdle}=\sum_{l\in\mathcal L^+}\sum_h c_{l,h}$
(`model.HurdleCost`) equal to the intended charge. There is one nonnegative
variable per charged interface/hour, one inequality per positive direction/hour,
no new binaries, and no auxiliary variables or constraints on uncharged
interfaces. A zero lower bound handles a free direction. Signed physical flows,
capacity limits, and supply balances are unchanged. Transmission investment,
losses, and configurable period durations remain out of scope.

System cost is the sum of area costs **plus** system hurdle cost; no hurdle
charges are allocated to areas or added again to the collected objective.
