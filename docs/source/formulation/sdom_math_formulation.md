# SDOM Formulation

> **Storage Deployment Optimization Model (SDOM)**: a mixed-integer linear program that co-optimizes
> investment in renewable generation, balancing units, and storage technologies while dispatching
> resources to meet electrical demand at minimum system cost subject to a clean-energy
> target.

For the zonal multi-area formulation (`Network = AreaTransportationModelNetwork`), see [Zonal Math Formulation](zonal_math_formulation.md).

(planning-horizon)=
The default `CopperPlateNetwork` uses one system balance and no
inter-area flows. The {ref}`input selectors <input-selectors>` choose hydro,
thermal, reserves, and external trade variants. The model uses
$\mathcal H=\{1,\dots,N\}$, with $\Delta t=1\ \mathrm{hour}$ and no
representative-period weights or variable step duration. The default
requested horizon is 8,760 hours; a hydro budget rounds the request up
to a full period. Power is expressed in MW, and every hourly power sum
or power-to-energy conversion below includes an implicit factor of
$\Delta t$ when the result is energy. Storage starts each hour from the
previous hour's end state, wrapping from hour 1 to hour $N$.

---

## Sets

| Notation                                | Index | Description                          |
| --------------------------------------- | ----- | ------------------------------------ |
| $\mathcal{P}$                           | $p$   | PV plants                            |
| $\mathcal{W}$                           | $w$   | Wind plants                          |
| $\mathcal{K}$                           | $k$   | Balancing units (dispatchable)       |
| $\mathcal{H}$                           | $h$   | Hours (time steps)                   |
| $\mathcal{B}$                           | $b$   | Hydro budget periods                 |
| $\mathcal{H}_b \subseteq \mathcal{H}$   | $h$   | Hours belonging to budget period $b$ |
| $\mathcal{J}$                           | $j$   | Storage technologies                 |
| $\mathcal{J}^{c} \subseteq \mathcal{J}$ | $j$   | Coupled storage technologies         |

---

## Parameters

### Derived quantities

(planning-crf)=
The **capital recovery factor** annualizes a lump-sum investment over lifetime $l$ at discount rate $r$:

$$
\text{CRF}(l) = \frac{r\,(1+r)^{l}}{(1+r)^{l} - 1}
$$

The result is in inverse years. SDOM evaluates the expression directly:
zero rate or zero lifetime is not supported by this formula. See the
{ref}`scalar rows <input-scalars>`, {ref}`thermal lifetimes <input-thermal>`,
and {ref}`storage lifetimes <input-storage>`.

### System

| Notation | Description                           | Units | Domain         |
| -------- | ------------------------------------- | ----- | -------------- |
| $d_h$    | Electrical demand at hour $h$         | MW    | $\mathbb{R}_+$ |
| $r$      | Discount rate                         | —     | $\mathbb{R}_+$ |
| $\tau$   | Minimum clean-energy generation share | —     | $[0, 1]$       |

### Fixed generation profiles

Exogenous time series scaled by activation parameters $\alpha$.

| Notation       | Description                        | Units | Domain         |
| -------------- | ---------------------------------- | ----- | -------------- |
| $\rho_h$       | Unscaled hydro reference profile   | MW    | $\mathbb{R}_+$ |
| $\nu_h$        | Nuclear generation profile         | MW    | $\mathbb{R}_+$ |
| $\omega_h$     | Other renewable generation profile | MW    | $\mathbb{R}_+$ |
| $\alpha^{nuc}$ | Nuclear profile multiplier          | —     | $\mathbb{R}_+$ |
| $\alpha^{hyd}$ | Hydro profile/bound multiplier      | —     | $\mathbb{R}_+$ |
| $\alpha^{oth}$ | Other renewables profile multiplier | —     | $\mathbb{R}_+$ |

These are dimensionless numeric multipliers, commonly set to zero or one,
not binary decision variables. See the {ref}`input scalar table <input-scalars>`.

### Renewable investment

| Notation             | Description                                     | Units    | Domain         |
| -------------------- | ----------------------------------------------- | -------- | -------------- |
| $\sigma_{ph}$        | Solar capacity factor for plant $p$ at hour $h$ | —        | $[0, 1]$       |
| $\zeta_{wh}$         | Wind capacity factor for plant $w$ at hour $h$  | —        | $[0, 1]$       |
| $\bar{p}^{pv}_p$     | Max allowed PV capacity for plant $p$           | MW       | $\mathbb{R}_+$ |
| $\bar{p}^{wind}_w$   | Max allowed wind capacity for plant $w$         | MW       | $\mathbb{R}_+$ |
| $\kappa^{pv}_p$      | PV CAPEX                                        | \$/MW    | $\mathbb{R}_+$ |
| $\kappa^{wind}_w$    | Wind CAPEX                                      | \$/MW    | $\mathbb{R}_+$ |
| $\kappa^{tc,pv}_p$   | PV transmission capital cost                    | \$/MW    | $\mathbb{R}_+$ |
| $\kappa^{tc,wind}_w$ | Wind transmission capital cost                  | \$/MW    | $\mathbb{R}_+$ |
| $\phi^{pv}_p$        | PV fixed O\&M                                   | \$/MW-yr | $\mathbb{R}_+$ |
| $\phi^{wind}_w$      | Wind fixed O\&M                                 | \$/MW-yr | $\mathbb{R}_+$ |
| $l^{vre}$            | VRE lifetime (shared across all PV and wind)    | yr       | $\mathbb{R}_{>0}$ |

### Balancing units

| Notation                | Description                                        | Units    | Domain         |
| ----------------------- | -------------------------------------------------- | -------- | -------------- |
| $\underline{p}^{bal}_k$ | Min balancing capacity                             | MW       | $\mathbb{R}_+$ |
| $\bar{p}^{bal}_k$       | Max allowed balancing capacity                     | MW       | $\mathbb{R}_+$ |
| $\kappa^{bal}_k$        | Balancing unit CAPEX                               | \$/MW    | $\mathbb{R}_+$ |
| $\gamma_k$              | Marginal fuel cost (fuel price $\times$ heat rate) | \$/MWh   | $\mathbb{R}_+$ |
| $\phi^{bal}_k$          | Balancing fixed O\&M                               | \$/MW-yr | $\mathbb{R}_+$ |
| $\psi^{bal}_k$          | Balancing variable O\&M                            | \$/MWh   | $\mathbb{R}_+$ |
| $l^{bal}_k$             | Balancing unit lifetime                            | yr       | $\mathbb{R}_{>0}$ |

### Hydro

| Notation                | Description                                     | Units | Domain         |
| ----------------------- | ----------------------------------------------- | ----- | -------------- |
| $\underline{g}^{hyd}_h$ | Hourly hydro lower bound                        | MW    | $\mathbb{R}_+$ |
| $\overline{g}^{hyd}_h$  | Hourly hydro upper bound                        | MW    | $\mathbb{R}_+$ |
| $\epsilon_b$            | Energy budget for period $b$ (from time series) | MWh   | $\mathbb{R}_+$ |

### Trade

