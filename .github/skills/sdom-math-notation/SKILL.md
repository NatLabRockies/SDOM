---
name: sdom-math-notation
description: "Use when drafting or reviewing SDOM optimization equations, notation tables, variable domains, units, index mappings or MyST math in planning, zonal and resiliency formulations."
user-invocable: true
---

# SDOM mathematical notation

Use this skill to check that an equation means the same thing in a formulation,
its documentation and the selected Pyomo model. Distinguish proposed changes
from implemented behavior. A notation edit must not change the model.

## Choose the notation for the formulation

Start with the target page's definitions. Do not impose one alphabet on every model.

| Reference | Established symbols |
| --- | --- |
| [Planning](../../../docs/source/formulation/sdom_math_formulation.md) | Hours $h \in \mathcal{H}$, storage $j \in \mathcal{J}$, PV $p \in \mathcal{P}$, wind $w \in \mathcal{W}$, balancing units $k \in \mathcal{K}$ and hydro budget periods $b \in \mathcal{B}$. |
| [Zonal](../../../docs/source/formulation/zonal_math_formulation.md) | Extend planning with areas $a \in \mathcal{A}$ and oriented lines $l \in \mathcal{L}$. Define the positive direction of signed flow $f_{l,h}$. |
| [Resiliency](../../../docs/source/formulation/resiliency_math.md) | Baseline hours $\mathcal{T}$, storage $\mathcal{S}$ and outage horizon $\mathcal{T}^{out}_h$. Distinguish the outage anchor from the hours in its window. |

When connecting formulations, state the correspondence explicitly. For example,
planning and resiliency use different hour sets; check horizon coverage before
equating their indices. Never hard-code 8,760 as the length of every case.

## Define symbols before equations

- In a new formulation, introduce notation in a short section or tables. For
  each symbol give its meaning, indices in order, units and domain where applicable.
- Use calligraphic sets, lowercase indices and distinct cardinalities:
  $\mathcal{H}=\{1,\ldots,N\}$ with $N=\lvert\mathcal{H}\rvert$, not $h$ as both
  index and count. Define subsets before summing over them, such as
  $\mathcal{H}_b$ for the hours belonging to budget period $b$.
- Reuse established symbols. For new symbols prefer lowercase Latin decisions,
  uppercase or Greek parameters and underbars or overbars for lower or upper
  bounds. Distinguish inputs, decisions, derived expressions and reported results.
- State domains explicitly, for example $\mathbb{R}_{\ge 0}$, $\mathbb{Z}_{\ge 0}$
  or $\{0,1\}$. Distinguish signed flows from nonnegative dispatch, capacity
  factors from thermal availability, and fractions from percentages.
- Use upright units such as $\mathrm{MW}$ and $\mathrm{MWh}$. Check interval
  duration in power-to-energy conversions and the time basis of objective costs.

## Check each equation

1. Quantify every free index. State activation conditions, ownership, empty sets
   and first or last period behavior where relevant. Do not transfer a cyclic
   planning boundary to an outage window without evidence.
2. Identify hard versus soft limits. For soft limits define the slack, domain,
   units and objective penalty. Flag unexplained penalties or redundant bounds
   rather than introducing or removing them as notation changes.
3. Compare the equation with the active builder and representative tests. Map
   indices by meaning, not position. For example, the planning storage bound is
   $0 \le S_{jh} \le E_j$ for all $j \in \mathcal{J}, h \in \mathcal{H}$. Both quantities
   are in MWh. The [storage builder](../../../src/sdom/models/formulations_storage.py)
   uses a nonnegative domain and `host.storage.SOC[h, j] <= host.storage.Ecap[j]`: the hour
   comes first in Pyomo. Keep implementation details in review notes or developer docs.
4. In MyST use `$...$` inline and labeled `{math}` blocks with `{eq}` references
   for cited equations. Preserve existing labels. Align long relations with
   `aligned`, keep long decision lists out of minimization subscripts and size
   tall delimiters with `\left` and `\right`.
5. Check rendered equations, references and tables when publishing. Report
   mismatches, unresolved modeling decisions and any checks that need a handoff.
