# Documentation navigation baseline

Captured on 2026-12-06 against [published SDOM v0.2.15](https://natlabrockies.github.io/SDOM/).
The old Home toctrees (`User Guide`, `API Reference`, `Development`) listed the
user pages in one group and listed most API pages a second time outside the API
index. The API index also owned the parametric reference and generated summaries.
In Slice 0, only navigation and cross-links changed. The former `user_guide/`
URLs below now redirect to the corresponding sections, preserving fragments.
The former root Developer Guide and Publications URLs also redirect.
Paths are relative to the published site root; fragments
are sampled from the published HTML, not inferred from source headings.

## Page ownership and compatibility

| Existing URL | Audience and canonical section | Key fragments | Examples or overlap to revisit (not moved in Slice 0) |
| --- | --- | --- | --- |
| `index.html` (also `/SDOM/`) | All readers: Home | `#installation`, `#quick-start`, `#system-first-quick-start`, `#documentation-contents` | Installation and System/dictionary quick starts overlap Getting Started, the README, and workflow guides. |
| `user_guide/introduction.html` | New users: Concepts | `#overview`, `#simplified-mathematical-formulation` | Keep the overview distinct from the equation reference. |
| `user_guide/zonal_model.html` | Model users: Tutorials | `#when-to-use-zonal-mode`, `#run-example` | Zonal run overlaps the System-first workflow; link to the zonal data and equation contracts. |
| `user_guide/parametric_analysis.html` | Study users: Tutorials | `#quick-start-example`, `#sample-results-of-this-example` | Sensitivity sweep and published figures; README duplicates results previews. |
| `user_guide/resiliency.html` | Outage analysts: Tutorials | `#inputs`, `#quickstart`, `#results` | End-to-end and step-by-step outage examples; equations belong in the resiliency reference. |
| `user_guide/running_and_outputs.html` | Model users: How-To Guides; outputs also linked from Data Inputs Specification | `#running-an-optimization`, `#solver-configuration`, `#outputs-results`, `#marginal-prices`, `#visualising-results` | First run, plotting workflow, and seven-day Zonal figures; split tasks from output schemas and release history later. |
| `user_guide/infrasys_integration.html` | Integration users: How-To Guides; also linked from Getting Started and Tutorials | `#data-model`, `#copperplate-workflow`, `#zonal-workflow`, `#migrating-a-dict-workflow` | System-first runs, persistence, and parametric studies; callable contracts belong in the API reference. |
| `user_guide/exploring_model.html` | Advanced users: How-To Guides | `#inspecting-the-model`, `#model-architecture` | Inspection snippets; detailed block ownership belongs in Developer Guide. |
| `user_guide/sdom_math_formulation.html` | Model reviewers: Mathematical Formulation | `#objective-function`, `#curtailment-costs`, `#energy-budget-equality`, `#energy-budget-upper-bound`, `#hydro-curtailment-reporting` | Canonical Copperplate equations; reporting rows overlap the outputs guide. |
| `user_guide/zonal_math_formulation.html` | Model reviewers: Mathematical Formulation | `#network-constraints`, `#directional-hurdle-costs` | Canonical network extension; avoid repeating shared equations. |
| `user_guide/resiliency_math.html` | Outage model reviewers: Mathematical Formulation | `#objective-functions`, `#constraints` | Canonical outage equations; the assessment workflow belongs in Tutorials. |
| `user_guide/inputs.html` | Scenario authors: Data Inputs Specification | `#required-files`, `#formulations-configuration`, `#large-hydropower`, `#optional-curtailment-cost-scalars` | CSV and data-loading examples; link to the Zonal supplement rather than repeating its rules. |
| `user_guide/zonal_inputs.html` | Zonal scenario authors: Data Inputs Specification | `#network-selector`, `#interconnections-csv`, `#validation-summary` | Network and tagged-header samples; this page supplements the common files. |
| `api/index.html` | Python callers: API Reference | `#core-modules`, `#main-functions` | Package layout overlaps contributor architecture. |
| `api/core.html` | Python callers: API Reference | `#model-initialization`, `#example-usage` | Quick solve overlaps the first-run material. |
| `api/results.html` | Results consumers: API Reference | `#optimizationresults-class`, `#accessing-cost-breakdown` | Accessor examples overlap the output guide; keep method contracts here. |
| `api/models.html` | Model developers: API Reference | `#thermal-formulations`, `#hydropower-formulations` | Callable contracts and implementation hooks; link to the canonical equations. |
| `api/io_manager.html` | Python callers: API Reference | `#data-loading`, `#results-export` | Load and export snippets; link to file and output specifications for schemas. |
| `api/utilities.html` | Advanced Python callers: API Reference | `#numeric-input-utilities`, `#hydro-formulations` | Helper behavior and constants; selector semantics also appear in the inputs reference. |
| `api/parametric.html` | Study API users: API Reference | `#parametricstudy`, `#sweep-descriptors` | Keep API contracts separate from the tutorial and implementation notes. |
| `api/resiliency.html` | Outage API users: API Reference | `#outage-specification`, `#results-container` | Keep API contracts separate from the outage tutorial. |
| `api/infrasys_integration.html` | Integration developers: API Reference | `#system-loading-and-source-data`, `#results-and-plotting` | Keep adapter contracts here; end-to-end workflows belong in the guide. |
| `sdom_Developers_guide.html` | Contributors: Developer Guide | `#repository-structure-and-responsibilities`, `#results-package-responsibilities`, `#testing-and-documentation` | Setup and build commands overlap contributor docs and Home. |
| `user_guide/pyomo_model_structure.html` | Model contributors: Developer Guide | `#composition-and-conventions`, `#host`, `#pv-and-wind`, `#storage`, `#resiliency`, `#zonal-root` | Keep ownership and diagrams here; mathematical behavior belongs in the formulation reference. |
| `parametric_implementation.html` | Study contributors: Developer Guide | `#sub-package-layout`, `#data-flow` | Implementation snippets, not tutorials. |
| `sdom_publications.html` | Researchers: Publications, linked from Home | Page URL | README links here rather than maintaining a bibliography. |

Getting Started links to the existing install and first-run material; it does
not duplicate it. The six `api/_autosummary/sdom.*.html` pages for
`configure_logging`, `export_results`, `get_default_solver_config_dict`,
`initialize_model`, `load_data`, and `run_solver` remain under API Reference.
`genindex.html`, `py-modindex.html`, `search.html`, and `_modules/index.html`
remain generated indexes; `_modules/` source pages remain owned by Sphinx's
API source links.

## README and test dependencies

- [README](../README.md): the documentation badge points at the published root.
  Source links point at the common inputs, running and outputs, Infrasys
  workflows, parametric analysis (`#sample-results-of-this-example`), developer
  guide, and publications. The illustration and parametric example plots and
  provenance link to assets under `docs/source`. Those targets are unchanged.
- [Sphinx tests](../tests/test_docs_build.py): depend on the existing source
  paths and API pages, the `Data Model` heading and Mermaid fences in the
  Infrasys guide, input hydro-selector rows, output and formulation summary
  rows, the `#curtailment-costs` link, and Pyomo section headings and diagrams.
  The HTML build check now follows the section toctrees and checks old URLs
  and sampled fragments rather than requiring Infrasys and Pyomo links at the
  old navigation level.
- [Published example tests](../tests/test_zonal_documentation_examples.py):
  check README, running and outputs, and parametric figure links against
  generated assets and provenance. [Results package tests](../tests/test_results_package.py)
  rely on the developer guide's results-module responsibilities.

## Build and handoff

A clean Sphinx 9.1.0 HTML build was run before and after with the same Windows
environment. Both builds succeeded with the same **240 warnings**:

| Baseline warning | Count |
| --- | ---: |
| MyST unresolved references (`myst.xref_missing`) | 184 |
| Duplicate autodoc descriptions | 18 |
| Pygments highlighting failures | 18 |
| Infrasys import warnings (optional dependency absent) | 17 |
| Intersphinx inventory fetch failures (TLS) | 3 |
| **New warnings** | **0** |

The HTML comparison preserved all 36 inventoried published pages and their
827 page/ID pairs, as well as all 73 local baseline pages and their 1,040
page/ID pairs (including generated module pages). No new broken internal HTML
links were found. The 12 inherited broken targets are two obsolete
`#1-formulations-configuration` spellings in the input guide, the Copperplate
link to `inputs.html#7-system-scalars`, and nine generated source-to-API object
links. The published Zonal interconnections fragment is `#interconnections-csv`,
not `#interconnectionscsv` as shown in the overhaul plan.

**Slice 1:** The two proposed fixtures (`Data/no_exchange_run_of_river` and
`Data/zonal_test`) and HiGHS are available locally. No navigation blocker was
found. Still verify short solves, add the version-controlled scripts and
`literalinclude`/pytest guard, and show that a failed example blocks
publication. Install the optional `infrasys` extra in the designated
System-first environment. Address or narrowly account for the inherited
warnings before making the existing HTML build warnings-as-errors.