| Notation        | Description                     | Units  | Domain         |
| --------------- | ------------------------------- | ------ | -------------- |
| $\bar{\iota}_h$ | Max import capacity at hour $h$ | MW     | $\mathbb{R}_+$ |
| $\bar{\xi}_h$   | Max export capacity at hour $h$ | MW     | $\mathbb{R}_+$ |
| $c^{imp}_h$     | Import price at hour $h$        | \$/MWh | $\mathbb{R}$ |
| $c^{exp}_h$     | Export price at hour $h$        | \$/MWh | $\mathbb{R}$ |

### Storage

| Notation               | Description                                       | Units    | Domain         |
| ---------------------- | ------------------------------------------------- | -------- | -------------- |
| $\kappa^{P}_j$         | CAPEX power                                       | \$/MW    | $\mathbb{R}_+$ |
| $\kappa^{E}_j$         | CAPEX energy                                      | \$/MWh   | $\mathbb{R}_+$ |
| $\eta_j$               | Roundtrip efficiency (charge $\times$ discharge)  | —        | $(0, 1]$       |
| $\underline{\delta}_j$ | Min duration                                      | hr       | $\mathbb{R}_+$ |
| $\overline{\delta}_j$  | Max duration                                      | hr       | $\mathbb{R}_+$ |
| $\bar{p}^{stor}_j$     | Max installable power capacity                    | MW       | $\mathbb{R}_+$ |
| $\alpha_j$             | Cost ratio: fraction of power cost on charge side | —        | $[0, 1]$       |
| $\phi^{stor}_j$        | Fixed O\&M                                        | \$/MW-yr | $\mathbb{R}_+$ |
| $\psi^{stor}_j$        | Variable O\&M (applied to discharge only)         | \$/MWh   | $\mathbb{R}_+$ |
| $l^{stor}_j$           | Lifetime                                          | yr       | $\mathbb{R}_{>0}$ |
| $\kappa^{cyc}_j$       | Max lifetime cycles                               | —        | $\mathbb{R}_+$ |

> **Coupled vs decoupled storage.**
> A **coupled** technology (e.g. Li-Ion battery, pumped hydro) uses shared equipment for
> charge and discharge, so the power ratings are forced equal: $P^{ch}_j = P^{dis}_j$.
> A **decoupled** technology (e.g. CAES, hydrogen) has separate input and output equipment,
> so $P^{ch}_j$ and $P^{dis}_j$ can be independently sized.
>
> The cost ratio $\alpha_j$ distributes power-related costs (CAPEX, FOM) between the charge
> side (fraction $\alpha_j$) and the discharge side (fraction $1 - \alpha_j$). For coupled
> storage where $P^{ch}_j = P^{dis}_j$, the split is immaterial.

---

## Variables

### Renewable (investment and dispatch)

| Variable     | Description                            | Units | Domain         |
| ------------ | -------------------------------------- | ----- | -------------- |
| $F^{pv}_p$   | Fraction of max PV capacity to build   | —     | $[0, 1]$       |
| $F^{wind}_w$ | Fraction of max wind capacity to build | —     | $[0, 1]$       |
| $G^{pv}_h$   | Aggregate PV generation                | MW    | $\mathbb{R}_+$ |
| $G^{wind}_h$ | Aggregate wind generation              | MW    | $\mathbb{R}_+$ |
| $C^{pv}_h$   | PV curtailment                         | MW    | $\mathbb{R}_+$ |
| $C^{wind}_h$ | Wind curtailment                       | MW    | $\mathbb{R}_+$ |

### Balancing units (investment and dispatch)

| Variable       | Description                  | Units | Domain         |
| -------------- | ---------------------------- | ----- | -------------- |
| $P^{bal}_k$    | Installed balancing capacity | MW    | $\mathbb{R}_+$ |
| $G^{bal}_{kh}$ | Balancing unit generation    | MW    | $\mathbb{R}_+$ |

### Storage (investment and operations)

Both charge and discharge power capacity variables exist for **all** storage technologies.

| Variable       | Description                        | Units | Domain         |
| -------------- | ---------------------------------- | ----- | -------------- |
| $P^{dis}_j$    | Installed discharge power capacity | MW    | $\mathbb{R}_+$ |
| $P^{ch}_j$     | Installed charge power capacity    | MW    | $\mathbb{R}_+$ |
| $E_j$          | Installed energy capacity          | MWh   | $\mathbb{R}_+$ |
| $D^{ch}_{jh}$  | Charge power                       | MW    | $\mathbb{R}_+$ |
| $D^{dis}_{jh}$ | Discharge power                    | MW    | $\mathbb{R}_+$ |
| $S_{jh}$       | State of charge                    | MWh   | $\mathbb{R}_+$ |
| $U_{jh}$       | Charge indicator ($1$ = charging)  | —     | $\{0, 1\}$     |

### Hydro

| Variable    | Description                   | Units | Domain         |
| ----------- | ----------------------------- | ----- | -------------- |
| $G^{hyd}_h$ | Dispatchable hydro generation | MW    | $\mathbb{R}_+$ |

### Trade

| Variable | Description                                     | Units | Domain         |
| -------- | ----------------------------------------------- | ----- | -------------- |
| $M_h$    | Imports                                         | MW    | $\mathbb{R}_+$ |
| $X_h$    | Exports                                         | MW    | $\mathbb{R}_+$ |
| $V_h$    | Net-load sign indicator ($1$ if net load $> 0$) | —     | $\{0, 1\}$     |

---

## Objective Function

The cost coefficients below use USD/MW, USD/MWh, and USD/MW/year.
CSV CAPEX and fixed O&M in USD/kW, USD/kWh, and USD/kW/year are multiplied
by 1000 before use; VRE `trans_cap_cost` is already USD/MW and is not
multiplied by 1000. The [input tables](../data_inputs/inputs.md) specify the CSV units.

Fixed terms are annualized CAPEX plus one year of FOM. Variable,
trade, and curtailment terms are USD over the actual modeled hours;
the model does not scale these terms up, or fixed costs down, on shorter
runs. Interpret the sum as annual cost only for a full-year horizon.

```{math}
:label: planning-system-cost
\min \; Z \;=\; Z^{pv} + Z^{wind} + Z^{bal} + Z^{stor} + Z^{trade}
+ Z^{curt,pv} + Z^{curt,wind} + Z^{curt,hyd}
```

### Curtailment costs

The {ref}`optional scalar rates <input-curtailment-rates>`
$c^{solar}$ (`SolarCurtailmentCost`), $c^{wind}$
(`WindCurtailmentCost`), and $c^{hydro}$ (`HydroCurtailmentCost`) are global,
finite, signed USD/MWh inputs, independently defaulting to zero.

```{math}
:label: planning-vre-curtailment-cost
Z^{curt,pv}=c^{solar}\sum_{h\in\mathcal H}C^{pv}_h,\qquad
Z^{curt,wind}=c^{wind}\sum_{h\in\mathcal H}C^{wind}_h.
```

Only for `DailyBudgetUpperBoundFormulation` and
`MonthlyBudgetUpperBoundFormulation`,

```{math}
:label: planning-hydro-curtailment-cost
Z^{curt,hyd}=c^{hydro}\sum_{b\in\mathcal B}
\left(B_b-\sum_{h\in\mathcal H_b}G^{hyd}_h\right),\qquad
B_b=\sum_{h\in\mathcal H_b}\rho_h.
```

Run-of-river and daily/monthly equality-budget hydro contribute zero hydro
curtailment cost regardless of the rate. Missing/zero rates omit the corresponding
decision-dependent term; empty resource fleets contribute zero. A positive
upper-bound hydro budget is still available energy even with zero dispatch
capability. Negative rates reward curtailment and may materially alter
investment and dispatch.

These are linear expressions using existing variables, not new constraints
or reservoir physics. Hydro uses unused period-budget energy, not hourly
positive profile-minus-dispatch differences or physical spill. Keep the constant
$c^{hydro}\sum_b B_b$: replacing it with only negative dispatch cost would
change the objective value. The budget profile is unscaled; `AlphaLargHy`
affects hourly bounds, not the budget or an additional scaling of dispatch.
Periods remain complete 24-hour daily or fixed 730-hour monthly intervals,
with the existing upward horizon rounding and no carryover.

One-hour MW sums represent MWh. Rates multiply MWh directly, with no kW
conversion or extra annualization. Contributions are USD over the effective
modeled horizon, even when fixed investment terms are annualized.
OutputSummary reports these same authoritative expressions:

| Metric | Technology | Unit |
| --- | --- | --- |
| `Total Solar curtailment cost` | `Solar PV` | `$US` |
| `Total Wind curtailment cost` | `Wind` | `$US` |
| `Total Hydro curtailment cost` | `Hydro` | `$US` |

`Total cost` includes them exactly once. Costs preserve signs and explicit zeros.
Existing [energy/percentage reporting](#hydro-curtailment-reporting) and its
feasibility checks remain distinct: reporting tolerances never modify the
mathematical objective or clip its signed contributions.

### PV cost

(planning-vre-cost)=
Both VRE cost equations take coefficients from the {ref}`site tables <input-vre>`.

Annualized CAPEX (including transmission) and FOM. VRE shares a single lifetime $l^{vre}$:

$$
Z^{pv} = \sum_{p \in \mathcal{P}} \Bigl[
  \bigl(\text{CRF}(l^{vre}) \cdot (\kappa^{pv}_p + \kappa^{tc,pv}_p) + \phi^{pv}_p\bigr)
  \;\bar{p}^{pv}_p \; F^{pv}_p
\Bigr]
$$

| Symbol             | Type      | Description                          |
| ------------------ | --------- | ------------------------------------ |
| $\mathcal{P}$      | Set       | PV plants                            |
| $p$                | Index     | PV plant                             |
| $l^{vre}$          | Parameter | VRE lifetime (yr)                    |
| $\kappa^{pv}_p$    | Parameter | PV CAPEX (\$/MW)                     |
| $\kappa^{tc,pv}_p$ | Parameter | PV transmission capital cost (\$/MW) |
| $\phi^{pv}_p$      | Parameter | PV fixed O\&M (\$/MW-yr)             |
| $\bar{p}^{pv}_p$   | Parameter | Max allowed PV capacity (MW)         |
| $F^{pv}_p$         | Variable  | Fraction of max PV capacity to build |

### Wind cost

$$
Z^{wind} = \sum_{w \in \mathcal{W}} \Bigl[
  \bigl(\text{CRF}(l^{vre}) \cdot (\kappa^{wind}_w + \kappa^{tc,wind}_w) + \phi^{wind}_w\bigr)
  \;\bar{p}^{wind}_w \; F^{wind}_w
\Bigr]
$$

| Symbol               | Type      | Description                            |
| -------------------- | --------- | -------------------------------------- |
| $\mathcal{W}$        | Set       | Wind plants                            |
| $w$                  | Index     | Wind plant                             |
| $l^{vre}$            | Parameter | VRE lifetime (yr)                      |
| $\kappa^{wind}_w$    | Parameter | Wind CAPEX (\$/MW)                     |
| $\kappa^{tc,wind}_w$ | Parameter | Wind transmission capital cost (\$/MW) |
| $\phi^{wind}_w$      | Parameter | Wind fixed O\&M (\$/MW-yr)             |
| $\bar{p}^{wind}_w$   | Parameter | Max allowed wind capacity (MW)         |
| $F^{wind}_w$         | Variable  | Fraction of max wind capacity to build |

### Balancing unit cost

(planning-thermal-cost)=
The {ref}`thermal plant rows <input-thermal>` supply lifetime, CAPEX,
FOM, VOM, heat rate, and fuel price. Hourly dispatch in MW is multiplied
by the one-hour interval for the USD/MWh terms.

Per-unit CRF based on individual lifetimes. Marginal cost includes fuel and VOM:

$$
Z^{bal} = \sum_{k \in \mathcal{K}} \Bigl[
  \bigl(\text{CRF}(l^{bal}_k) \cdot \kappa^{bal}_k + \phi^{bal}_k\bigr)
  \; P^{bal}_k
  \;+\; \sum_{h \in \mathcal{H}} \bigl(\gamma_k + \psi^{bal}_k\bigr) \; G^{bal}_{kh}
\Bigr]
$$

| Symbol           | Type      | Description                       |
| ---------------- | --------- | --------------------------------- |
| $\mathcal{K}$    | Set       | Balancing units (dispatchable)    |
| $k$              | Index     | Balancing unit                    |
| $\mathcal{H}$    | Set       | Hours (time steps)                |
| $h$              | Index     | Hour                              |
| $l^{bal}_k$      | Parameter | Balancing unit lifetime (yr)      |
| $\kappa^{bal}_k$ | Parameter | Balancing unit CAPEX (\$/MW)      |
| $\phi^{bal}_k$   | Parameter | Balancing fixed O\&M (\$/MW-yr)   |
| $\gamma_k$       | Parameter | Marginal fuel cost (\$/MWh)       |
| $\psi^{bal}_k$   | Parameter | Balancing variable O\&M (\$/MWh)  |
| $P^{bal}_k$      | Variable  | Installed balancing capacity (MW) |
| $G^{bal}_{kh}$   | Variable  | Balancing unit generation (MW)    |

### Storage cost

(planning-storage-cost)=
See the {ref}`storage property rows <input-storage>` for the cost
coefficients and lifetime. The annualization factor applies to both
power and energy CAPEX, not to FOM or discharge VOM.

The cost ratio $\alpha_j$ distributes power CAPEX and FOM between the charge side (fraction
$\alpha_j$) and the discharge side (fraction $1 - \alpha_j$). This applies uniformly to all
storage technologies:

$$
Z^{stor} = \sum_{j \in \mathcal{J}} \Bigl[
  \text{CRF}(l^{stor}_j) \Bigl(
    \kappa^{P}_j \bigl(\alpha_j \; P^{ch}_j + (1 - \alpha_j) \; P^{dis}_j\bigr)
    \;+\; \kappa^{E}_j \; E_j
  \Bigr)
  \;+\; \phi^{stor}_j \bigl(\alpha_j \; P^{ch}_j + (1 - \alpha_j) \; P^{dis}_j\bigr)
  \;+\; \sum_{h \in \mathcal{H}} \psi^{stor}_j \; D^{dis}_{jh}
\Bigr]
$$

> VOM is charged on **discharge only**.

| Symbol          | Type      | Description                                       |
| --------------- | --------- | ------------------------------------------------- |
| $\mathcal{J}$   | Set       | Storage technologies                              |
| $j$             | Index     | Storage technology                                |
| $\mathcal{H}$   | Set       | Hours (time steps)                                |
| $h$             | Index     | Hour                                              |
| $l^{stor}_j$    | Parameter | Storage lifetime (yr)                             |
| $\kappa^{P}_j$  | Parameter | CAPEX power (\$/MW)                               |
| $\kappa^{E}_j$  | Parameter | CAPEX energy (\$/MWh)                             |
| $\alpha_j$      | Parameter | Cost ratio: fraction of power cost on charge side |
| $\phi^{stor}_j$ | Parameter | Storage fixed O\&M (\$/MW-yr)                     |
| $\psi^{stor}_j$ | Parameter | Storage variable O\&M (\$/MWh)                    |
| $P^{ch}_j$      | Variable  | Installed charge power capacity (MW)              |
| $P^{dis}_j$     | Variable  | Installed discharge power capacity (MW)           |
| $E_j$           | Variable  | Installed energy capacity (MWh)                   |
| $D^{dis}_{jh}$  | Variable  | Discharge power (MW)                              |

### Trade cost

(planning-trade-cost)=
Import cost minus export revenue, using the {ref}`hourly price tables <input-trade>`.
A disabled direction contributes zero. Prices are not annualized.

$$
Z^{trade} = \sum_{h \in \mathcal{H}} \bigl(
  c^{imp}_h \; M_h \;-\; c^{exp}_h \; X_h
\bigr)
$$

| Symbol        | Type      | Description                       |
| ------------- | --------- | --------------------------------- |
| $\mathcal{H}$ | Set       | Hours (time steps)                |
| $h$           | Index     | Hour                              |
| $c^{imp}_h$   | Parameter | Import price at hour $h$ (\$/MWh) |
| $c^{exp}_h$   | Parameter | Export price at hour $h$ (\$/MWh) |
| $M_h$         | Variable  | Imports (MW)                      |
| $X_h$         | Variable  | Exports (MW)                      |

---

## Constraints

### Fixed generation injections

(planning-fixed-generation)=
See the {ref}`fixed generation profiles <input-fixed-generation>`,
{ref}`hydro profile <input-hydro>`, and {ref}`multipliers <input-scalars>`.

`RunOfRiverFormulation` fixes hydro dispatch, rather than imposing an energy budget:

$$
\forall h\in\mathcal H:\qquad G^{hyd}_h=\alpha^{hyd}\rho_h.
$$

Fixed nuclear and other-renewable injections enter supply balance as
$\alpha^{nuc}\nu_h$ and $\alpha^{oth}\omega_h$, respectively. These terms
have units of MW and are not new investment or dispatch variables.
Their CSV profiles cannot be curtailed by the VRE curtailment variables.
For dispatchable budget hydro, use the [hourly bounds](#hourly-bounds) and
[selected energy-budget relation](#hydro-budget-constraints) instead.

### System constraints

#### Energy supply balance

(planning-balance)=
Use the {ref}`gross demand profile <input-demand>`. A disabled trade
direction is omitted from the balance.

```{math}
:label: copperplate-supply-balance
\forall\, h \in \mathcal{H}: \quad
\underbrace{
  G^{pv}_h
  + G^{wind}_h
  + \sum_{k \in \mathcal{K}} G^{bal}_{kh}
  + G^{hyd}_h
  + \alpha^{nuc} \nu_h + \alpha^{oth} \omega_h
  + \sum_{j \in \mathcal{J}} D^{dis}_{jh}
  + M_h
}_{\text{supply}}
\;=\;
\underbrace{
  d_h
  + \sum_{j \in \mathcal{J}} D^{ch}_{jh}
  + X_h
}_{\text{demand + charging + exports}}
```

> Curtailment does not appear in the energy balance. It is handled per-technology by the
> VRE balance constraints below.

#### Carbon-free generation target

(planning-clean-share)=
The {ref}`GenMix_Target scalar <input-scalars>` supplies $\tau$. This is a
single energy inequality over the entire effective horizon, not an hourly
or annualized percentage. Exports are not added to its denominator.

Total balancing-unit generation plus imports must not exceed $(1 - \tau)$ of adjusted demand (demand plus
net storage loading). This ensures that both thermal generation and imported electricity count against the clean-energy target:

$$
\sum_{k \in \mathcal{K}} \sum_{h \in \mathcal{H}} G^{bal}_{kh} + \sum_{h \in \mathcal{H}} M_h
\;\leq\;
(1 - \tau) \sum_{h \in \mathcal{H}} \Bigl(
  d_h + \sum_{j \in \mathcal{J}} D^{ch}_{jh} - \sum_{j \in \mathcal{J}} D^{dis}_{jh}
\Bigr)
$$

> **Note:** Imports are treated as non-clean energy in this constraint. If imports are not
> modeled (i.e., the Imports formulation is set to "NotModel"), only thermal generation
> is constrained.

**Symbols used in system constraints:**

| Symbol         | Type      | Description                             |
| -------------- | --------- | --------------------------------------- |
| $\mathcal{H}$  | Set       | Hours (time steps)                      |
| $\mathcal{K}$  | Set       | Balancing units (dispatchable)          |
| $\mathcal{J}$  | Set       | Storage technologies                    |
| $h$            | Index     | Hour                                    |
| $k$            | Index     | Balancing unit                          |
| $j$            | Index     | Storage technology                      |
| $d_h$          | Parameter | Electrical demand at hour $h$ (MW)      |
| $\alpha^{nuc}$ | Parameter | Nuclear activation scalar               |
| $\alpha^{oth}$ | Parameter | Other renewables activation scalar      |
| $\nu_h$        | Parameter | Nuclear generation profile (MW)         |
| $\omega_h$     | Parameter | Other renewable generation profile (MW) |
| $\tau$         | Parameter | Minimum clean-energy generation share   |
| $G^{pv}_h$     | Variable  | Aggregate PV generation (MW)            |
| $G^{wind}_h$   | Variable  | Aggregate wind generation (MW)          |
| $G^{bal}_{kh}$ | Variable  | Balancing unit generation (MW)          |
| $G^{hyd}_h$    | Variable  | Dispatchable hydro generation (MW)      |
| $D^{ch}_{jh}$  | Variable  | Charge power (MW)                       |
| $D^{dis}_{jh}$ | Variable  | Discharge power (MW)                    |
| $M_h$          | Variable  | Imports (MW)                            |
| $X_h$          | Variable  | Exports (MW)                            |

### Optional hourly capacity margin

(planning-capacity-margin)=
Select `Reserves,CapacityMarginFormulation` in `formulations.csv` to enable
this deterministic one-hour capability proxy. Otherwise reserves default to
`notModel` and add no variables or constraints. The optional global scalar
`capacity_marging_fraction` is $m$, a dimensionless nonnegative fraction
(default zero); see the {ref}`capacity-margin input <input-capacity-margin>`.

| Symbol | Meaning | Units |
|---|---|---|
| $h\in\mathcal{H}$, $h^{-}$ | Modeled hour and cyclic predecessor | Index |
| $k\in\mathcal{K},j\in\mathcal{J},p\in\mathcal{P},w\in\mathcal{W}$ | Existing balancing, storage, PV, wind indices | Index |
| $m$ | Global `capacity_marging_fraction` | Dimensionless |
| $C^{stor}_{jh}$ | Nonnegative credited storage supply capacity | MW |
| $T^{adequacy}$ | Fixed `adequacy_duration_hours = 1` | Hours |
| $S_{j,h^{-}}$ | Beginning energy from predecessor end-SOC | MWh |
| $\eta_j$ | Existing roundtrip efficiency; discharge efficiency $\sqrt{\eta_j}$ | Dimensionless |

`reserves.storage_capacity_contribution[h,j]` represents deliverable storage
capacity, like installed thermal capacity but additionally limited by hourly
energy availability. It is not scheduled discharge or an upward reserve award.

At **every** modeled hour, including non-peak low-VRE hours, require

```{math}
:label: planning-capability-requirement
\begin{aligned}
&\sum_{k\in\mathcal{K}}P^{bal}_k+\sum_{j\in\mathcal{J}}C^{stor}_{jh}\\
&\quad+\sum_{p\in\mathcal{P}}\sigma_{ph}\bar p^{pv}_pF^{pv}_p
+\sum_{w\in\mathcal{W}}\zeta_{wh}\bar p^{wind}_wF^{wind}_w\\
&\quad+G^{hyd}_h+\alpha^{nuc}\nu_h+\alpha^{oth}\omega_h
\ge(1+m)d_h.
\end{aligned}
```

Bound each credited storage contribution by installed discharge power and
beginning-of-hour energy:

$$
0\le C^{stor}_{jh}\le P^{dis}_j,\qquad
T^{adequacy}C^{stor}_{jh}\le\sqrt{\eta_j}S_{j,h^{-}},\qquad T^{adequacy}=1.
$$

There is one continuous contribution variable per storage technology and hour.
No upward-award variable, activated-output Expression, defining equality,
binary, big-M, reserve cost, or shortfall slack is added. All constraints are linear.
Insufficient capability makes the model infeasible. A zero enabled margin
still installs all constraints; it is not the disabled formulation.

Balancing units contribute installed MW under full deterministic availability,
not installed MW plus dispatch. VRE contributes contemporaneous available output,
not availability plus dispatch. Hydro contributes only scheduled generation,
under its unchanged scaling, hourly bounds, and energy budgets. Nuclear and other
renewables contribute existing scaled injections once; $d_h$ remains **gross**
customer demand. External imports do not contribute to this copperplate
capability check. Zonal models additionally credit scheduled net inter-area
inflow; see the [zonal capability equation](zonal_math_formulation.md#optional-local-capacity-margin).
Missing optional assets contribute zero.

The contribution is independent of scheduled charge/discharge and the baseline
mode binary. Those dispatch constraints and the SOC balance remain unchanged.
Do not add charging to gross demand, credit charge interruption separately,
or subtract baseline discharge again. Same-hour charging cannot fund the
contribution: use predecessor end-SOC, including final-hour SOC for the cyclic
first hour, not installed energy capacity.

For 100 MW discharge power, unit efficiency, and the one-hour duration:

| Beginning SOC | Maximum credited capacity $C^{stor}_{jh}$ |
|---|---:|
| 0 MWh | 0 MW |
| 20 MWh | 20 MW |
| 100 MWh | 100 MW |
| 200 MWh | 100 MW |

These limits apply whether baseline storage is charging, idle, or discharging.
The credited contribution need not exceed baseline net discharge: it is a
credited contribution within this physical envelope, not an upward-only dispatch
instruction. For feasible baseline operation and the fixed one-hour duration,
this preserves the previous planning feasibility: a contribution below
baseline net discharge can always be increased to baseline net discharge
within both bounds, which only helps the margin inequality. No minimum,
maximum, or binary selection is needed in the optimization equations.

This proxy is neither probabilistic adequacy nor synchronized operating
reserves and does not prove repeated activation or recovery feasibility.
Duration remains fixed at one hour, not a user option.

### VRE balance constraints

(planning-vre)=
The {ref}`capacity-factor and site tables <input-vre>` join on `sc_gid`;
the modeled fleet contains only retained sites. Availability is computed
before curtailment, in MW, at each modeled hour.

Generation plus curtailment equals total available resource. Per-technology equality:

#### VRE installed-capacity bounds

For each PV site $p$ and wind site $w$, installed MW are the site's maximum
`capacity` multiplied by its build fraction:

$$
\underline p^{pv}_p\le\bar p^{pv}_pF^{pv}_p\le\bar p^{pv}_p,
\qquad
\underline p^{wind}_w\le\bar p^{wind}_wF^{wind}_w\le\bar p^{wind}_w.
$$

Here $\underline p$ is optional `MinCapacity`, defaulting to zero, and
$0\le F\le1$. For positive maximum capacity, the implementation sets
$F\ge\underline p/\bar p$. A zero-capacity site must have zero minimum
capacity and requires no division. These are installed-capacity bounds,
not minimum hourly generation obligations.

#### PV balance

```{math}
:label: planning-pv-availability
\forall\, h \in \mathcal{H}: \qquad
G^{pv}_h + C^{pv}_h \;=\; \sum_{p \in \mathcal{P}} \sigma_{ph} \;\bar{p}^{pv}_p \; F^{pv}_p
```

#### Wind balance

```{math}
:label: planning-wind-availability
\forall\, h \in \mathcal{H}: \qquad
G^{wind}_h + C^{wind}_h \;=\; \sum_{w \in \mathcal{W}} \zeta_{wh} \;\bar{p}^{wind}_w \; F^{wind}_w
```

**Symbols used in VRE balance constraints:**

| Symbol             | Type      | Description                                     |
| ------------------ | --------- | ----------------------------------------------- |
| $\mathcal{H}$      | Set       | Hours (time steps)                              |
| $\mathcal{P}$      | Set       | PV plants                                       |
| $\mathcal{W}$      | Set       | Wind plants                                     |
| $h$                | Index     | Hour                                            |
| $p$                | Index     | PV plant                                        |
| $w$                | Index     | Wind plant                                      |
| $\sigma_{ph}$      | Parameter | Solar capacity factor for plant $p$ at hour $h$ |
| $\bar{p}^{pv}_p$   | Parameter | Max allowed PV capacity (MW)                    |
| $\zeta_{wh}$       | Parameter | Wind capacity factor for plant $w$ at hour $h$  |
| $\bar{p}^{wind}_w$ | Parameter | Max allowed wind capacity (MW)                  |
| $G^{pv}_h$         | Variable  | Aggregate PV generation (MW)                    |
| $C^{pv}_h$         | Variable  | PV curtailment (MW)                             |
| $F^{pv}_p$         | Variable  | Fraction of max PV capacity to build            |
| $G^{wind}_h$       | Variable  | Aggregate wind generation (MW)                  |
| $C^{wind}_h$       | Variable  | Wind curtailment (MW)                           |
| $F^{wind}_w$       | Variable  | Fraction of max wind capacity to build          |

### Balancing unit constraints

(planning-thermal)=
The {ref}`plant capacity rows <input-thermal>` apply in both Thermal
modes. The default `NoRampsDispatchFormulation` has no hourly lower
dispatch bound beyond nonnegativity; neither mode has ramp constraints
or unit commitment. `NoRampsMinDispatchFormulation` adds the
{ref}`profile-driven floor <planning-thermal-floor>`.

#### Dispatch limit

```{math}
:label: planning-thermal-dispatch-limit
\forall\, k \in \mathcal{K} \;\; \forall\, h \in \mathcal{H}: \qquad
G^{bal}_{kh} \;\leq\; P^{bal}_k
```

#### Capacity bounds

$$
\forall\, k \in \mathcal{K}: \qquad
\underline{p}^{bal}_k \;\leq\; P^{bal}_k \;\leq\; \bar{p}^{bal}_k
$$

#### Hourly minimum dispatch

(planning-thermal-floor)=
See the {ref}`plant-hour fractions <input-thermal-floor>` for keys,
coverage, and validation.

Only `Thermal = NoRampsMinDispatchFormulation` adds:

$$
\forall\, k \in \mathcal{K} \;\; \forall\, h \in \mathcal{H}: \qquad
G^{bal}_{kh} \geq q^{bal}_{kh}P^{bal}_k,\qquad q^{bal}_{kh}\in[0,1].
$$

Here $q^{bal}_{kh}$ is the dimensionless hourly input
`thermal.min_dispatch_fraction[h,k]`; $P^{bal}_k$ is total optimized installed
MW, including candidate expansion. The existing upper bounds, costs, and
capacity-margin equations are unchanged. Constant input coefficients keep the
floor linear. Zero coefficients create no additional inequality; no commitment,
ramping, startup-cost, or availability modeling is introduced.

```{note}
**Capacity-factor interpretation.** For a **feasible** solution and $P^{bal}_k>0$,
define the modeled-horizon
capacity-factor diagnostic (not a new variable or export):

$$
CF^{bal}_k :=
\frac{\sum_{h\in\mathcal H}G^{bal}_{kh}}{|\mathcal H|P^{bal}_k}
\geq \frac{1}{|\mathcal H|}\sum_{h\in\mathcal H}q^{bal}_{kh}.
$$

One-hour MW-to-MWh factors cancel. Choosing the mean profile at least a
modeler-selected target $CF^{bal,req}_k$ guarantees that bound only if the
plant is installed and the model is feasible. It does not mandate investment,
guarantee revenue, or imply an unmodeled annual factor. Recompute the mean for
truncated or budget-adjusted horizons. For example, `[0.40,0.30,0.50,0.60]`
on an installed 200 MW plant requires `[80,60,100,120]` MW, at least 360 MWh,
and $CF^{bal}_k\geq0.45$. Actual output may exceed the floors.
These capacity-factor symbols explain the guarantee; they are not additional
constraint parameters, model variables, or inputs.
```

**Symbols used in balancing unit constraints:**

| Symbol                  | Type      | Description                         |
| ----------------------- | --------- | ----------------------------------- |
| $\mathcal{K}$           | Set       | Balancing units (dispatchable)      |
| $\mathcal{H}$           | Set       | Hours (time steps)                  |
| $k$                     | Index     | Balancing unit                      |
| $h$                     | Index     | Hour                                |
| $\underline{p}^{bal}_k$ | Parameter | Min balancing capacity (MW)         |
| $\bar{p}^{bal}_k$       | Parameter | Max allowed balancing capacity (MW) |
| $P^{bal}_k$             | Variable  | Installed balancing capacity (MW)   |
| $G^{bal}_{kh}$          | Variable  | Balancing unit generation (MW)      |
| $q^{bal}_{kh}$          | Parameter | Hourly minimum-dispatch fraction in $[0,1]$ |

### Storage constraints

(planning-storage)=
See the {ref}`storage property matrix <input-storage>` for the storage
set, coupled flag, and all coefficients below.

#### Coupled power equality

For coupled technologies, charge and discharge power capacity must be equal:

$$
\forall\, j \in \mathcal{J}^{c}: \qquad
P^{ch}_j \;=\; P^{dis}_j
$$

#### Power capacity bounds

$$
\forall\, j \in \mathcal{J}: \qquad
P^{ch}_j \;\leq\; \bar{p}^{stor}_j \;, \quad
P^{dis}_j \;\leq\; \bar{p}^{stor}_j
$$

#### Charge and discharge hourly limits

$$
\forall\, j \in \mathcal{J} \;\; \forall\, h \in \mathcal{H}: \qquad
D^{ch}_{jh} \;\leq\; P^{ch}_j \;, \quad
D^{dis}_{jh} \;\leq\; P^{dis}_j
$$

#### Charge or discharge only

A storage unit cannot simultaneously charge and discharge. Enforced with binary indicator
$U_{jh}$ using $\bar{p}^{stor}_j$ as a tight big-$\mathcal{M}$:

$$
\forall\, j \in \mathcal{J} \;\; \forall\, h \in \mathcal{H}: \qquad
D^{ch}_{jh} \;\leq\; \bar{p}^{stor}_j \;\cdot\; U_{jh}
$$

$$
\forall\, j \in \mathcal{J} \;\; \forall\, h \in \mathcal{H}: \qquad
D^{dis}_{jh} \;\leq\; \bar{p}^{stor}_j \;\cdot\; (1 - U_{jh})
$$

#### State-of-charge balance

The state is end-of-hour MWh. The beginning state at hour 1 is the
optimized end state of the final **effective** hour, not a fixed or
user-supplied initial value.

```{math}
:label: planning-storage-soc
\forall\, j \in \mathcal{J} \;\; \forall\, h \in \mathcal{H} \setminus \{1\}: \qquad
S_{jh} \;=\; S_{j(h-1)}
  \;+\; \sqrt{\eta_j}\; D^{ch}_{jh}
  \;-\; \frac{1}{\sqrt{\eta_j}}\; D^{dis}_{jh}
```

Cyclic boundary condition (SOC wraps around):

$$
\forall\, j \in \mathcal{J}: \qquad
S_{j1} \;=\; S_{j|\mathcal{H}|}
  \;+\; \sqrt{\eta_j}\; D^{ch}_{j1}
  \;-\; \frac{1}{\sqrt{\eta_j}}\; D^{dis}_{j1}
$$

#### State-of-charge limits

$$
\forall\, j \in \mathcal{J} \;\; \forall\, h \in \mathcal{H}: \qquad
0 \;\leq\; S_{jh} \;\leq\; E_j
$$

#### Duration limits

The energy-to-power ratio must lie within the allowable duration window. Duration is
defined relative to discharge power corrected for discharge efficiency:

$$
\forall\, j \in \mathcal{J}: \qquad
\frac{\underline{\delta}_j \; P^{dis}_j}{\sqrt{\eta_j}}
\;\leq\; E_j \;\leq\;
\frac{\overline{\delta}_j \; P^{dis}_j}{\sqrt{\eta_j}}
$$

#### Cycle limits

Total discharged energy (MWh) is bounded by one year's equivalent full
cycles (lifetime cycles divided by lifetime) times installed energy.
The allowance is not prorated for short horizons and does not include
an efficiency correction:

$$
\forall\, j \in \mathcal{J}: \qquad
\sum_{h \in \mathcal{H}} D^{dis}_{jh} \;\leq\; \frac{\kappa^{cyc}_j}{l^{stor}_j} \;\cdot\; E_j
$$

**Symbols used in storage constraints:**

| Symbol                 | Type      | Description                             |
| ---------------------- | --------- | --------------------------------------- |
| $\mathcal{J}$          | Set       | Storage technologies                    |
| $\mathcal{J}^{c}$      | Set       | Coupled storage technologies            |
| $\mathcal{H}$          | Set       | Hours (time steps)                      |
| $j$                    | Index     | Storage technology                      |
| $h$                    | Index     | Hour                                    |
| $\bar{p}^{stor}_j$     | Parameter | Max installable power capacity (MW)     |
| $\eta_j$               | Parameter | Roundtrip efficiency                    |
| $\underline{\delta}_j$ | Parameter | Min duration (hr)                       |
| $\overline{\delta}_j$  | Parameter | Max duration (hr)                       |
| $\kappa^{cyc}_j$       | Parameter | Max lifetime cycles                     |
| $l^{stor}_j$           | Parameter | Storage lifetime (yr)                   |
| $P^{ch}_j$             | Variable  | Installed charge power capacity (MW)    |
| $P^{dis}_j$            | Variable  | Installed discharge power capacity (MW) |
| $E_j$                  | Variable  | Installed energy capacity (MWh)         |
| $D^{ch}_{jh}$          | Variable  | Charge power (MW)                       |
| $D^{dis}_{jh}$         | Variable  | Discharge power (MW)                    |
| $S_{jh}$               | Variable  | State of charge (MWh)                   |
| $U_{jh}$               | Variable  | Charge indicator ($1$ = charging)       |

### Hydro budget constraints

(planning-hydro-budget)=
See the {ref}`reference and bound profiles <input-hydro>` and the
{ref}`activation multiplier <input-scalars>`. The fixed run-of-river
selection does not add period budgets or dispatch bounds.

#### Hourly bounds

```{math}
:label: planning-hydro-power-bounds
\forall\, h \in \mathcal{H}: \qquad
\alpha^{hyd} \; \underline{g}^{hyd}_h \;\leq\; G^{hyd}_h \;\leq\; \alpha^{hyd} \; \overline{g}^{hyd}_h
```

#### Energy budget (equality)

`DailyBudgetFormulation` and `MonthlyBudgetFormulation` require the full period
energy budget to be dispatched:

```{math}
:label: planning-hydro-equality-budget
\forall\, b \in \mathcal{B}: \qquad
\sum_{h \in \mathcal{H}_b} G^{hyd}_h = \epsilon_b,
\qquad \epsilon_b=\sum_{h \in \mathcal{H}_b}\rho_h.
```

Select these names for mandatory period-energy delivery. They retain historical
equality semantics and do not introduce slack or automatic relaxation.

#### Energy budget (upper bound)

`DailyBudgetUpperBoundFormulation` and `MonthlyBudgetUpperBoundFormulation`
instead cap period dispatch:

```{math}
:label: planning-hydro-upper-bound-budget
\forall\, b \in \mathcal{B}: \qquad
\sum_{h \in \mathcal{H}_b} G^{hyd}_h \;\leq\; \epsilon_b
```

Select these names when unused availability is allowed. In particular, users
relying on the recently relaxed inequality behavior of the existing daily/monthly
names must choose their corresponding `UpperBound` names. This does not impose
hydro preference relative to VRE or add an objective penalty by itself.
The optional [curtailment rates](#curtailment-costs) can add technology-specific
costs and change those preferences.

Both budget senses use consecutive 24-hour daily or fixed 730-hour monthly
periods, not calendar months. For period length $q$ hours,
$\mathcal H_b=\{(b-1)q+1,\dots,bq\}$ for $b=1,\dots,N/q$.
Requested horizons round up to complete periods (for example, 25 requested
hours with a daily budget model hours 1 through 48).
The budget is the unscaled sum of the reference profile; $\alpha^{hyd}$ applies
only to the unchanged hourly bounds. Unused energy does not carry into later
periods, and no reservoir balance is introduced.

Pre-solve checks require the budget to lie between summed scaled minimum and
maximum dispatch for equality formulations. Upper-bound formulations require
only that the budget cover summed scaled minimum dispatch; availability above
summed maximum generation is allowed. These checks do not guarantee feasibility
of the full system.

**Symbols used in hydro budget constraints:**

| Symbol                  | Type      | Description                          |
| ----------------------- | --------- | ------------------------------------ |
| $\mathcal{H}$           | Set       | Hours (time steps)                   |
| $\mathcal{B}$           | Set       | Hydro budget periods                 |
| $\mathcal{H}_b$         | Set       | Hours belonging to budget period $b$ |
| $h$                     | Index     | Hour                                 |
| $b$                     | Index     | Budget period                        |
| $\alpha^{hyd}$          | Parameter | Hydro activation scalar              |
| $\underline{g}^{hyd}_h$ | Parameter | Hourly hydro lower bound (MW)        |
| $\overline{g}^{hyd}_h$  | Parameter | Hourly hydro upper bound (MW)        |
| $\epsilon_b$            | Parameter | Energy budget for period $b$ (MWh)   |
| $G^{hyd}_h$             | Variable  | Dispatchable hydro generation (MW)   |

#### Hydro curtailment reporting

Hydro curtailment means **unused budget energy**, not necessarily physical water
spill. For area $a$ and period $b$, let $B_{a,b}=\epsilon_{a,b}$ be the unscaled
available budget, $E_{a,b}$ the actual dispatched energy, and $U_{a,b}$ the unused
energy:

$$
B_{a,b}=\sum_{h\in\mathcal H_{a,b}}\rho_{a,h},\qquad
E_{a,b}=\sum_{h\in\mathcal H_{a,b}}G^{hyd}_{a,h},\qquad
U_{a,b}=B_{a,b}-E_{a,b}.
$$

The implicit timestep is one hour, so MW dispatch sums to MWh. Actual dispatch
already reflects the hourly activation bounds; it is not multiplied by
$\alpha^{hyd}_a$ again. Budget hydro may legitimately dispatch above its reference
profile in an individual hour, so hourly profile-minus-dispatch differences are
not hydro curtailment.

Over all modeled areas and complete periods in the effective horizon:

$$
U^{sys}_{hyd}=\sum_{a\in\mathcal A}\sum_{b\in\mathcal B_a}U_{a,b},
\qquad
B^{sys}_{hyd}=\sum_{a\in\mathcal A}\sum_{b\in\mathcal B_a}B_{a,b}.
$$

$$
\mathrm{HydroCurtailment}_{TWh}=\frac{U^{sys}_{hyd}}{10^6},\qquad
\mathrm{HydroCurtailment}_{\%}=
\begin{cases}
100\,U^{sys}_{hyd}/B^{sys}_{hyd}, & B^{sys}_{hyd}>0,\\
0, & B^{sys}_{hyd}=0.
\end{cases}
$$

Copperplate has one area. Zonal percentages use aggregated energy, never an
average of area percentages. The structured system summary and summary CSV
contain:

| Metric | Technology | Unit |
| --- | --- | --- |
| `Total Hydro curtailment` | `Hydro` | `TWh` |
| `Hydro curtailment percentage` | `Hydro` | `%` |

Each period is validated before normalization and aggregation, with tolerance
`1e-3 + 5e-8 * max(abs(B), abs(E))` MWh. Material excess dispatch, or either
material equality residual, raises an error rather than being clipped or
cancelled against another period or area. Accepted equality residuals and tiny
negative upper-bound residuals report zero; positive upper-bound unused energy
is preserved even below tolerance. Run-of-river reports zero under its unchanged
fixed-profile behavior. Existing VRE curtailment reporting and units are unchanged.
These are calculations from existing dispatch, not new optimization variables
or constraints.

### Legacy aggregate planning resiliency

With `with_resilience_constraints=True`, the legacy planning builder adds
nonnegative `LoadShed[h]` variables and an aggregate unserved-energy limit:

```{math}
:label: planning-resiliency-limits
L_h\ge0\quad(h\in\mathcal H),\qquad
\sum_{h\in\mathcal H}L_h\,\Delta t\le EUE^{max},\qquad
\sum_{h\in\mathcal H}(d_h-L_h)\,\Delta t
\ge 0.9\cdot 1\cdot\sum_{h\in\mathcal H}d_h\,\Delta t.
```

Here $L_h$ is `LoadShed[h]` in MW and $EUE^{max}$ is the input scalar
{ref}`EUE_max <input-scalars>` in MWh. The sum uses fixed one-hour steps, with no scenario
probabilities or annual scaling. This block also applies an aggregate
served-load requirement using the fixed `PCLS_TARGET` and
`CRITICAL_LOAD_PERCENTAGE` constants; these are not CSV scalar inputs.

These legacy aggregate limits do not, by themselves, connect `LoadShed`
to the supply balance or implement the separate post-design outage evaluator.
They are not an hourly reliability guarantee. See the
[resiliency model reference](../api/models.md)
for the builder contract.

### Import and export constraints

(planning-trade)=
The {ref}`trade tables <input-trade>` supply hourly capacity and price
independently by direction. `NotModel` omits that direction.
`CapacityPriceNetLoadFormulation` adds the applicable sign gate and shares
one sign indicator if both directions use it. `WithoutNetLoadConstraints`
uses capacity and price only, with no sign gate on that direction.

#### Capacity limits

$$
\forall\, h \in \mathcal{H}: \qquad
M_h \;\leq\; \bar{\iota}_h \;, \quad
X_h \;\leq\; \bar{\xi}_h
$$

#### Net-load indicator

Define the **net load** as demand minus all VRE availability, fixed clean generation, and
dispatchable hydro:

$$
\Lambda_h \;=\; d_h
  - (G^{pv}_h + C^{pv}_h)
  - (G^{wind}_h + C^{wind}_h)
  - \alpha^{nuc} \nu_h
  - \alpha^{oth} \omega_h
  - G^{hyd}_h
$$

A binary indicator $V_h$ gates eligibility, not actual trade.
With $\mathcal M=10^6\ \mathrm{MW}$ and $\varepsilon=10^{-6}\ \mathrm{MW}$,
mode 0 permits $\varepsilon-\mathcal M\le\Lambda_h\le 0$ and mode 1 permits
$\varepsilon\le\Lambda_h\le\mathcal M$. The small positive interval below
$\varepsilon$ is excluded algebraically:

$$
\forall\, h \in \mathcal{H}: \qquad
\Lambda_h \;\leq\; \mathcal{M} \;\cdot\; V_h
$$

$$
\forall\, h \in \mathcal{H}: \qquad
-\Lambda_h + \varepsilon \;\leq\; \mathcal{M} \;\cdot\; (1 - V_h)
$$

#### Import allowed only when net load is positive

The gate caps imports using gross demand, not the size of the positive net load.

$$
\forall\, h \in \mathcal{H}: \qquad
M_h \;\leq\; d_h \;\cdot\; V_h
$$

#### Export allowed only when net load is negative

The published heading is retained; the gate also permits **zero** net load.
It uses the maximum hourly export capacity over the modeled horizon, not
the size of the surplus. The separate hourly capacity bound still applies.

$$
\forall\, h \in \mathcal{H}: \qquad
X_h \;\leq\; \Bigl(\max_{h' \in \mathcal{H}} \bar{\xi}_{h'}\Bigr) \;\cdot\; (1 - V_h)
$$

**Symbols used in import and export constraints:**

| Symbol          | Type      | Description                                     |
| --------------- | --------- | ----------------------------------------------- |
| $\mathcal{H}$   | Set       | Hours (time steps)                              |
| $h$             | Index     | Hour                                            |
| $d_h$           | Parameter | Electrical demand at hour $h$ (MW)              |
| $\bar{\iota}_h$ | Parameter | Max import capacity at hour $h$ (MW)            |
| $\bar{\xi}_h$   | Parameter | Max export capacity at hour $h$ (MW)            |
| $\alpha^{nuc}$  | Parameter | Nuclear activation scalar                       |
| $\alpha^{oth}$  | Parameter | Other renewables activation scalar              |
| $\nu_h$         | Parameter | Nuclear generation profile (MW)                 |
| $\omega_h$      | Parameter | Other renewable generation profile (MW)         |
| $\mathcal{M}$   | Parameter | Big-M constant                                  |
| $\varepsilon$   | Parameter | Small offset to prevent numerical degeneracy    |
| $\Lambda_h$     | Derived   | Net load at hour $h$ (MW)                       |
| $G^{pv}_h$      | Variable  | Aggregate PV generation (MW)                    |
| $C^{pv}_h$      | Variable  | PV curtailment (MW)                             |
| $G^{wind}_h$    | Variable  | Aggregate wind generation (MW)                  |
| $C^{wind}_h$    | Variable  | Wind curtailment (MW)                           |
| $G^{hyd}_h$     | Variable  | Dispatchable hydro generation (MW)              |
| $M_h$           | Variable  | Imports (MW)                                    |
| $X_h$           | Variable  | Exports (MW)                                    |
| $V_h$           | Variable  | Net-load sign indicator ($1$ if net load $> 0$) |
