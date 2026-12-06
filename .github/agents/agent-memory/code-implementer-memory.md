# Code Implementer Memory

This file stores learnings, patterns, and decisions from code implementation tasks.

---

## Documentation Release Audit (2026-12-06)

- Guide sources now live under the section that owns them. Sphinx additional HTML pages preserve the legacy `user_guide/` URLs and forward fragments without keeping duplicate Markdown pages.
- Generated Sphinx source pages can link to re-exported API names while autodoc emits implementation-module IDs. Keep both anchors and check relative targets across the built HTML, including `_modules`, rather than relying on `linkcheck` for internal fragments.
- The ordinary Sphinx warning count understates the warnings from `-n -W`; report the strict build separately and do not treat an inherited count as a publication pass.

## Executable Documentation Pilot (2026-12-06)

- Publish runnable scripts from `docs/examples/` with an exact `literalinclude` and a `download` reference. The build test compares highlighted code to the script and downloads byte-for-byte; the runtime test runs the same CLI with a temporary output directory.
- The 24-hour HiGHS System-first fixtures solve optimally; `zonal_test` shows reverse (A2 to A1) flow. In dispatch exports, positive `Storage Charge/Discharge (MW)` means charging, so subtract it from supply. The docs workflow preflights Infrasys before the mandatory example checks.

## Documentation Navigation Scaffold (2026-12-06)

- Assign each existing Sphinx page one toctree parent; use cross-links for secondary entry points. Compare rendered page paths and IDs against published HTML before changing headings or filenames.
- Use named MyST targets with `{ref}` for new cross-page fragment links; keep existing section IDs for public URLs. The Slice 0 ownership and warning baseline is in `docs/navigation-baseline.md`.

## Hydropower Duration Curves (2026-11-17)

- Register `Hydro Generation (MW)` once in `_GENERATION_METRICS`, reusing the existing MW renderer for copperplate, system and zonal scopes. Filenames end in `hydro_generation.png`; zonal outputs use `system_` and `zonal_` prefixes.
- System hydro uses the existing hourly aggregate across all areas before sorting, independent of `areas=`. Area panels inherit selection/order, original-hour colors, duration references, 16 pt text, pagination and output ownership. Do not mix hydro generation with available budgets or VRE curtailment.
- Validation: 148 plotting/export/documentation tests passed, with one optional Infrasys module skipped. Source Ruff/ty checks and the Sphinx HTML build pass; optional-dependency/inventory and existing documentation warnings remain.

## Enlarged Duration Typography (2026-11-17)

- Duration typography increased by 2 pt: grouped/overlay body text is 16 pt and figure titles are 20 pt; standalone duration labels, ticks, legends, titles and hour colorbars also increase by 2 pt. Header/colorbar offsets preserve measured bounds.
- Six realistic area series still fit one default 2-by-3 page. Do not blindly switch overflowing numeric references to scientific notation: use it only when shorter, otherwise moderate decimal values get wider and force unnecessary pagination. Test the six-panel layout with multi-digit decimal references, not only singleton integers.

## Zonal Plotting Test Metadata (2026-11-17)

- The zonal collector sets `results.areas = list(model.A)` for every collected zonal result. Synthetic zonal export/heatmap tests must include the matching area inventory instead of relying on missing metadata. Per user direction, repair these fixtures without changing production plotting or weakening selection validation.

## Directional Hurdle Rates (#110, 2026-11-17)

- Builder placement: `L_hurdle` is derived alongside directional parameters because topology construction precedes rate availability. `HurdleCost` stays with its epigraph bounds; `add_network_expressions` remains reporting-only. Inline comments explain both choices without changing builder contracts.
- Preserve `network_transmission_cost_rule` comments and docstrings describing future transmission expansion costs. Expansion remains a zero-cost placeholder separate from active hurdle charges; the existing objective hook is the intended future integration point. Keep the zonal guide, mathematical formulation, and model reference explicit about this distinction, with `Z^{trans}=Z^{hurdle}+Z^{expansion}` and `Z^{expansion}=0` today.
- Optional `interconnections.csv` columns `hurdle_rateFT` / `hurdle_rateTF` are preserved as raw strings during parsing so supplied NaN/NA/infinity tokens cannot become blanks. Shared `validate_hurdle_rates` copies records, preserves absent keys, warns per column/interface for blanks, and rejects invalid/nonfinite/negative values at CSV and direct-dictionary boundaries.
- Network charges use one nonnegative USD epigraph variable per charged interface/hour and one lower bound per positive-rate direction/hour. Signed physical flows and capacities are unchanged; uncharged interfaces receive no auxiliary variables or constraints. The transmission objective hook includes `HurdleCost` exactly once.
- Vectorized exchange reporting appends only `hurdle_costFT_USD`, `hurdle_costTF_USD`, and checks their sum against optimized charges (`atol=2.0` USD, `rtol=2e-7`). System `cost_breakdown["hurdle_cost"]` and `Total hurdle cost` exclude area allocation; total cost is still the original objective.
- PR #111 review follow-up: CBC solution-file rounding reproduced false reconciliation failures in both directions. User approved a $2 absolute allowance plus the relaxed relative tolerance; 39 focused tests and the Sphinx HTML build pass, including CBC/HiGHS cases at ordinary and large scales, accepting $1.50 discrepancies while rejecting $3 at small totals. Preserve the user's removal of the additional math-guide tolerance paragraph.
- The other two Copilot comments were false positives: supported Pydantic versions accept validated-data default factories, and immutable Pyomo hurdle Params return numeric indexed values. Runtime/legacy JSON checks and a mutable-Param negative control confirmed this; evidence was posted in the corresponding review threads.
- Infrasys components use snake-case `hurdle_rate_ft` / `hurdle_rate_tf`; projection copies line records and treats component rates as authoritative. Persisted exchange attributes store run-specific cost vectors with zero defaults for older results, independently of subsequently edited rates. Retained source-data requirements are unchanged.
- Pricing clones retain epigraphs: uncongested price spreads can equal directional hurdle rates while directional capacity duals remain zero. Both dictionary and System parametric paths retain charges.
- Validation: 474 distinct related tests passed across runs, including all zonal/Infrasys regressions, copperplate curtailment tests, and 30 documentation checks with both Sphinx builds. A discovered model-field documentation gap was fixed and expanded to cover charged zonal models. Changed-code Ruff findings are 90 versus 93 at HEAD; source ty findings with optional dependencies resolved are 88 versus 96, with no additions. Existing AnyIO/pytest deprecation warning remains.
- Optional Infrasys dependencies were restored only in a `uv run --no-sync --with ...` overlay, leaving the project environment and manifests unchanged. For ty, pass the overlay package directories via `--extra-search-path`; its interpreter probing otherwise misses uv's injected package paths. No commits or pushes.

## Adaptive Duration Layouts and Area Selection (2026-11-15)

- PR #109 review follow-up: preserve original group keys for data lookup and stringify only display labels. A lone legacy base image can be replaced only before a manifest exists. Let the standard pipeline write shared System zonal plots; resolve the same area order for the legacy capacity filename. Force `LayoutError` in regression tests to verify ordered reflow and protection of existing outputs when even one panel cannot fit.
- Public single-run, parametric, and Infrasys plotting adapters accept `areas`, `page_size`, `max_panels_per_page`, `ncols`, and `panel_aspect`. Omitted areas mean all zones; explicit selection preserves order and rejects empty, duplicate, unknown, or copperplate selections. Selection affects area plots and the price overlay, never system aggregates or line plots.
- Grouped duration pages use the reusable physical layout planner in `_layout.py`: default 16:9 slides, additional standard/custom sizes, 14 pt text, minimum data axes 2.9 by 1.2 inches, measured wrapping and collision validation. Paginate rather than shrink below readability. Preserve unused final-page cells, missing-data panels, signed values, and all-zero distinctions.
- Duration sorting, interpolation, hour coloring/normalization, and curtailment calculations remain unchanged. The additional `duration_curve_system_marginal_prices.png` overlays independently sorted prices with stable area colors/styles; copperplate has one curve. Singleton overlays require a visible marker. Unavailable prices are explicit legend entries, not zero lines.
- Collected `OptimizationResults.lines` contains dictionaries with `line_id`, not merely strings. Extract identifiers before deterministic sorting; preserve declared lines missing observations.
- Grouped output families use staged rendering and manifest-owned cleanup, predictable `_partN` names, rollback on publication failure, explicit figure bounds, and guaranteed closing. Never delete unowned legacy page files.
- Final solver-free plotting validation: 100 passed, one optional Infrasys module skipped. New core Ruff/type checks pass; broader type diagnostics match the existing baseline. Documentation builds successfully with optional-dependency/network warnings. No optimization or production figure regeneration was performed; the 100-group synthetic matrix is not a full-year resource benchmark. Continue using `uv run --no-sync` to avoid unrelated lockfile changes.

## Hour-Colored Duration Curves (#107, 2026-11-15)

- Duration preparation now pairs numeric values with original stored hours before validation and stable descending sorting. Positions span 0-100% (`100*i/(N-1)`); singleton positions are 0%. Hour colors use `(stored_hour-1)%24`, `jet`, and shared `Normalize(0, 23)`. References at 5%, 50%, and 95% use linear interpolation on descending duration positions, not ascending quantiles.
- Shared axis rendering serves standalone and independently sorted zonal/line subplot grids (at most two columns, unused odd-count axes removed, one hour colorbar). Existing price/flow filenames remain, with panels replacing overlays; signed values are unchanged.
- Solar-plus-wind hourly curtailment comes solely from collected generation/curtailment columns. Availability is generation plus curtailment; zero availability yields zero percent. Compute system percentages from system hourly sums, never zonal percentage averages. Hydro is excluded. New suffixes are `vre_curtailment_mw` and `vre_curtailment_pct`, with `system_`/`zonal_` scope prefixes; zonal load/thermal/net-load/import/export panels use `zonal_` prefixes.
- Per-zone plotting uses the public `get_generation_dataframe()` accessor (with the existing legacy result-frame fallback). `plot_results` signature, result collection, CSVs, optimization, heatmaps, and non-per-case parametric behavior are unchanged. Optional invalid data logs explicit diagnostics without suppressing eligible figures.
- TDD: nine expected failures before implementation. Plotting and copperplate/zonal parametric regressions: 174 passed; both documentation build tests passed. Real 96-hour copperplate and 24-hour zonal figures were visually inspected, including legends, reference markers, shared colorbars, signed flows, and per-zone layouts.
- The duration helper passes Ruff formatting/lint and ty. Other changed files retain their exact baseline Ruff findings (33 total); broader analytic-tools type checking has 10 pre-existing findings in unchanged executable code. Keep `UV_NO_SYNC=true` for validation in shared environments: plain `uv run` updates the pre-existing project-version mismatch in `uv.lock`; do not include that unrelated lockfile change.

## Summary Performance and Solver-Free Benchmarks (2026-11-09)

- Preserve the summary-building section comments (average power capacity, imports/exports totals, storage charging, costs, and curtailment) when batching DataFrame construction.
- Annual collection/summary benchmarks must not optimize an entire year. Build real-data 8,760-hour models and assign deterministic synthetic variable values outside timing; match hydro-budget dispatch to its input profile so explicit collector validation succeeds. These fixtures are not feasible/optimal solutions, and solver metadata must remain unknown.
- Benchmark collection and summary builders separately. Solver-free fixture regression tests use 24 hours, reject solver construction, and verify reporting values without claiming optimization correctness. Existing short CSV-export benchmarks retain their separate solves.
- Summary dispatch totals use checked numeric summation rather than symbolic Pyomo sums; missing/nonfinite modeled imports, exports, or storage charging raise errors. Unmodeled optional exchanges remain zero, and per-area summary errors propagate.

## Results Package Extraction (2026-11-09)

- Replaced `src/sdom/results.py` with the approved `results/` package. Collection modules are named `results_collection_main.py`, `collect_copperplate_resuts.py`, `collect_zonal_resuts.py`, and `collect_individual_host_results.py`; aggregation lives in `results_aggregation.py`. Preserve the explicitly approved `resuts` spelling.
- All imports belong at module scope at the beginning of each script, grouped according to PEP 8; function-local imports are forbidden. Internal modules import concrete defining modules, not the package facade, to keep dependencies acyclic.
- The repository ignores directories named `results/`; `.gitignore` must explicitly allow `src/sdom/results/` and its contents, following the existing Infrasys results-package exception, so the extracted code is included in Git.
- The facade preserves the class and both public collection functions, plus the private thermal collector already imported by tests. `OptimizationResults` lives in `containers.py` but retains `__module__ = "sdom.results"` for historical pickle paths and multiprocessing. Keep dataclass field order and accessor-copy behavior unchanged.
- Hydro calculation/validation is separate from hydro summary formatting. Aggregation does not read models, pricing extracts rather than solves, and CSV writing remains exclusively in `io/export.py`. Copperplate and host extraction are intentionally not unified in this structural refactor.
- AST comparisons verified all 23 original function/class/constant definitions unchanged. Validation passed 106 baseline cases, 122 focused post-extraction cases, and 160 downstream/documentation cases (266 distinct final tests). Seventeen package tests cover module layout, documentation ownership, module-level imports, fresh-process import identity, pickle paths, and spawned-worker transfer.
- Wheel build and direct wheel imports verified all 11 package modules are included and the old module is absent. New tests and import/undefined-name lint checks pass. Seven remaining Ruff findings and nine pandas type diagnostics are inherited from the original module; no new diagnostics were introduced. Developer and API documentation describe the package boundaries. No commits or pushes were made.

## Hydro Budget Curtailment Reporting - Issue 102, Slice 2

- System summaries append exactly `Total Hydro curtailment` (TWh) and `Hydro curtailment percentage` (%), both with technology `Hydro`. Existing VRE metrics, generation-total scaling, per-area summaries, objectives, and optimization components remain unchanged.
- `_collect_hydro_budget_energy` uses actual hourly dispatch and unscaled reference profiles, grouped into the existing fixed budget periods. Validate every period independently before summing across periods or areas; zonal percentages use aggregate unused energy divided by aggregate availability, never averaged area percentages. Run-of-river and zero-budget percentages report zero.
- Per-period tolerance is `1e-3 + 5e-8 * max(abs(budget), abs(dispatch))` MWh, accommodating eight-significant-digit solver output. Reject material upper-bound excess and either material equality residual. Accepted equality residuals and tiny negative upper-bound residuals report zero; preserve positive upper-bound unused energy even below tolerance. Validate dispatch before legacy total calculations and before the existing broad area-summary catch.
- Keep per-period residual validation in `_validate_hydro_budget_residuals`, separate from `_collect_hydro_budget_energy` calculations and normalization, as requested for single responsibility. Preserve the tolerance, period-level checks, and diagnostic errors.
- Copperplate hydro dispatch is extracted into a NumPy array for budget validation and generation-total calculations. At the user's request, the hourly output retains the original `for h in model.h` loop and direct `safe_pyomo_value` hydro lookup, matching other technologies rather than zipping with that array. Temporary reporting storage is proportional to modeled hours and budget periods per host; no persistent hourly curtailment series or new result-container fields are needed. Generic CSV summary export already preserves the new rows.
- New `SDOMSummaryMetricResult.scope` metadata distinguishes system and area summaries even when both are attached to an `SDOMArea`. Nullable default scope retains legacy owner-based interpretation across serialization. Do not infer legacy scope from `model_fields_set`: saving defaults makes that approach unstable on repeated serialization.
- Plotting now correctly receives stored zonal system summaries. Its regression tests separately exercise preserving a supplied system percentage and recomputing a weighted percentage only when falling back to area summaries.
- Pre-existing unrelated limitation: mixed-thermal zonal generation frames contain cross-area NaNs, which become JSON nulls rejected by typed thermal dispatch reconstruction. Leave that thermal path untouched. New solved daily/monthly upper-bound tests exercise full copperplate JSON round trips and summary-only zonal JSON round trips, reconstruction, typed queries, and CSV export.
- Validation: 115 reporting/feasibility/legacy/result/export checks passed. Infrasys results, component, serialization, plotting, and legacy hydro solver checks passed across focused runs (51 distinct cases, including the added plotting fallback parameter). Final result persistence module: 17 passed. Tracked changed-file Ruff findings remain 20 versus 20 at HEAD; source type findings are 92 versus 94, with no additions. New reporting tests pass Ruff. The existing AnyIO/pytest deprecation warning remains unrelated.
- Mathematical/migration documentation and final acceptance verification remain slice 3, requiring user approval. No commits or pushes were made.

## Explicit Hydro Budget Choices - Issue 102, Slice 1 (2026-11-09)

- Existing daily/monthly names again enforce equality; explicit `DailyBudgetUpperBoundFormulation` and `MonthlyBudgetUpperBoundFormulation` names preserve flexible budgets. `HYDRO_FORMULATION_METADATA` centralizes fixed hours, budget sense, and Infrasys period labels; the existing public hours map is derived from it.
- The shared budget builder selects its relation with a keyword-only `equality` argument. No decision variables, budget rows, binaries, hourly bounds, objective terms, or run-of-river behavior were added or changed. Budget profiles remain unscaled; hourly bounds alone use `AlphaLargHy`. Daily and monthly periods remain 24 and 730 hours, rounded up through the existing helper.
- The hydro builder resolves the budget-sense string to `equality` once per host, outside the per-period lambda; the shared rule retains its symbolic equality/inequality conditional.
- Equality feasibility checks reject budgets above summed scaled maxima as well as below summed scaled minima. Upper-bound choices reject only the latter. Unsupported choices raise the existing explicit formulation error; unrelated first-match/default lookup behavior remains unchanged.
- Model test helpers inspect each Pyomo row's equality flag; source-CSV checks read the selected formulation. Synthetic CSV helper fixtures must now include `formulations.csv`. Tests intentionally allowing unused energy select explicit upper-bound names.
- Structural baselines move one row per area/period from inequality to equality, preserving total rows and variable names. Tests compare objectives and component names across choices and reject compensating period residuals.
- Infrasys tests cover all four choices in copperplate and zonal construction, source-dictionary conversion, typed period labels, and serialized formulation/period metadata. Serialized Systems still have the existing source-data requirement for model construction; this slice does not introduce a new reconstruction path.
- Validation: 119 hydro/model/solver/System regressions and 110 input, thermal-selection, and System compatibility tests passed. Changed regression tests pass Ruff. Production/shared-helper Ruff diagnostics remain 106 versus 106 at HEAD; source type diagnostics remain 9 versus 9, with no additions. The existing AnyIO/pytest deprecation warning remains unrelated.
- Reporting and user/mathematical migration documentation are deliberately deferred to approved slices 2 and 3. No commits or pushes were made.

## Input Units and Equation References (2026-11-08)

- Base and zonal input tables now include `Units` and `Main use (math)` columns. Link each numeric field to its principal constraint or objective; identify keys as indexing/ownership inputs and coordinates/descriptions as metadata without inventing numerical equation uses.
- `Thermal_MinDispatchFraction.csv` uses `Hour` plus one exact plant-ID column per thermal unit. Fractions are dimensionless `[0,1]` coefficients multiplying total installed MW. Document `capacity_marging_fraction` in the main scalar table, retaining its exact spelling, optional zero default, dimensionless nonnegative fraction, and per-area gross-demand interpretation.
- CSV power profiles and storage `Max_P` are MW, not MWh/kW. VRE `trans_cap_cost` is USD/MW; CAPEX and FOM inputs are USD/kW and USD/kW/year, with a factor of 1000 in model cost coefficients. Storage energy CAPEX is USD/kWh and converts to USD/MWh. Use exact `AlphaNuclear`, `AlphaLargHy`, and `AlphaOtheRe` names in examples; these are numeric multipliers, not binary flags.
- The mathematical reference now supplies direct targets for fixed generation injections, VRE installed-capacity bounds (including optional `MinCapacity`), and the legacy aggregate `EUE_max` limit. Do not confuse the legacy load-shedding block with the separate post-design outage evaluator or imply it connects shedding to supply balance by itself.
- Extend `tests/test_docs_build.py`, not a separate test file: parse source tables using MarkdownIt and use an HTMLParser-based collector in the existing Sphinx build test to verify actual rendered math-page anchors. Four added parameterized cases cover the two reported gaps and both input guides; the rendered-link test caught the missing EUE anchor before its fix.
- Validation: all 18 documentation checks passed, including both builds and input-to-equation links. Ruff diagnostics remain 23 versus 23 at HEAD with zero additions; editor diagnostics are clean. No optimization behavior, dependencies, source CSVs, commits, or pushes changed.

## Flexible Hydro Energy Budgets (2026-11-08)

- Daily (24-hour) and monthly (fixed 730-hour) planning budgets now cap period generation with `<=` through the shared `generic_budget_rule`, including per-area zonal and Infrasys-built models. Run-of-river, unscaled budget profiles, alpha-scaled hourly bounds, public signatures, and result schemas remain unchanged; unused energy does not carry forward.
- Pre-solve validation still rejects budgets below mandatory minimum generation, but no longer rejects availability above maximum possible generation. Shared model/CSV test helpers reject only positive budget excess; retain their absolute-difference diagnostic fields for compatibility.
- Each budget row moves from equality to inequality without changing total constraints or variables. Update copperplate, reserve-enabled, zonal, and Infrasys structural baselines; one-sided budget tolerances must read `constraint.upper`, not `constraint.lower`.
- Test-first evidence: two unused-availability initialization cases failed before production changes; four unused-energy helper cases failed before helper changes. Boundary tests cover unused, binding, and exceeded budgets, unscaled budgets with alpha 0.5, and independent zonal periods. Real-data excess-budget solver tests pass for daily/monthly cases; use availability above summed hourly maxima while retaining original bounds. Removing all monthly hydro introduces unrelated supply infeasibility and expensive storage solves, so it is not a suitable isolated budget fixture.
- Existing hydro/exchange/reserve objective and capacity references still pass. Direct HiGHS verification of the relaxed 168-hour, 4% zonal case returned certified lower bound 8,227,095,540.7725115 (unchanged) and incumbent 8,228,558,524.645242; retaining the recorded bound is justified by the new solve, not by assuming equality-formulation bounds survive relaxation.
- Focused feasibility coverage: 15 passed. Documentation checks/builds: 14 passed. Changed regression-test files pass Ruff; production/helper Ruff diagnostics remain 51 versus 51 at HEAD, with zero new findings. No source CSVs, dependency metadata, releases, commits, or pushes were changed.
- Final validation: all 781 non-benchmark regression tests passed in 659.26 seconds, plus the 14 separately run documentation checks (795 total). Hydro formulation and shared model utilities each have 100% statement coverage; total suite coverage is 93%. The existing AnyIO/pytest deprecation warning remains unrelated. Benchmark cases and native macOS execution were not run.

## Thermal PR Review Corrections (2026-11-03)

- Keep static ownership consistency separate from hourly profile validation. `validate_thermal_ownership` runs before enabled zonal/System consumers use per-area tables, even with one area, and again during System projection because retained source dictionaries are mutable. Global-only copperplate edits must not be rejected for stale unused views.
- Reject undeclared owners, including unknown empty view keys, and mismatched global/per-area plant identities or capacity bounds. Infer the sole declared area for nonempty legacy static schemas without `area_id`, without mutating input. Empty legacy-schema fleets have an empty expected ownership set, including in multi-area cases.
- For enabled thermal CSVs, use a `Plant_id`-only converter, not merely `dtype=str`: pandas otherwise turns literal IDs such as `NA`, `NULL`, `NaN`, or `N/A` into missing values. Do not disable NA parsing globally; missing numeric capacity bounds must still fail validation. Legacy loading is unchanged.
- Test-first evidence: 12 ownership cases and four parser cases failed before their respective fixes. Eighteen parameterized regression cases were added overall. Combined validation passed 547 cases, including 115 thermal/outage/System-profile cases and 14 documentation checks with both builds; these subset counts are not additive. Loader/validator Ruff and type checks and the changed regression-test Ruff checks passed. The anyio pytest deprecation warning remains unrelated.
- Remove references to deleted temporary module-contract tests rather than recreating user-removed files. Document the separate ownership boundary and literal string-ID contract; keep equations and existing result schemas unchanged.

## Functional I/O Split and Shared Input Validation (2026-11-03)

- `io_manager.py` is now a 78-line compatibility facade. Implementations live in `sdom.io`: loader, formulations, areas, network, aggregation, export, and isolated deprecated `_legacy_export`. Keep existing facade aliases, including private helpers, for compatibility; new production callers import from owning modules.
- All explicit input-rejection rules formerly in io_manager live in `io/validation.py`, with no filesystem access or imports from callers. Loaders retain optional-file decisions and file-helper logging. Validation runs at the original stage, before destructive normalization or aggregation where required.
- Strict formulation selection is separate from missing-row defaults. Raw thermal headers are validated before pandas renames duplicates. Thermal canonicalization returns a new sorted, full-precision frame; topology normalization copies nonempty source frames; line-capacity validation preserves source data and orders output by topology. Area-tag validation returns the original regex match, preserving legacy regex semantics.
- Preserve positional defaults on existing public APIs despite the keyword-only convention for new helpers. Explicit re-exports retain function identity. Ruff removes an unused differently named private import, so the historical `_validate_observed_areas` alias uses an explicit assignment from the validation module.
- Characterization contracts initially failed for absent implementation modules. Historical validation recorded 382 affected behavior tests and 15 documentation checks, including both documentation builds, real copper-plate/zonal solves, modern and deprecated CSV export, two-worker zonal studies, resiliency baseline dispatch, and Infrasys adapter/system studies. The 45 temporary module-contract cases and dedicated documentation-architecture test were subsequently removed; they are not current retained coverage.
- Session-only pre-refactor snapshots verified exact recursive dictionary/DataFrame parity (including dtypes, index, column order, and values) for legacy run-of-river, monthly hydro, and zonal fixtures, plus byte-identical modern copper-plate/zonal and legacy copper-plate CSV exports. Fourteen production callers have identical non-import ASTs.
- Ruff passes for the new I/O package, facade, and new contract tests. Extracted validation/loading/area/network/formulation/modern-export modules pass ty. Five original ty findings remain unchanged in relocated aggregation and deprecated export code; do not broaden this refactor to fix them. The anyio pytest deprecation warning is pre-existing.
- Developer docs now describe ownership, dependency direction, validation normalization and mutation contracts, load order, extension points, and compatibility checks. The I/O reference keeps historical autodoc paths and corrects trade dictionary keys; parametric guidance points to the owning loader while preserving aliases. No dependencies, input data, model equations, commits, or publication changes.

## Module-Level Import Cleanup (2026-11-03)

- Audited actual function-body imports with AST parsing, excluding docstring examples and module-level TYPE_CHECKING guards. Removed 20 unnecessary local import statements across optimization_main, io_manager, results, parametric/worker, resiliency/data_loader, and resiliency/system_state; consolidate repeated imports at module scope.
- The results module depends on common utilities/constants, not io_manager, so importing OptimizationResults from io_manager does not create a cycle. The old cycle-avoidance comments there and in the resiliency loader were unnecessary.
- Preserve the two intentional runtime lazy imports: infrasys_integration.__getattr__ plotting exports and resiliency.plotting's pyplot import. Keep type-only imports guarded. A fresh interpreter verified core imports without infrasys, r2x_core, pyplot, or eager adapter/analytic-tools imports.
- Six new structural checks failed before refactoring; all seven import checks then passed. The user subsequently removed tests/test_imports.py; do not recreate it without asking. Existing coverage remains unchanged.
- Validation: 304 existing regression tests plus seven import checks passed in one run (311 total), including real two-worker zonal studies, copperplate/zonal builds, result/export schemas, resiliency, and System plotting. Fourteen documentation checks passed, including both builds. All six production modules have identical non-import ASTs. No new Ruff/ty diagnostics (101 to 100 Ruff; 34 unchanged ty findings); existing anyio/pytest deprecation warning remains unrelated.
- No API, mathematical equations, datasets, or dependency changes. Preserve the user's already staged documentation edits; no commit or publication requested.

## Hourly Thermal Minimum Dispatch (#99, 2026-11-03)

- PR [#100](https://github.com/NatLabRockies/SDOM/pull/100) targets main from sm/min_dispatch. It initially opened as a draft at 79b82bc with four verified commits; it is now open/non-draft and includes the functional I/O refactor, developer documentation, and review corrections. Its description retains equations, capacity-factor derivation, a Mermaid flowchart, validation, limitations, and approved deviations from #99.
- `NoRampsMinDispatchFormulation` conditionally requires `Thermal_MinDispatchFraction.csv` / `thermal_min_dispatch_fraction`. Use only generic `get_formulation`, with central Thermal/Network/Reserves defaults and Thermal-only strict validation; retain the Network compatibility wrapper. Explicit defaults (including None) win for missing rows, while Hydro/Imports/Exports remain required. Invalid supplied Thermal selections never fall back.
- Validate exact normalized string IDs, finite ordered capacity bounds, raw duplicate headers, full-precision fractions, consecutive positive integer hours, and effective hydro-rounded coverage. Validate globally before zonal slicing; preserve separate profiles during copperplate aggregation. Enabled MinCapacity/MaxCapacity are not rounded before validation; unrelated static properties retain their rounding.
- `_add_thermal_min_dispatch_fraction_parameters` validates and creates dense immutable `min_dispatch_fraction[h,k]` parameters. Shared linear floors use total optimized installed MW. The host-only floor builder runs within `add_thermal_constraints` so the existing profiler includes it; activation uses parameter existence. Skip zero coefficients with `Constraint.Skip`; add no variables or binaries. Legacy mode creates neither new thermal component. Existing costs, margins, energy/clean-share equations, result schemas, and supported parametric mutations remain unchanged.
- The flexible CSV resolver matches prefixes. The approved shorter `Thermal_MinDispatchFraction.csv` avoids collision with `Data_BalancingUnits.csv`, so the resolver needs no new arguments or changes.
- Infrasys 1.2.1 experimentally rejects one-point SingleTimeSeries. The System boundary explicitly requires at least two hourly profile values; dictionary parsing supports one hour. Profiles live on thermal generators as named time series and project edits into copied canonical frames, validating uniqueness, alignment, values, coverage, ownership, and source isolation before existing source-release behavior.
- The user approved selection-only resiliency policy B, superseding positive/all-zero distinctions: reject the entire formulation in `load_designed_system` before snapshots/profiles, including overrides and `attach_cem_data=False`. Shared `validate_thermal_resiliency_formulation` also protects direct baseline/outage/runner entry points. No positivity field, profile scans, or provenance remain. Legacy framework map value `ThermalFormulation` is not a planning selection and must not be passed through strict canonical Thermal validation.
- Test-first corrections had 18 expected failures before implementation. Validation verifies 97 focused cases, 289 affected regression cases (HiGHS/CBC legacy, hydro/exchanges, zonal, margins, System, parametric, and resiliency), and 14 documentation checks including both builds. A legacy generic-lookup assertion was updated for the approved registered Network default and rechecked with all focused dictionary tests. New tests pass Ruff; production diagnostic comparison against HEAD adds zero Ruff/ty findings (changed-source baseline: 140 Ruff / 123 ty diagnostics; current: 127 / 123). Module-level missing-docstring diagnostics are compared independently of the first import's text. The installed anyio/pytest deprecation warning remains unrelated.
- Isolated annual thermal construction with H=8760, K=10 and tracemalloc: 87,600 parameters; 0 / 4,380 / 87,600 floor rows at 0% / 5% / 100% density. Floor construction took 0.278 / 0.318 / 0.984 seconds; complete thermal construction 2.323 / 2.231 / 3.019 seconds; peaks 59.9 / 59.8 / 93.1 MiB. These are local thermal-builder measurements, not full-model/solver performance claims. No sparse index/cache is justified for this bounded implementation.
- No checked-in dataset changes, commits, pushes, or PR creation. Minimum-dispatch resiliency, one-point System time-series storage, and dedicated multi-column thermal-profile sweeps remain explicitly unsupported.

## Direct Storage Capacity Contributions (#98, 2026-11-02)

- The user explicitly superseded issue #97's storage-award/Expression contract: use nonnegative `reserves.storage_capacity_contribution[h,j]` directly in capability, installed-discharge-power, and beginning-SOC inequalities. No baseline PC/PD terms, activated-output Expression, defining equality, or upward-only lower bound remain. The fixed one-hour duration, square-root discharge efficiency, cyclic beginning SOC, scheduled zonal net imports, exact opt-in/scalar spelling, and disabled behavior are unchanged.
- This is credited planning capacity, not scheduled discharge or an operating-reserve award. Do not separately credit charge interruption or add charging to gross demand. For feasible baseline operation, `max(contribution, PD-PC)` fits the old activated-output envelope and only helps capability; conversely, clipping an old negative activated output to zero gives feasible credited capacity. This establishes projected planning equivalence, not identical auxiliary values. Reserve costs, repeated activation, or new dispatch coupling would require reassessment.
- The production module shrank from 179 to 168 physical lines, retaining one variable and two storage bounds per hour/technology while eliminating one indexed Expression and repeated dispatch coefficients. No measured solve-time or memory improvement is claimed.
- TDD: nine replacement cases failed first, then passed. Final reserve/hydro/System-adapter suites: 73 passed in 265.59 seconds, with 100% reserves statement coverage; the preceding regression run additionally passed all 44 unchanged hydro/network/disabled-legacy cases. Fourteen documentation checks passed, including both builds. Focused Ruff and production/hydro-test ty pass; the pre-existing anyio/pytest warning remains unrelated. Native macOS validation remains a CI gate.
- The changed CBC basis exposed eight-significant-digit solution serialization: monthly hydro sums to 4,810,408.0979 MWh against a 4,810,408 MWh budget. The former 2e-8 relative estimate was not a guaranteed rounding bound. Corrected only the reserve-enabled CBC serialization allowance to the mathematically justified 0.5 * 10**-7 = 5e-8; direct hourly capability/storage checks, objective/capacity references, disabled tests, and source datasets remain unchanged. The isolated CBC recheck and complete final suites pass.
- Updated NumPy equation docstrings, mathematical/input/API documentation, adapter checks, and ignored local example-script guidance. The API reference identifies migration from the retired internal award/Expression to the contribution variable; public signatures and result/export schemas are unchanged. Keep ignored personal scripts and untracked design plans local rather than publishing unrelated files.

## Model Docstring Equation Audit (2026-11-02)

- Audited all 13 modules under `src/sdom/models`: 94 functions (including two nested rules), of which 55 initially lacked docstrings. All now have NumPy-style parameter documentation; equation-bearing rules have 63 display-math blocks with symbol definitions, units, and boundary/selection details. Use raw docstrings for LaTeX to preserve commands such as `\nu`, `\alpha`, and `\begin`.
- Document actual behavior rather than idealizing it: generic CAPEX is unannualized until its caller applies FCR; hydro budget equalities do not apply alpha; storage cycle allowances are not prorated for short horizons; baseline SOC wraps cyclically; storage VOM applies only to discharge; external trade sign gating uses gross demand/export capacity, not net-load magnitude; network reporting expressions are signed, not clipped. The legacy `GenCC` thermal helper and aggregate resiliency constraints are distinct from current thermal expression construction and the outage evaluator.
- Expanded the generated model API reference to include all 13 modules and private helpers where their equations are defined. Verified all 92 top-level functions appear in the generated API page. The two nested rules are documented in source and covered by their public builders.
- Validation: 14 existing documentation tests plus the model utility doctest passed (15 total, including both documentation builds). An isolated strict Sphinx build parsed all 94 function docstrings and emitted all 63 display-math blocks as HTML with zero warnings. Ruff `D,W605` and `git diff --check` pass. Stripping only docstrings produces an identical executable AST to the pre-audit commit for every model module; no runtime behavior, signatures, or model equations changed. The pytest run reports an unrelated installed anyio/pytest deprecation warning.
- Publication was subsequently requested as sequential logical slices: shared math helpers; resource investment/dispatch; system/network/adequacy; then generated-reference wiring and these audit notes. Stage only this memory section, preserving the concurrent PR-description note and untracked plans.

## Scheduled Zonal Exchanges in Capacity Margins (2026-11-02)

- User-facing documentation uses "capacity margin", not "capability margin"; keep heading anchors and their links aligned. The terminology-only update passed all 14 documentation checks.
- The user explicitly superseded issue #97's local-only network scope with scheduled exchanges (option A): add existing signed inflow minus outflow to each area's capability LHS, crediting imports and deducting exports. Activation retains baseline flows; no additional reserve transfers, remote headroom awards, new flow variables, or external imports are introduced. Copperplate capability accounting is unchanged.
- Build per-area margin constraints after the root network variables exist, reusing the existing `area_slices` rather than rebuilding slices. The entry-point signature, opt-in/scalar validation, one-hour duration, named storage Expression, storage physics, baseline network equations, and reserves-disabled behavior remain unchanged. No variables or constraint counts are added by the exchange extension; the formulation grows from 29 to 33 executable statements.
- TDD demonstrated missing signed-flow effects and infeasibility of a demand-only zero-margin importer before implementation. Six focused cases now verify forward/reverse/zero flow, export deductions and system-wide cancellation, empty line sets, feasible scheduled imports at zero margin, and infeasible positive margin without local headroom even when transmission is uncongested. Use at least two hours in these cyclic-SOC fixtures; singleton ordered-set `prevw` triggered a pre-existing Pyomo division-by-zero behavior and is outside this change.
- Updated the independent hourly physics checker, published mathematical/input/API docs, and tagged design analysis. The old draft issue specification is marked historical rather than silently rewriting its original local-only contract. Reverified that the 168-hour 4% daily-budget case still has HiGHS dual bound 8,227,095,540.7725115; it is not an exact optimum. The changed MIP search takes longer (focused complete case passed in 160.88 seconds); do not infer a better solve runtime merely from unchanged model size.
- Validation: 117 reserve/hydro/network/disabled-legacy/adapter regressions passed in 463.42 seconds; 14 documentation checks passed, including both builds; formulation statement coverage 100%. Focused Ruff and production/hydro-test ty checks pass. The isolated physics fixture has 18 pre-existing ty diagnostics, verified identical against committed code via SARIF; zero new diagnostics. Native macOS still requires CI. Set `UV_NO_SYNC=true` during documentation tests so nested make/uv commands do not prune optional adapters from the shared environment. No commits or pushes.

## Cross-platform Zonal Regression Assertion (#98, 2026-11-02)

- Replaced the reserve-enabled zonal test's platform-specific incumbent/capacity golden tuple with a recorded-dual-bound quality check: for finite cost C, stored lower bound L = 8,227,095,540.7725115, and the actual configured relative MIP gap g, require C >= L - 10 and C - L <= g * abs(C) + 10. This follows the solver's relative-gap definition rather than treating a near-optimal incumbent as the exact optimum. The stored bound belongs only to the unchanged 168-hour, 4% daily-budget fixture; reassess it when that mathematical case intentionally changes.
- Keep positive wind/PV/Li-Ion/CAES investment checks and the PHS/H2 zero checks, without forcing a unique build vector. All existing model counts, supply balance, hourly capability/storage/constraint residuals, and hydro-budget/CSV checks remain. Copperplate goldens, reserves-disabled tests, shared datasets, production code, dependencies, and solver stopping settings are unchanged. No extra optimization solves are added.
- TDD: 14 assertion cases initially failed before helper implementation; 17 final cases cover Windows/macOS/different-seed incumbents, zero-gap roundoff, relative-gap boundary, stricter requested gaps, non-finite costs, and out-of-bound objectives. Related reserves, hydro, adapter, and unchanged zonal daily-budget suites: 71 passed in 249.21 seconds, reserves module 100% statement coverage. Focused Ruff and ty checks pass. Native macOS execution still requires CI; the exact reported macOS objective is covered locally by the assertion unit tests.

## PR #98 Failure Investigation (2026-11-02)

- The reserve-enabled 168-hour zonal hydro regression asserts cost within absolute 10 and capacities within 0.01, but its shared HiGHS configuration uses the public default `mip_rel_gap=0.002`. The Windows reference is an incumbent, not a certified exact optimum: seed 0 produces cost 8,231,806,786.052223, dual bound 8,227,095,540.7725115, gap 0.0572322%; seed 1 produces cost 8,236,975,423.957031, the same dual bound, gap 0.1199455%. Both return `optimal` within the configured tolerance and satisfy all hourly constraint/capability/storage checks. This demonstrates that strict incumbent/capacity goldens are incompatible with this stopping criterion; do not simply widen assertions or describe the reference as the global optimum.
- Direct REST logs for macOS Python 3.11/3.12/3.13 all show cost 8,240,782,598.617803 with HiGHS 1.15.1. NumPy differs between Python 3.11 and newer versions but the failing objective is identical. A tighter `mip_rel_gap=1e-10` diagnostic reached its explicit 120-second limit with a feasible incumbent and a nonzero gap; it did not establish a replacement optimum. The unchanged failing pytest passes on Windows (82.83 seconds). No production or test assertions were changed during investigation.
- The reported local Arrow failure does not reproduce in a fresh uv process: the full-chain resiliency test and seven persistence tests pass together with pandas 2.3.3/PyArrow 24.0.0. A controlled subprocess reproduces the exact `ArrowKeyError` by importing pandas while PyArrow is unavailable, then making PyArrow 24 available without restarting. Cached `pandas.compat.pa_version_under14p1=True` incorrectly selects pandas' legacy security patch, which unregisters the absent `arrow.py_extension_type`. This is a demonstrated mechanism, not confirmation of the user's original process state; obtain the original traceback/interpreter if a fresh uv run fails. Restart the interpreter after dependency installation rather than suppressing registry errors or mutating pandas compatibility flags.
- Plain `python` resolves outside the project uv environment on this host (global pandas 3.0.2, no PyArrow or pytest). Use `uv run --locked --extra infrasys pytest` and select the project interpreter in VS Code. For CI jobs with duplicate display names, `gh run view --job ... --log` returned mismatched logs; retrieve each log by `gh api repos/NatLabRockies/SDOM/actions/jobs/<job-id>/logs` and verify its Python version instead.

## Targeted uv Dependency Updates (2026-11-02)

- Updated `uv.lock` and the uv environment to pytest 9.2.0, pytest-benchmark 5.3.1, Ruff 0.17.3, ty 0.0.95, Pydantic 2.14.2, and r2x-core 0.9.0. Existing `pyproject.toml` ranges already permit all six, so no requirement-floor changes were needed. The only other lock updates are Pydantic's transitive pydantic-core 2.50.2, typing-extensions 4.16.0, and typing-inspection 0.4.4. NumPy, pandas, matplotlib, Pyomo, HiGHS, and Xpress pins are unchanged.
- Reviewed r2x-core 0.9.0 release notes (declared TabularProcessing transformations) and dependency metadata before including the pre-1.0 minor update; its Python and dependency ranges remain compatible with SDOM.
- Targeted `uv lock --upgrade-package` operations avoid unrelated upgrades. Install development/documentation groups and supported optional adapters with `uv sync --locked --extra infrasys --all-groups --inexact`. Keep `--extra infrasys` on uv-run validation commands; documentation make subprocesses may invoke uv without extras, so restore the declared extras before final environment verification.
- Pre-update adapter baseline: 29 passed. Updated focused adapter/storage/selector tests: 61 passed. Complete standard suite (`tests`, excluding benchmarks and the separately run documentation module): 632 passed, 93% total coverage and 100% reserves-module coverage. Documentation: 14 passed, including both builds. Updated benchmark-plugin I/O smoke: 2 passed. Validation host: Windows, Python 3.12.12.
- New Ruff produced exactly the same 1,050 existing repository diagnostics as the old version (zero added/removed); leave unrelated lint debt untouched. Focused reserves `ty` check, lock consistency, and installed dependency checks pass. Pytest 9.2 exposes one third-party AnyIO warning about the CallSpec2 alias being removed in pytest 10; do not suppress it or modify third-party code.

## Duration Curves and Marginal Price Plots (#94, 2026-09-22)

- `analytic_tools._duration_curves` is deliberately a result-DataFrame consumer: it does not change solver formulation, pricing, result collection, or CSV exports. `plot_results` obtains the system generation frame once, then passes it to both dispatch heatmaps and duration curves; `plot_parametric_results(..., plot_per_case=True)` inherits this automatically.
- `_prepare_duration_series` performs numeric coercion, drops non-numeric values, sorts descending, and gives every valid observation a one-based `Duration-curve position` rank. Invalid optional data logs a warning and skips only its figure.
- Copperplate price plots accept only `area_id == "copperplate"` and `pricing_status == "available"`. The price heatmap uses numeric actual hours; duplicate hours are averaged, hour gaps remain blank, incomplete trailing days are excluded, and horizons shorter than 24 hours are skipped consistently with dispatch heatmaps.
- Zonal generation duration curves use `get_system_generation_dataframe()` via the existing single-plot route. Line-flow and price figures independently rank each `line_id`/`area_id`; signed flows are intentionally unmodified. Separate `cycle` objects for colors and linestyles prevent accidental coupling when the cycles have unequal lengths.
- `plot_results()` now detects `is_zonal` and additionally writes `area_generation_stacks.png`, `area_capacity_stacks_power.png`, and `line_flow_heatmap.png`; copperplate results and legacy result-like objects without `is_zonal` remain on the standard path.
- Focused analytic and zonal plotting tests, the 60-case parametric integration suite, and documentation build tests pass.
- Empty system-generation frames emit one warning and skip only generation duration curves; independent marginal-price and zonal-flow figures remain eligible. Zonal annual generation sums MW dispatch across SDOM's fixed one-hour model periods, producing MWh, and uses a width that scales with area count.

## Zonal System-Hourly Generation Exports (#92, 2026-09-19)

- `OptimizationResults.generation_df` remains the detailed zonal frame with one row per `(Area, Hour)`. `system_generation_df` stores the one-row-per-hour aggregate and `get_system_generation_dataframe()` safely recomputes it for older pickles without that field.
- `_aggregate_zonal_generation_by_hour` is the sole aggregation path. It zero-fills sparse dispatch columns, sums all additive quantities, and derives net load from the model expression: load less solar/wind availability (`generation + curtailment`), nuclear, other renewables, and hydro. Do not sum per-area net load.
- `OutputGeneration_<case>.csv` and standard `plot_results` consume the system accessor. Zonal detail is exported separately as `OutputGenerationPerArea_<case>.csv`; copperplate behavior remains unchanged. `plot_parametric_results` inherits this via `plot_results`.

## Optional VRE Minimum Capacity (#91, 2026-09-18)

- `MinCapacity` is optional on `CapSolar` and `CapWind`; missing, blank, and NaN normalize to `0.0`, while retained rows require finite numeric `capacity` and `0 <= MinCapacity <= capacity`.
- `initialize_vre_sets` owns normalization through `validate_vre_capacity_data`, saving both `filtered_cap_*_dict` and `filtered_min_cap_*_dict`; `formulations_vre` converts the latter to a direct `capacity_fraction` lower bound only when maximum capacity is positive.
- Infrasys VRE components map `MinCapacity` to `min_active_power`; `system_to_data_dict` shallow-copies the root data dictionary and copies only global/per-area VRE capacity tables to project component minimums back. Other source frames remain shared.
- `validate_sdom_system` now validates finite, nonnegative, ordered VRE min/max component bounds. Focused #91 tests plus legacy data, zonal model, make-system, and Pyomo-builder regressions pass.

## Zonal Export/Plot Fixture Feasibility (2026-09-18)

- `tests/test_zonal_results_export_plotting.py` has a test-local copied zonal fixture that intentionally removes every optional A1 asset while retaining A1 demand and the A1/A2 line.
- Retained A2 thermal rows initially have `MinCapacity == MaxCapacity`, so their thermal expansion allowance is zero. In the helper, setting all retained A2 `MaxCapacity` values to `100_000.0` provides sufficient expansion capacity without adding A1 assets or changing installed minimum capacity.
- Both `LineCap_FT.csv` and `LineCap_TF.csv` must be scaled in the copied fixture (to `100_000.0`) so A2 can transfer its expanded dispatch to demand-only A1. `uv run pytest tests/test_zonal_results_export_plotting.py -v` passes with these fixture-only changes.

## Zonal Summary Adapter for Export and Standard Plots (#85, 2026-09-18)

- `_collect_results_zonal` now builds `OptimizationResults.summary_df` from its already-aggregated system dictionaries after per-area collection. This preserves the legacy four-column summary schema (`Metric`, `Technology`, `Run`, `Optimal Value`, `Unit`) without probing flat model components that do not exist under zonal Blocks.
- The adapter provides capacity, storage capacity, generation, demand, CAPEX/OPEX, and VRE-curtailment rows. Existing `export_results`, `plot_results`, and `plot_parametric_results` consume this schema unchanged, so no public API signatures changed.
- `tests/test_zonal_results_export_plotting.py` uses a test-local copied `Data/zonal_test` fixture that strips all optional assets from `A1`, leaving demand and transmission. It bounds solves to 24 hours and `n_cores=1` for the parametric two-value `GenMix_Target` sweep; it verifies per-case summary CSVs, donut images, and non-empty sensitivity PNGs.

## Dependency Upgrade Pre-release Validation (2026-09-18)

- Created `chore/upgrade-dependencies-v0.2.6` from clean `origin/main` at `dcedae2`; project version remains `0.2.5`.
- Python-version markers retain Python 3.11 compatibility while allowing newer Python 3.12+ packages: NumPy `2.4.6` / `2.5.3`, Sphinx `9.0.4` / `9.1.0`, sphinx-autodoc-typehints `3.6.1` / `3.13.7`, and sphinx-reports `0.10.0` / `0.11.2`.
- `uv lock --check` passes generally and with `--python 3.11` and `--python 3.12`; Python 3.13 was not installed locally. The regenerated lock resolves 109 packages.
- `uv run ruff check .`, `uv run ty check src`, the focused HiGHS optimization regression, documentation build, `uv build`, and `twine check` all pass. The full `uv run pytest` suite was attempted twice but manually stopped at the pre-existing long-running zonal daily-hydro solver test after passing 16% of 555 tests; no failure was reported.

## Result Attribute Units (#64, 2026-09-17)

- `OptimizationResults.attribute_units` is intentionally optional (`default_factory=dict`) so direct construction and legacy pickles remain compatible. `get_attribute_unit(name)` returns `None` when metadata is absent.
- Collectors populate the same canonical mapping on copperplate and zonal results: `capacity` and storage charge/discharge are `MW`; storage energy and `generation_totals` are `MWh`; `cost_breakdown` is `USD`.
- Plot helpers must use `get_attribute_unit` defensively and preserve legacy labels when metadata/accessor is unavailable. Where plotted values are scaled, title units must match the scaled values (`MWh` totals displayed as `TWh` remain labeled `TWh`).
- Existing infrasys component `Annotated[..., Unit(...), Field(...)]` annotations require no duplication. `Unit` is a factory alias, so tests should inspect against `type(Unit("MW"))`; structured `{ "value": ..., "unit": ... }` inputs validate to the numeric field value with the installed r2x-core 0.5.1 API.

---

## Zonal Capacity Expansion — Commit #13: parametric smoke test + plots deferral (2026-05-08) — **13-plan COMPLETE**

### Scope
Final commit of the 13-plan for PR #53. Two parts: (1) end-to-end `ParametricStudy` smoke test on `Data/zonal_test/` per PRD §8.2; (2) audit existing plotting modules and document deferral of zonal plotting per PRD §9.

### Files touched
- `tests/test_zonal_parametric.py` (new, 6 tests, module-scoped fixture) — single `ParametricStudy` run sweeping `scalars.GenMix_Target ∈ {0.5, 1.0}` over the 2-area zonal fixture, `n_hours=24`, `n_cores=2`, HiGHS. Asserts: (a) all scenarios optimal; (b) each result `is_zonal=True`, `areas={A1,A2}`, `lines={L_A1_A2}`; (c) `interregional_exchanges_df` matches PRD §2.4 schema with `|L|*n_hours=24` rows; (d) costs are positive/finite and the sweep produces a >1.0 spread; (e) per-worker deep-copy keeps `base_data["scalars"]` and `base_data["per_area_demand"]` pristine; (f) the multi-area `data` dict round-trips through `pickle.dumps/loads` and `copy.deepcopy`.
- `dev_guidelines/zonal_model/plots_followup.md` (new, **gitignored — local note only**) — audit table for `Plots.py` (114 LOC) + `Consolidated_plots.py` (1126 LOC). Both are standalone scripts that read `OutputSummary_*.csv`, do not import `sdom`, and are not exercised by `tests/`. New `Area` columns and `OutputInterregionalExchanges_*.csv` only appear in zonal CSVs, so legacy plot scripts cannot regress. Proposed MVP for the follow-up issue: per-area generation stack + interregional line-flow heatmap, both keyed off `OptimizationResults.area_*` and `interregional_exchanges_df`, suggested home `src/sdom/analytic_tools/_zonal.py`.

### Mutation audit (`src/sdom/parametric/mutations.py`)
Coverage went from 24% (pre-#11) to ~39% (post-#13) — adequate for the smoke-test scope. Key finding from the audit: only `_apply_scalar_mutation` propagates correctly into the zonal model build, because the zonal slice references `data["scalars"]` *by reference* in `_build_per_area_data_slice`. The other two mutations target top-level keys that the zonal slice ignores:
- `_apply_storage_factor_mutation` writes to `data["storage_data"]`, but the zonal slice consumes `data["per_area_storage"][area_id]` (independent DataFrames, not views).
- `_apply_ts_mutation` writes to `data["load_data"]` / `data["large_hydro_data"]` / etc., but the zonal slice consumes `data["per_area_demand"][area_id]` / `data["per_area_hydro"][area_id]`.
This is the **per-area parametric sweep gap** explicitly deferred in PRD §12.1. No code change is needed for #13's scope (a single global scalar suffices to prove the parametric→zonal pipeline works). When this is unlocked in a follow-up PR, the right shape is dotted/tuple keys (e.g. `("per_area_storage", "A1")` → routed to `data["per_area_storage"]["A1"]`), which would also require updating `_apply_*` to walk one level deeper.

### Key decisions / gotchas
- **Plots: pure deferral, no in-package safety guard.** Initially considered a `is_zonal`-aware crash guard in legacy plot entry points, but the audit confirmed `Plots.py` and `Consolidated_plots.py` are decoupled from the package (they read CSVs only). Legacy CSVs are bit-identical post-PR. Zero crash surface → no guard needed.
- **`dev_guidelines/zonal_model/` is gitignored** (`.gitignore:221: dev_guidelines/*`). The deferral note at `dev_guidelines/zonal_model/plots_followup.md` is a local-only artifact; the canonical record of the deferral lives here in this memory file (which is tracked).
- **`data["scalars"]` aliasing in the zonal slice was deliberate**: `_build_per_area_data_slice` does `slice_dict["scalars"] = data["scalars"]` (no copy). After the worker's `copy.deepcopy(case_dict["data"])` at the top of `_run_single_case`, every per-area slice sees the *same* mutated scalars object, which is exactly what's wanted for global parameters like `GenMix_Target`.
- **`pytest` fixture scope**: `zonal_study_run` is `scope="module"` so the parallel solve happens once and is shared across all 6 tests. `n_cores=2` keeps Windows multiprocess overhead low; the entire test file completes in ~10–11 s on this branch.
- **`assert c == c` not-NaN check** is a defensive lint-friendly idiom (avoids importing `math.isnan` for a one-liner).

### Suite status
**388 passed** (382 + 6 new), 0 failed, 2 unrelated `pytest.mark.slow` warnings. Total runtime ~5m42s. Legacy fast-path bit-identical (locked by `tests/test_zonal_legacy_regression.py`).

### Commits (local, NOT pushed)
- `11be97c` — `test(zonal,parametric): add ParametricStudy smoke test on Data/zonal_test/`
- (Part 2 has no tracked file changes — deferral is recorded in this memory file and in the PR description.)

### Follow-ups
- **13-commit plan COMPLETE.** PR #53 ready for a final review pass / push.
- Open a new issue for zonal plotting MVP (per `plots_followup.md`).
- Open a new issue for per-area parametric sweeps (PRD §12.1 — already on the deferred list).

---

## Zonal Capacity Expansion — Commit #12: dispatcher resiliency guard + finalize RoR fixture (2026-05-08)

### Scope
Two-part commit. (1) Lift the `with_resilience_constraints=True` + `Network=AreaTransportationModelNetwork` guard from inside `_initialize_model_zonal` up to the public `initialize_model` dispatcher per PRD §5.8 — so callers fail fast before any zonal Block construction runs. (2) Finalize `Data/zonal_test/` as the canonical RoR-only fixture per the locked 2026-05-08 decision (both areas = RunOfRiverHydro).

### Files touched
- `src/sdom/optimization_main.py` — added the resiliency-AT guard right between the legacy fast-path branch and the AT zonal-dispatch branch in `initialize_model`. The same guard remains as a defensive copy at the top of `_initialize_model_zonal` so direct callers of the private helper still get the traceable error.
- `tests/test_zonal_resiliency_guard.py` (new, 3 tests) — (a) `monkeypatch.setattr` spy on `_initialize_model_zonal` proves the dispatcher raises BEFORE delegating; (b) sanity: legacy CopperPlate + resiliency still works (no false positive); (c) private helper retains its defensive guard.
- `scripts/build_zonal_test_fixture.py` — updated docstring with the 2026-05-08 decision rationale (option b: drop A2's `lahy_max_hourly` / `lahy_min_hourly` to satisfy global RoR while keeping inter-area heterogeneity). Also fixed an outdated `Network` row description string in the script that had drifted from the checked-in CSV.
- `tests/test_zonal_fixture_invariants.py` (new, 7 tests) — locks `Hydro=RunOfRiverFormulation`, no `lahy_max/min*.csv` files shipped, both areas carry `LargeHydro@A?@` columns in `lahy_hourly.csv`, `areas == {A1, A2}`, `Network=AreaTransportationModelNetwork`, `Imports/Exports=NotModel`.

### Key decisions / gotchas
- **Option (b) chosen** for A2's source: `no_exchange_monthly_hydro_budget_multiple_balancing_p50` (sole source providing a `lahy_hourly` file besides the RoR folder), with `lahy_max_hourly` / `lahy_min_hourly` deliberately omitted from the merged fixture so A2's hydro behaves as RoR. Caveat noted: A2's `lahy_hourly_2025.csv` was authored as a *budget profile*, not a RoR generation profile — acceptable for a test fixture whose purpose is to exercise model wiring, not power-system realism.
- **Why not option (a)** (duplicate `no_exchange_run_of_river` as A2 with renamed plant ids): would make A1 and A2 structurally identical, leaving the transportation line at zero flow at the LP optimum — less interesting as a stress test.
- **The fixture itself was already in the desired option-(b) state** from commit #4b; this commit only formalized the decision via locked invariants and updated documentation. `git diff Data/zonal_test/` after re-running the build script: empty (bit-identical).
- Hydro-budget under AT is **still not guarded** in `_initialize_model_zonal`. The fixture's RoR setting is now locked by `test_zonal_fixture_invariants.py`, so this latent risk is contained — but if a future zonal fixture lands with `Hydro=MonthlyHydroBudget` or `DailyHydroBudget`, add an explicit guard analogous to the resiliency one.
- The pre-existing `test_resiliency_under_zonal_raises_not_implemented` in `tests/test_zonal_model_build.py` continues to pass unchanged because it goes through the public `initialize_model` dispatcher — which now raises one stack-frame earlier.

### Suite status
372 → 375 (after Part 1) → **382 passed** (after Part 2). Legacy fast-path bit-identical. Two `pytest.mark.slow` warnings unrelated.

### Commits (local, NOT pushed)
- `74af529` — `feat(zonal): lift resiliency+AT NotImplementedError to dispatcher`
- `e738d7f` — `test(zonal): finalize Data/zonal_test/ as RoR-only fixture (option b)`

### Follow-ups
- Commit #13: `feat(parametric,plots): zonal smoke test and optional zonal plots` (last in the 13-commit plan).
- If a non-RoR zonal fixture ever lands, add an explicit hydro-budget-under-AT guard alongside the resiliency one.

---

## Zonal Capacity Expansion — Commit #11: emit `OutputInterregionalExchanges_{case}.csv` (2026-05-09)

### Scope
Wire CSV emission for the zonal interregional-exchanges DataFrame populated in commit #10. Pure additive write: extend `_export_from_results_object` in `io_manager.py`; no behavior change on the legacy path or when the DataFrame is empty.

### Files
- `src/sdom/io_manager.py` — appended a 7-line block to `_export_from_results_object` after the installed-plants emission. Uses `getattr(results, "interregional_exchanges_df", None)` (defensive against older pickled `OptimizationResults` objects without the field) and writes `OutputInterregionalExchanges_{case}.csv` only if the DataFrame is non-empty. Also added a 7-line block to the `export_results` docstring documenting the new output file (PRD §2.4 schema, row count `|L| * n_hours`, conditional on Network=AreaTransportationModelNetwork).
- `tests/test_zonal_io_export.py` (new) — 3 tests using module-scoped HiGHS fixtures (skipped if HiGHS missing). One zonal solve + export round-trip (schema + row count = `|L| * n_hours`), one legacy solve assertion that the file is NOT emitted (and `OutputGeneration_*.csv` IS), one pure-Python test that constructs `OptimizationResults()` (default empty `interregional_exchanges_df`) and asserts no file is written.

### Key decisions
- **Did NOT touch `_export_from_model_legacy`.** The legacy path is for callers that pass a raw model object instead of `OptimizationResults`; under the zonal/Block model that legacy export already emits broken output (flat lookups like `model.thermal.*`), and the orchestrator-locked scope is "legacy export path unchanged." All zonal callers must use `OptimizationResults`-based export.
- **Used `getattr(results, "interregional_exchanges_df", None)`** instead of direct attribute access so that older pickled `OptimizationResults` (pre-#10) loaded by users would not raise `AttributeError` during export. The `is not None and not df.empty` guard then matches the dataclass default (`pd.DataFrame()`).
- **Test for empty case uses the dataclass default**, not a zonal solve with empty lines. Faster (no HiGHS required for that test) and exercises exactly the empty-DataFrame guard. Combined with the legacy-solve test, both "DataFrame is empty" code paths are covered (default vs. legacy collector).
- **Module-scoped HiGHS fixtures duplicate the pattern in `test_zonal_results.py`** rather than importing from there (cross-test imports are fragile in pytest collection). Each test file remains self-contained.
- **PRD §2.4 column order is enforced**: test asserts `list(df.columns) == PRD_2_4_COLUMNS` (not just set equality). The collector in #10 builds the columns in this order so this is a tight contract.
- **`export_results` docstring update** adds the new output to the existing `Output Files` section. NumPy docstring style retained; no other doc files touched (per orchestrator scope).

### Patterns / gotchas
- `pd.read_csv` round-trips `flow_signed_MW`/`flow_FT_MW` as float64 even though the in-memory DataFrame already had floats — no schema drift to worry about.
- `tmp_path` (pytest builtin) is the right scratch dir; `export_results` calls `os.makedirs(output_dir, exist_ok=True)` so an empty `tmp_path` works directly.
- The `case` param is interpolated into filenames as-is — using a unique case per test (`"zonal_export_test"`, `"legacy_export_test"`, `"empty_case"`) avoids any cross-test contamination even though `tmp_path` is per-test.
- HiGHS fixture cost: ~2.5s per zonal solve. Module-scoped sharing with `test_zonal_results.py` is not possible across files (pytest fixtures are file-local unless conftest-promoted), so this commit incurs a duplicate ~2.5s solve. Acceptable; conftest promotion would be a wider refactor.

### Test counts
- New file: 3 tests, all green.
- Full suite: **369 → 372 passed**, 0 failed in 213s.

### Commit
- SHA: `a57f65b` on `sm/zonal_model`. Not pushed.

### Open items for #12
- Build a second copy of `Data/zonal_test/` with both areas using the RunOfRiver-compatible source (A1 = `no_exchange_run_of_river` already; A2 needs to come from a different RoR-compatible folder per user decision 2026-05-08). Current canonical fixture has A2 from the monthly hydro budget folder which leaves a latent risk under hydro=RoR.
- Add an explicit `NotImplementedError` guard for `resiliency=True + Network=AT` in the dispatcher (currently raised inside `_initialize_model_zonal`; surface earlier).

---

## Zonal Capacity Expansion — Commit #10: zonal results collector (2026-05-09)

### Scope
Make `collect_results_from_model` zonal-aware. Add new optional fields to `OptimizationResults` (per PRD §6.1) plus `interregional_exchanges_df` (PRD §2.4). Legacy collector body left **literally untouched** for bit-identical regression.

### Files
- `src/sdom/results.py` — added 13 new fields to `OptimizationResults`; refactored `collect_results_from_model` into a thin dispatcher (`hasattr(model, "A") and hasattr(model, "area")` → zonal). Legacy logic moved verbatim into `_collect_results_copperplate`. New helpers: `_collect_host_metrics(host, hours, *, case_name)` (parametric over `host` — mirrors legacy collection on any block exposing `pv`/`wind`/`thermal`/`storage`/`hydro`/`demand`/`nuclear`/`other_renewables`), `_merge_dict_sum` (recursive scalar dict aggregator), `_build_interregional_exchanges_df` (PRD §2.4 schema), `_collect_results_zonal`. Imported `numpy as np` and `pyomo.environ.value`.
- `tests/test_zonal_results.py` (new) — 7 tests: dataclass defaults, legacy isolation, areas/lines population, per-area DataFrame shapes (24-row each + 48-row top-level with `Area` column at pos 0), interregional schema (PRD §2.4), `total_cost == pyo.value(model.Obj.expr)`, pickle roundtrip for legacy + zonal.
- `docs/source/api/_autosummary/sdom.OptimizationResults.rst` — autogenerated update reflecting the new attributes (committed alongside the code change).

### Key decisions
- **Did NOT extract a single shared `_collect_host_metrics` for both legacy and zonal paths.** The orchestrator allowed it but bit-identical legacy behavior is locked by `tests/test_zonal_legacy_regression.py`; the safest path is to leave the legacy collector untouched (`_collect_results_copperplate` is the verbatim historical body). The new `_collect_host_metrics` is **only used by the zonal path**, where its `hasattr(host, "imports")` guards are necessary because zonal area blocks intentionally omit `add_imports_exports_cost_expressions`.
- **Top-level `summary_df` left empty under zonal** (with INFO log). Per-area summaries live in `area_summary_df` and are built by reusing `_build_summary_dataframe(area_block, per_area_results, storage_tech_list)` — the helper only touches host sub-blocks (`storage`, `demand`, `imports`/`exports` guarded by hasattr, `pv`, `wind`, `h`) which are all available on the area block. Per-area `total_cost` is computed as the sum of cost-breakdown components (capex+power_capex+energy_capex+fom+vom+fuel+imports−exports). System-level zonal summary deferred.
- **Top-level `generation_df`/`storage_df`/`thermal_generation_df`/`installed_plants_df` get an `Area` column** prepended at the position the orchestrator specified: pos 0 for `generation_df`, after `Hour` for storage/thermal, after `Plant ID` for installed_plants.
- **NaN-safe utilization in `_build_interregional_exchanges_df`**: used `np.where(cap > 0, flow / cap, np.nan)` with a guarded denominator (`np.where(cap>0, cap, 1.0)`) to avoid divide-by-zero warnings before masking.
- **`flow_FT_MW = max(f, 0)` / `flow_TF_MW = max(-f, 0)`** computed in Python at collection time (PRD §2.4). Verified `flow_FT - flow_TF == flow_signed` to within 1e-9 and `flow_FT * flow_TF <= 1e-9` (LP optimum).
- **Pickle roundtrip explicitly tested.** The new fields are all `dict[str, dict|pd.DataFrame]` / `list[dict]` / `pd.DataFrame` — all natively pickleable.

### Patterns / gotchas
- **`add_imports_exports_cost_expressions` is NOT called on area blocks under zonal** (see `_build_one_area` — intentional). So `area_block.imports.total_cost_expr` does not exist. The collector must guard with `hasattr(host.imports, "total_cost_expr")`. Same for `host.imports.variable` (variables only created if formulation != NotModel).
- **`get_default_solver_config_dict(solver_name="highs")`** routes to the `appsi_highs` solver name internally. For tests, override `solve_keywords` to silence output: `tee=False, report_timing=False, keepfiles=False`.
- **`run_solver` already does the right thing on zonal models** because the dispatcher in `collect_results_from_model` detects `hasattr(model, "A") and hasattr(model, "area")` and routes to `_collect_results_zonal`. No changes to `run_solver` were needed.
- **`pyo.value(model.line_from[l])`** must be called at collection time to get the string area id; the Param object itself is not directly comparable to a string in tests.
- **Existing zonal build tests (`tests/test_zonal_model_build.py`) were left unchanged** — they call `solver.solve(...)` directly and don't exercise `run_solver`. The new `tests/test_zonal_results.py` exercises the full `run_solver` → `collect_results_from_model` path end-to-end. Cleaner than mixing the two concerns in one file.

### Test counts
- New file: 7 tests, all green.
- Full suite: **362 → 369 passed**, 0 failed in 505s.

### Commit
- SHA: `53ec7d3` on `sm/zonal_model`. Not pushed.

### Open items for #11
- CSV emission for `interregional_exchanges.csv` lives in `_export_from_results_object` (`src/sdom/io_manager.py:1567`). Pattern: `if not results.interregional_exchanges_df.empty: results.interregional_exchanges_df.to_csv(os.path.join(output_dir, f"OutputInterregionalExchanges_{case}.csv"), index=False)`. Per-area CSVs (`OutputGeneration_{case}_{area}.csv` etc.) are also a candidate but not yet specified in the PRD.
- System-level zonal `summary_df` (currently empty) — would require adapting `_build_summary_dataframe` to take pre-aggregated dicts instead of probing `model.storage` directly.

---

## Zonal Capacity Expansion — Commit #9b: per-area Block dispatch + zonal solve (2026-05-09)

### Scope
Wire the AreaTransportationModelNetwork branch of `initialize_model`. Reuse 100 % of the legacy `add_*` builders by feeding each one a per-area `data_slice` shaped like the legacy `data` dict — **zero builder signature changes** (Option B implemented as a slice-shim, not a rewrite).

### Files
- `src/sdom/optimization_main.py` — new helpers `_build_per_area_data_slice` (mirrors legacy schema from `per_area_*` views; truncates timeseries to `n_hours`), `_add_area_subblocks`, `_build_one_area`, `_add_zonal_supply_balance`, `_add_zonal_genmix_constraint`, `_zonal_objective_rule`, `_initialize_model_zonal`. Dispatcher routes AT → `_initialize_model_zonal`; unknown Network → `ValueError`.
- `tests/test_zonal_model_build.py` — replaced #9a stubs with 8 tests (area set + sub-blocks; signed-flow Reals + capacity Constraint counts; per-area `SupplyBalance` + top-level `GenMix_Share`; HiGHS optimal solve with flow bounds; numerical balance residual <1e-3; `NotImplementedError` guards for resiliency-AT and Imports-AT).

### Key decisions
- **Option B = data-slice shim**, not builder refactor: each per-area slice is a dict with the same keys legacy callers expect (`load_data`, `cap_solar`, `cap_wind`, `storage_data`, `thermal_data`, `hydro_data`, formulations DataFrame, etc.) populated from `data["per_area_*"][a]`. All `add_*` functions stay untouched — Pyomo's `host` parameter convention from #7 already lets them attach to either the model or an area block.
- **`model.h` is built fresh at top level**, not aliased from a child block. Pyomo raises `RuntimeError("Re-assigning the component 'h' from block 'area[A1]' to block 'SDOM_Model'")` if you try `model.h = model.area[first_area].h`. A duplicate-content `RangeSet(1, n_hours_used)` is fine — Pyomo only objects to **sharing** a Set object across parents.
- **`area_block.index()` recovers `area_id`** inside any constraint rule whose first arg is the area block (PRD §5.4 pattern). Use this when a rule needs to look up `model.L_in[a]` / `model.L_out[a]`.
- **`Z^trans = 0`** (`network_transmission_cost_rule(model)` returns 0) — placeholder until commit with explicit transmission OPEX.
- **NotImplementedError guards**: resiliency under AT and `Imports/Exports != NotModel` under AT both raise with PRD-traceable messages. Hydro-budget under AT is also unsupported (canonical fixture is RoR; slice would need extra `large_hydro_max`/`min` keys) but is not yet guarded — relies on the canonical fixture's RoR setting. Add an explicit guard if a non-RoR zonal fixture lands.
- **Tests bypass `run_solver`**: `collect_results_from_model` (`results.py:271`) does flat lookups like `model.thermal.total_installed_capacity` that don't exist on the zonal model. Commit #10 will fix the collector. For now, tests call `pyo.SolverFactory("appsi_highs").solve(model)` directly and inspect `pyo.value(...)` of leaves.

### Patterns / gotchas
- Building `data_slice["formulations"]` is just `data["formulations"]` (formulations are global per PRD §10).
- Per-area `nuclear`/`other_renewables` use scalar `alpha` × hourly `ts_parameter`; the supply-balance term is `alpha * ts_parameter[h]` (not a generation Var).
- The signed flow `f[l,h]` is over `Reals` with **no Var bounds**; capacity is enforced by `f_upper`/`f_lower` Constraint blocks (PRD §5.6 lock — preserves per-direction duals via `Suffix`).
- HiGHS reports `feasible obj=3.21e9` on the canonical 24h fixture; full solve completes in ~10s.

### Test counts
- New: 8 tests (replaced 2 #9a stubs with 8 zonal validations).
- Full suite: **356 → 362 passed**, 0 failed in 181s.

### Commit
- SHA: `2616705` on `sm/zonal_model`. Not pushed.

### Open items for #10
- Make `collect_results_from_model` zonal-aware: detect `hasattr(model, "A")` and iterate per-area sub-blocks; emit per-area columns + system totals; populate `OptimizationResults` with `interregional_exchanges` (PRD §6 / commit #11).
- Then revisit the zonal tests to swap the direct `solver.solve(...)` calls back to `run_solver(...)`.

---

## Zonal Capacity Expansion — Commit #9a: dispatcher + fast-path lock (2026-05-08)

### Scope
Split commit #9 into 9a (dispatcher + hard fast-path lock + golden-file regression) and 9b (per-area Block construction). 9a is purely structural — zero behavioral change for legacy data.

### Files
- `src/sdom/optimization_main.py` — extracted historical body of `initialize_model` verbatim into private `_initialize_model_legacy(data, *, n_hours, with_resilience_constraints, model_name)`. New `initialize_model` is a thin dispatcher: `get_network_formulation(data) == COPPER_PLATE_NETWORK and len(data["areas"]) == 1` → legacy helper; otherwise raises `NotImplementedError("...commit #9b...")`. Imported `COPPER_PLATE_NETWORK`, `AREA_TRANSPORTATION_MODEL_NETWORK`, `DEFAULT_AREA_ID`, `get_network_formulation`.
- `tests/test_zonal_legacy_regression.py` (new, 5 tests) — 4 parametrized golden-file cases (RoR 24h / Monthly 730h / Daily 168h / Daily+Imp/Exp 168h) reusing the historical objective values from existing `test_no_resiliency_*` files; plus a `monkeypatch.setattr` delegation spy that proves the dispatcher actually calls `_initialize_model_legacy`.
- `tests/test_zonal_model_build.py` (new, 2 tests) — scaffolding for #9b. Asserts `Data/zonal_test` raises `NotImplementedError` with PRD-traceable message and pins the dispatcher classification axis (`get_network_formulation` + `len(data["areas"])`).

### Key decisions
- **Public signature unchanged**: kept `n_hours` positional in `initialize_model(data, n_hours=8760, ...)` because existing tests call `initialize_model(data, n_hours=24, ...)` (still positional-compatible) and a `*` separator now would silently break callers. PRD §3.4's keyword-only example is a future cleanup, NOT this commit.
- **Helper signature uses `*`**: `_initialize_model_legacy(data, *, ...)` because it's private and exists only to be called by the dispatcher. Forces named delegation.
- **Golden values reused, not regenerated**: The legacy regression test pulls the same 4 numbers already enforced by `test_no_resiliency_optimization_cases.py`, `test_no_resiliency_hydro_budget_optimization_cases.py`, `test_no_resiliency_imp_exp_hydro_budget_optimization_cases.py`. This avoids drift — if any of those numbers change, both tests break together.
- **Tolerance `<= 10` (USD)**: matches the existing tests' tolerance. The existing tests already pass under HiGHS so the same tolerance is sufficient.
- **`NotImplementedError` message must reference PRD §5/§10 + commit #9b** so a future maintainer hitting it knows where to look.

### Patterns / gotchas
- The `monkeypatch.setattr("sdom.optimization_main._initialize_model_legacy", _spy)` pattern works because `initialize_model` references the helper by **module-qualified name** at call time (it's looked up in module globals). If we ever inlined `_initialize_model_legacy` into `initialize_model`'s closure, the spy pattern would break — keep the function module-level.
- The dispatcher uses `data.get("areas", [{"area_id": DEFAULT_AREA_ID}])` for defensive defaulting, but in practice every dict from `load_data` already has `data["areas"]` since commit #4. The default is belt-and-suspenders for callers building `data` by hand.
- Imported `AREA_TRANSPORTATION_MODEL_NETWORK` even though it's only used inside the f-string indirectly (via `network` runtime value) — kept it explicit so a reader can see both possible network values at the import site.

### Test counts
- New: 7 tests (5 + 2). All green.
- Full suite: **349 → 356 passed**, 0 failed in 167s.

### Commit
- SHA: `621db72` on `sm/zonal_model`. Not pushed.

### Open items for #9b
- Refactor every `add_*` builder in `formulations_*.py` + `initialize_sets`/`initialize_params` to accept a `data_slice` (user-locked decision B). The slice will be a derived dict where global keys (`cap_solar`, `storage_data`, `load_data`, …) point to the per-area DataFrame from `data["per_area_*"][a]`.
- Build `model.A` (top-level Set), `model.area = Block(model.A)`, then loop areas calling each builder with `host=model.area[a]` + per-area `data_slice`.
- Wire `formulations_network` (commit #8): `add_network_sets(model, lines=..., line_from=..., line_to=...)`, `add_network_parameters(model, line_cap_ft=..., line_cap_tf=...)`, `add_network_variables(model)`, `add_network_constraints(model)`, `add_network_expressions(model)`.
- Replace `formulations_system.create_supply_balance_rule` to operate on a `host` (area block) and add the `NetFlow` term: `+ sum(model.f[l,h] for l in model.L_in[a]) - sum(model.f[l,h] for l in model.L_out[a])`. The rule's first arg becomes the parent `model` (so it can reach `model.f`, `model.L_in`, `model.L_out`); the per-area `host` is captured in the closure.
- Aggregate the objective over areas: `Z = sum(Z^pv_a + Z^wind_a + ... for a in m.A) + Z^trade + Z^trans`. The cost-sub-functions (`add_vre_fixed_costs`, etc.) currently sum over `host.pv` / `host.wind` etc. — once they take `host=model.area[a]`, the area-level sum becomes `sum(add_vre_fixed_costs(model.area[a]) for a in model.A)`.
- Resiliency + AT path → `NotImplementedError` (PRD §5.8) — that's commit #12 but the guard could land in #9b's dispatcher already.

---

## Zonal Capacity Expansion — Commit #8: `formulations_network.py` (2026-05-08)

### Scope
Pure additive new module `src/sdom/models/formulations_network.py` (PRD §5.6). Not yet wired into `initialize_model` (commit #9). 9 new tests in `tests/test_zonal_formulations_network.py`. Full suite: **349 passed** (340 + 9).

### Key decisions
- **`f_FT` / `f_TF` are `Expression` of *signed* scalars** (`m.f[l,h]` and `-m.f[l,h]`), not `max(.,0)` — `max` is non-linear and would break LP-ness even in an Expression. Documented in module + function docstring that downstream reporting must clip with `max(value(...), 0.0)`. Since at the LP optimum at most one direction carries positive flow, the signed value already encodes both directions losslessly.
- **`L_in[a]` / `L_out[a]` built from precomputed Python dicts** captured in the closure, not via rules that introspect `m.line_from` / `m.line_to`. Avoids Pyomo deferred-construction ordering surprises (Param indexing inside Set rule is brittle).
- **`Var.domain` is not accessible on the indexed container**; must check on each element: `m.f[l,h].domain is pyo.Reals`. (Caught by initial test failure.)
- Used `from pyomo.environ import ...` exclusively (matches `formulations_storage.py` style closely enough).

### Solver fixture pattern (reused)
```python
def _highs():
    for name in ("appsi_highs", "highs"):
        try:
            s = pyo.SolverFactory(name)
            if s is not None and s.available(exception_flag=False):
                return s
        except Exception:
            continue
    pytest.skip("HiGHS solver not available")
```
And `m.dual = pyo.Suffix(direction=pyo.Suffix.IMPORT)` for shadow prices.

---

## Zonal Capacity Expansion — Commit #5: interconnections + line capacities (2026-05-08)

### Scope
Added `_load_interconnections`, `_load_one_line_cap`, `_load_line_capacities` helpers in `io_manager.py`; wired into `load_data` to populate `data["lines"]`, `data["line_cap_ft"]`, `data["line_cap_tf"]`. Added 3 fixture files to `Data/zonal_test/` (single line `L_A1_A2`, 8760×1 caps at 500 MW). 12 new tests in new `tests/test_zonal_io_lines.py`. Updated 1 placeholder test in `test_zonal_io_validation.py` (the AT-formulation acceptance test now uses the zonal fixture instead of the legacy folder, since AT now requires topology files).

### Files
- `src/sdom/constants.py` — added 3 entries to `INPUT_CSV_NAMES` (`interconnections`, `line_cap_ft`, `line_cap_tf`).
- `src/sdom/io_manager.py` — new helpers + wiring; conditional ERROR raised when `Network=AreaTransportationModelNetwork` but any of the 3 files is missing.
- `scripts/build_zonal_test_fixture.py` — extended (kept in sync with the on-disk fixture).
- `Data/zonal_test/{interconnections.csv, LineCap_FT.csv, LineCap_TF.csv}` — 3 new files.
- `tests/test_zonal_io_lines.py` — 12 tests.
- `tests/test_zonal_io_validation.py` — replaced `test_load_data_accepts_explicit_area_transportation` placeholder.

### Key decisions
- Empty-`lines` ⇒ return two empty `pd.DataFrame()`s for `line_cap_ft`/`tf` (not `None`). Easier for downstream model code to iterate without `None` checks.
- Validation only runs when `lines != []`. If lines empty AND files exist, the (empty-lines) case still returns DataFrames raw — but in practice this never occurs because `interconnections.csv` is the FK source.
- AT-formulation requirement check sits in `load_data` (not in helpers) so helpers stay reusable.
- Reordered line-cap columns to match `lines` order for stable downstream access.
- Fixture column header for hour index is `*Hour` (matches the other 8760-row CSVs).

### Patterns / gotchas
- `get_complete_path` returns `""`/falsy when the file is absent — use `if not path: return …`.
- `pd.DataFrame.empty` is True for both 0-rows and 0-columns; for the empty-lines return I used the no-arg constructor (no rows AND no cols).
- Negative-value detection: `(cap < 0).values.nonzero()` returns `(rows, cols)` index arrays — pick `[0]` for the first violation.
- Updating an existing test counted as "necessary" rather than "touching unrelated tests" because the orchestrator explicitly listed `test_zonal_io_validation.py` as a target file and the placeholder doc-string ("full zonal loading wires up in later commits") signaled the intent.

### Test counts
- New file: 12 tests, all green.
- Full suite: **329 passed**, 0 failed (was 317). 2 unknown-mark warnings (`pytest.mark.slow`) — pre-existing.

### Commit
- SHA: `2cb7ad9` on `sm/zonal_model`. Not pushed.

### Open items for downstream commits
- Commit #6: copper-plate aggregation fallback for |areas|>1 (still not implemented).
- Commit #9 will consume `data["lines"]`/`line_cap_*` to build the Pyomo line set + flow vars.
- Commit #12 flips `Data/zonal_test/formulations.csv` Network row to `AreaTransportationModelNetwork`.

---

## Zonal Capacity Expansion — Commit #12 partial: `Data/zonal_test/` fixture (2026-05-08)

### Scope
Built the canonical 2-area zonal CSV fixture under `Data/zonal_test/` (combining `Data/no_exchange_run_of_river/` as A1 and `Data/no_exchange_monthly_hydro_budget_multiple_balancing_p50/` as A2) and refactored `tests/test_zonal_io_per_area.py` to consume it. Skipped `interconnections.csv` / `LineCap_*.csv` (commit #5).

### Files
- `scripts/build_zonal_test_fixture.py` (new, one-shot generator).
- `Data/zonal_test/*.csv` (13 files: areas, formulations, scalars, 4 hourly, 2 cap, 2 cf, BalancingUnits, StorageData).
- `tests/test_zonal_io_per_area.py` rewritten: 19 → **27 tests** (5 parser unit + 4 legacy folder + 1 legacy CapSolar + 1 areas-default-synth + 11 zonal happy-path + 1 areas-synth-from-tags + 4 validation-error mutation).

### Locked decisions / fixture spec
- Hydro = `RunOfRiverFormulation` globally (drop A2's `lahy_max`/`lahy_min`).
- Imports/Exports = `NotModel` globally (no Import_*/Export_* templates).
- Network = `CopperPlateNetwork`. With `|areas|>1` aggregation fallback NOT yet implemented (commit #6), `load_data` still succeeds because the global keys are populated raw (tagged columns flow into `data["storage_data"]` etc.); the per-area views are clean. Tests in this file only inspect per-area views + `data["areas"]`, so initialize_model is never called.
- StorageData uses Encoding B with tagged tech columns (`Li-Ion@A1@`, …); tech ids legitimately repeat across areas because `@area_id@` disambiguates.
- No sc_gid or Plant_id collisions encountered (A1 uses integer ids + `83_GAS`/`83_Coal`; A2 uses `Nordeste` and lowercase-suffixed ids `83g`, `98g`, …). No suffixing needed.

### Patterns / gotchas
- Hybrid test strategy (locked by orchestrator): happy-path tests load `Data/zonal_test/` directly; validation-error tests `shutil.copytree` the fixture into `tmp_path/data` and mutate one CSV. Header-only mutations done via a tiny `_rewrite_csv_header(path, replacements)` helper that rewrites line 1 to avoid round-tripping a 8760-row CSV through pandas.
- `load_data` does NOT crash on tagged StorageData columns: `storage_data.loc["Coupled"]` still returns a Series and `.columns[mask]` works, populating `STORAGE_SET_J_TECHS` with tagged names. Aggregation in commit #6 will need to overwrite these globals (or de-tag them) before `initialize_model` runs.
- `compare_lists(solar_plants, solar_plants_capex)` only logs warnings — does not raise — so a 100+1 split where order matches across CFSolar/CapSolar passes silently.
- `lahy_hourly_*` is the only hydro file under RunOfRiver; `_split_wide_by_area` on `large_hydro_max`/`min` returns `({}, set())` when those globals are missing (the `data.get()` lookup yields `None`).
- Source files use `*Hour` (with leading asterisk) as the time-key column; this becomes the first column of `_split_wide_by_area` output and is preserved verbatim in every per-area slice.
- Memory-file updates remain out-of-scope of the test commit — staged the fixture, script, and test file only.

### Test counts
- File: 19 → 27 tests, all green.
- Full suite: **317 passed**, 0 failed (was 309). 2 unknown-mark warnings (`pytest.mark.slow`) — pre-existing.
- Run time ~135s.

### Commit
- SHA: `c095ecb` on `sm/zonal_model`. Not pushed.

### Open items for downstream commits
- **Commit #5** (`interconnections.csv` + `LineCap_*.csv`): the fixture is missing these intentionally; add them when topology lands.
- **Commit #6** (aggregation fallback): `data["storage_data"]` columns are tagged in the zonal_test fixture today. Aggregation must either de-tag (`Li-Ion@A1@` → `Li-Ion`) or overwrite globals from `per_area_storage`. Same caveat for `STORAGE_SET_J_TECHS`/`STORAGE_SET_B_TECHS`.
- The fixture's `scalars.csv` is taken from A1 verbatim; A2 has `FCR_GasCC`, `LifeTimeGasCC`, different `GenMix_Target`/`AlphaNuclear`. Document or reconcile when scalars become per-area.

---

## Zonal Capacity Expansion — Commit #4 (per-area io_manager) (2026-05-08)

### Scope
Implemented `feat(io): support area_id column and zonal CSV layout` (PR #53, branch `sm/zonal_model`). Adds the per-device parsing layer for the hybrid encoding (Encoding A row-oriented `area_id` column / Encoding B wide-CSV `@area_id@` header tag) without touching topology / LineCap / aggregation (commits #5–#6).

### Files modified
- `src/sdom/io_manager.py` — added `_parse_area_tagged_header`, `_split_wide_by_area`, `_split_row_by_area`, `_split_cf_by_plant_area`, `_combine_per_area_imp_exp`, `_load_areas`, `_validate_observed_areas`, `_augment_with_per_area_views`. Hooked the augmenter as the last step of `load_data`. Imported `re`, `DEFAULT_AREA_ID`, `AREA_TAG_DELIMITER`, `get_complete_path`.
- `tests/test_zonal_io_per_area.py` (new) — 19 tests covering parser unit behaviour, legacy folder per-area defaults, pickle/deepcopy survivability, zonal wide/row splits, and all PRD §4.5 validation rules.

### Key learnings / gotchas
- **`Data_BalancingUnits.csv` is row-oriented today**, despite the PRD §2.3 example showing it as Encoding B. Treated it as Encoding A (optional `area_id` column) keyed on `Plant_id` — documented as an intentional deviation in the function docstring. Revisit when the long-format migration lands.
- **Avoid pandas fragmentation warnings**: building a per-area DataFrame via repeated `df[col] = ...` insertions triggers `PerformanceWarning`. Group source columns by area first, then assemble each per-area frame in a single `df[[key, *cols]].rename(columns=...).copy()` call.
- **`StorageData.csv` is read with `index_col=0`**, so `_split_wide_by_area` won't accept it directly. Reset/restore the index before/after splitting (the property index becomes the first column for parsing, then is re-set on each per-area slice).
- **CRLF-vs-LF normalization noise** during `git commit` shows inflated insertion/deletion counts. The persisted diff (`git show --stat HEAD`) is the authoritative number. For this commit: real diff is +831 / -1 across 2 files.
- **`get_complete_path`** is the right helper for soft-matching CSV filenames (handles year-suffixed filenames like `Load_hourly_2050.csv`). Don't hard-code basenames in zonal helpers.
- **Picklability**: keep the new `data` keys as plain `dict[str, pd.DataFrame|pd.Series]`; verified with `pickle.dumps` + `copy.deepcopy` so the parametric deepcopy path stays safe.

### Test counts
- New: **19** in `tests/test_zonal_io_per_area.py`.
- Input-data + zonal regression bucket: **50 passed** (10 + 2 + 2 + 11 + 6 + 19).
- Full suite: **309 passed, 0 failed, 0 skipped** in 307s.

### Commit
- SHA: `964cd45` on `sm/zonal_model`. Not pushed.

### Open items / blockers for downstream commits
- **Commit #5** (`interconnections.csv`, `LineCap_FT/TF.csv`, `_load_topology`, `_load_line_capacities`): nothing in this commit constrains it; the `data["areas"]` and per-area dicts are already in place to validate FK references.
- **Commit #6** (aggregation fallback): the per-area views are the natural input. Existing global keys (`load_data`, `cap_solar`, …) are still loaded by the legacy path and remain intact for legacy folders, so aggregation can either (a) overwrite globals from the per-area dicts when zonal+CopperPlate, or (b) re-derive them via concatenation. Recommend (a) for clarity.
- **PRD §2.3 Data_BalancingUnits Encoding B example** is currently inconsistent with the actual row-oriented file. Either migrate the file format in a later commit or correct the PRD.
- `uv.lock` had pre-existing dirty state on the workspace (added `contourpy` etc.); deliberately NOT staged in this commit.

---

## Zonal Capacity Expansion — Phase 2 PRD (2026-05-07)

### Scope
Authored the Product Requirements Document at `dev_guidelines/zonal_model/PRD.md` based on the locked math model in `dev_guidelines/zonal_model/math_model.md`. Documentation only — no source code changes.

### Key design decisions (locked in PRD)
- **`Network` row in `formulations.csv`**: `CopperPlateNetwork` (default if missing) vs `AreaTransportationModelNetwork`. New `VALID_NETWORK_FORMULATIONS_TO_DESCRIPTION_MAP` constant.
- **Single signed flow `m.f[L, H] in Reals`** with asymmetric two-sided bounds via `Var(bounds=…)`. No bidirectional flow possible by construction. `f_FT`/`f_TF` are derived **post-solve only**, not decision variables.
- **Per-area `Block` architecture** (`m.area[a]`) mirroring today's sub-block structure (`pv`, `wind`, `thermal`, `storage`, `hydro`, `imports`, `exports`, `demand`, `nuclear`, `other_renewables`).
- **Legacy single-area fast path** preserved: when `|A|=1` and `Network=CopperPlateNetwork`, build directly on `m.*` (no area-block indirection) → guarantees zero perf regression. Golden-file regression test enforces objective-value identity.
- **System-wide expression names preserved** (`m.total_pv_generation`, etc.) so existing CSVs/plots don't break. Per-area mirrors get an `_by_area` suffix or live inside `m.area[a]`.
- **Single-folder + optional `area_id` column** chosen over per-area subfolders. Wide CSVs use `<area_id>__<entity>` namespaced columns; long CSVs gain `area_id` column. Legacy data with neither falls into synthetic `area_id="default"`.
- **Aggregation fallback** (zonal data + `CopperPlateNetwork`): sum demands/capacities; capacity-weighted average of import/export prices; emit `WARNING`s.
- **`io_manager.load_data` refactor**: split into private stages (`_load_formulations`, `_load_areas`, `_load_topology`, `_load_per_area_devices`, `_aggregate_to_single_area`, `_validate`); returned `data: dict` keeps every existing key and adds `areas`, `lines`, `line_cap_ft`, `line_cap_tf`, `per_area_*` views.
- **`formulations_*.py` refactor pattern**: change first arg from `model` to `host` (either top-level model or area block). Most modules already access sub-blocks (`model.pv.*`) so the change is mechanical. Pre-implementation audit required (§5.4 of PRD).
- **New module `formulations_network.py`**: holds `add_network_parameters`, `add_network_variables`, `add_network_expressions` (`Z_trans=0` placeholder reserved for future transmission-investment work).
- **`formulations_system.create_supply_balance_rule`** becomes per-area; legacy 2-arg signature kept as a shim.
- **`OptimizationResults`** gains optional `area_generation_df: dict[str, pd.DataFrame]`, `area_storage_df`, `area_installed_plants_df`, `interregional_exchanges_df`. All existing fields stay.
- **New output CSV**: `interregional_exchanges.csv` with `Hour, line_id, from_area, to_area, f, f_FT, f_TF, capacity_FT, capacity_TF, utilization_FT, utilization_TF`.
- **Test dataset**: `Data/zonal_test/` combining `Data/no_exchange_run_of_river/` (a1) + `Data/no_exchange_monthly_hydro_budget_multiple_balancing_p50/` (a2). Hydro stays global (`MonthlyBudgetFormulation`); a1 budget bounds set equal to degenerate to RoR-equivalent.
- **Resiliency under zonal**: deferred. `with_resilience_constraints=True` + `Network=AreaTransportationModelNetwork` should raise `NotImplementedError` until follow-up PRD lands.

### Decisions deferred to user/orchestrator
- Per-area $\tau_a$ targets (math reserved, impl deferred).
- Per-area formulation choices (e.g. RoR in a1, MonthlyBudget in a2) — out of scope.
- Wide-CSV namespace separator (`__` proposed).
- Per-area parametric sweeps (basic path documented; full impl can defer).
- Output CSV name (`interregional_exchanges.csv` proposed).

### Patterns to apply in Phase 3
- When refactoring `formulations_*.py`, unit-test each function with both `host=model` and `host=model.area[a]` to catch hidden coupling.
- Picklability audit: `data` must remain pure DataFrames/lists/dicts; no Pyomo objects (parametric workers deepcopy `data`, rebuild model).
- Plot helpers should short-circuit on empty `area_generation_df` so they remain safe to call unconditionally from `_single.plot_results`.

---

## Resiliency Module - Phase 7 (2026-05-05)

### Scope
Top-level convenience `evaluate_resiliency` (Deliverable A) + end-to-end PGnE integration test (Deliverable B). Final implementation phase; only documentation remains.

### Files created/modified
- `src/sdom/resiliency/evaluate.py` (new) — `evaluate_resiliency(snapshot_dir, *, inputs_dir, outage_spec, ...)` chains `load_designed_system → build_baseline_dispatch → run_baseline_dispatch → run_resiliency_evaluation`. Pure pass-through; no defaults overridden beyond mirroring downstream APIs.
- `src/sdom/resiliency/__init__.py` — re-export `evaluate_resiliency`.
- `src/sdom/__init__.py` — top-level re-export of `evaluate_resiliency` (per plan §2: explicit re-exports only, no side effects).
- `tests/test_resiliency_evaluate.py` (4 tests) — synthetic + kwargs pass-through + default/explicit hours subset.
- `tests/test_resiliency_integration.py` (1 slow test) — real PGnE 24h chain end-to-end (load → dispatch → eval → metrics → save/load → plot).

### Patterns established
- **Top-level convenience helpers stay thin**: `evaluate_resiliency` is a 4-call pass-through. No new defaults, no parameter renames; mirrors downstream signatures so behaviour is identical to the manual chain.
- **Monkeypatch downstream calls in evaluate-module namespace**: tests substitute `evaluate_module.load_designed_system` / `build_baseline_dispatch` / `run_baseline_dispatch` / `run_resiliency_evaluation` (via `monkeypatch.setattr(evaluate_module, ...)`). The `evaluate.py` module imports these by name at module top so monkeypatching that name redirects all subsequent calls — same pattern Phase 5 used for `runner._build_outage_dispatch`.
- **Synthetic tests skip CSV materialization**: writing the ~15 CSVs that `load_designed_system` requires would dominate the test. Patching the loader to return a synthetic `DesignedSystem` is a pragmatic deviation; the real CSV path is exercised exactly once in the integration test (which is the more meaningful assertion).
- **Integration test guards**: triple skipif (HiGHS missing / data dir missing / pyarrow missing via `importorskip` for the persistence step only). Test still runs in default `pytest` invocation despite `@pytest.mark.slow` (no `--strict-markers`; warning is benign).
- **Restore round-trip equality**: compare metric scalars individually with `pytest.approx(..., nan_ok=True)`; `n_hours_evaluated`/`n_errors` are ints so compared exactly. Saved JSON only carries aggregate metrics + a few metadata keys; the OutageSpec object itself is dropped on load (Phase 6 design).

### Gotchas
- `Axes` import path: `matplotlib.axes.Axes` (not `matplotlib.pyplot.Axes`).
- Force `matplotlib.use("Agg")` BEFORE `import pyplot` to keep CI headless.
- `OutageSpec(outaged_assets={"balancing_units": "all"})` is valid even when `thermal_caps == {}` — string "all" passes both `__post_init__` and `validate()`.
- `pytest.mark.slow` is unregistered → emits `PytestUnknownMarkWarning`. Acceptable; matches the rest of the suite.
- The synthetic test runs 24 anchor hours in serial (n_workers=1); each is a tiny LP so the whole file completes in ~2s.

### Final public-API surface (`src/sdom/resiliency/__init__.py` `__all__`)
`BaselineDispatchResults, BaselineState, DesignedSystem, MUST_RUN_COMPONENTS, OutageSpec, ResiliencyResults, VALID_COMPONENTS, add_imports_with_demand_charges, build_baseline_dispatch, build_outage_dispatch, evaluate_resiliency, load_designed_system, plot_metric_distribution, run_baseline_dispatch, run_resiliency_evaluation`.

### Test counts
- New file `tests/test_resiliency_evaluate.py`: **4 passed**.
- New file `tests/test_resiliency_integration.py`: **1 passed**.
- Full suite (deselecting xpress-only file): **260 passed, 9 deselected** in 242s. Zero regressions.

### Open issues for documentation phase
- `docs/user-guide/resiliency.md`: add quickstart that uses `evaluate_resiliency` (single call) instead of the four-step manual chain.
- API reference autodoc must include the new `evaluate.py` module.
- Plan §11 (examples) — wire a notebook or `examples/` snippet showing `evaluate_resiliency` + `plot_metric_distribution`.
- `pytest.mark.slow` could be registered in `pyproject.toml` `[tool.pytest.ini_options].markers` to silence the warning; not done here to keep this phase additive.

---

## Resiliency Module — Phase 1 (2026-05-05)

### Scope
Additive-only data loader + system-state dataclasses under `src/sdom/resiliency/`. No edits to `src/sdom/models/`.

### Files created
- `src/sdom/resiliency/__init__.py` — re-exports `DesignedSystem`, `BaselineState`, `load_designed_system`.
- `src/sdom/resiliency/system_state.py` — frozen=False dataclasses with `pd.Series`/`pd.DataFrame` fields defaulting to `None`.
- `src/sdom/resiliency/data_loader.py` — `load_designed_system(snapshot_dir, *, inputs_dir, year=2030, scenario_id=1, formulation_overrides=None)` plus private helpers.
- `tests/test_resiliency_data_loader.py` — 27 cases (TDD).

### Data-format gotchas
- Snapshot CSVs use column `Scenario` (NOT `Run`) for the 3MW_PGnE dataset; loader sniffs both.
- Snapshot files containing `Phase1` in the name must be excluded from glob discovery.
- `OutputSelectedVRE_*.csv` ships with header `"Selection "` (trailing space) — strip column whitespace.
- Hourly input CSVs use `*Hour` as the index column — strip the leading `*`.
- `fixed_dem_charges.csv` / `var_dem_charges.csv` have NO year suffix.
- `Data_Balancing_units_{year}.csv` lacks a Technology column → aggregate via `mean()` (HeatRate/FuelCost/VOM); documented in docstring.
- `StorageData_{year}.csv` is parameter-indexed (rows = P_Capex/Eff/FOM/VOM/...); read with `index_col=0`.

### Patterns established
- Hybrid scenario resolution helper `_filter_scenario(df, scenario_id, file_label) -> (filtered_df, resolved_id)`: warns on single-scenario mismatch, raises `ValueError` listing IDs on multi-scenario mismatch.
- Zero-capacity techs emit `warnings.warn("Technology '{tech}' has capacity={value}; excluding from designed system.")` and are dropped.
- `_compute_month_of_hour(year)` uses `pd.date_range(start=f"{year}-01-01", periods=8760, freq="h").month` indexed 1..8760.

### Test/CI gotchas
- `pyproject.toml` adds `--cov=sdom` by default → use `--no-cov` for fast iteration in TDD loops.
- `tests/test_no_resiliency_optimization_cases_xpress_local.py` requires Xpress; deselect for CI/local-without-xpress runs.

### Open issues to address before Phase 2
- `DesignedSystem` only stores a single `Eff` per storage tech (used for both `eta_ch` and `eta_dis`).
- `soc_min_frac` defaults to 0.0 — `StorageData_2030.csv` has no Min_SOC row; need design decision.
- Thermal params are aggregate, not per-tech (no Technology column in balancing-units file).
- `Scalars.csv`, `Set_b(j)_CoupledStorageTech.csv`, `Set_sp_StorTechProperties.csv` are not yet ingested.

---

## Resiliency Module — Phase 2 (2026-05-05)

### Scope
New `ImportsWithDemandChargesFormulation` Pyomo block builder. Pure LP, opt-in only, NO modifications to `src/sdom/models/`.

### Files created
- `src/sdom/resiliency/formulations_imports_demand_charges.py` — public `add_imports_with_demand_charges(model, *, ...)` + private `_validate_phi_fix_monthly_constancy`.
- `tests/test_resiliency_imports_demand_charges_formulation.py` — 4 TDD cases (structure, zero-imports solve, monthly-peak solve, phi_fix warning).

### Files updated
- `src/sdom/resiliency/__init__.py` — re-exports `add_imports_with_demand_charges`.

### Patterns established
- **Standalone block builder** under resiliency/: do NOT inherit from `models/formulations_imports_exports.py`. Mirror its layered shape (params → vars → expressions → constraints) but keep self-contained.
- Attach a child `pyo.Block()` via `model.add_component(block_name, block)` rather than mutating the parent model directly. Allows multiple instances and clean namespacing.
- Capture hour→month as a plain Python `dict` for closure in `Constraint` rules — Pyomo Param indexing inside rules works but a `dict` lookup is simpler and avoids type-coercion gotchas (`int(month_of_hour[t])`).
- Validation that should NOT block model construction → use `warnings.warn(..., UserWarning, stacklevel=3)` so the warning points at the caller of the public builder, not the helper.
- `pd.Series.to_dict()` is the cleanest way to feed `Param(set, initialize=...)` when index already matches the Pyomo set.

### LP correctness check
Demand-charge linking is `D^k_m >= phi^k_t * Pimp[t]` with `D^k_m >= 0` (NonNegativeReals var). At optimum each `D^k_m == max_t(phi^k_t * Pimp[t])` since the objective minimizes `sum(D)`. Verified analytically by `test_solve_forces_monthly_peak` (8660 USD).

### HiGHS in tests
Use `pyo.SolverFactory("appsi_highs")` first, fallback `"highs"`. Wrap availability check with `solver.available(exception_flag=False)` and `pytest.skip` if absent — avoid hard CI failures on machines without HiGHS.

### Open issues for Phase 3 (baseline_dispatch composition)
- The new block currently lives only as a builder; baseline_dispatch must (a) optionally call this builder when `formulation_overrides["Imports"] == "ImportsWithDemandChargesFormulation"`, else fall back to the legacy imports formulation (which uses big-M binaries — incompatible with pure-LP resiliency objective).
- Power balance integration: baseline must reference `model.imports.Pimp[t]` (not `model.imports.variable[t]` as in legacy). Need an adapter or convention.
- Exports counterpart NOT built in Phase 2 by design — Phase 3 will reuse `formulations_imports_exports.py` exports OR add a parallel resiliency exports helper without demand charges.
- `month_of_hour` is currently an input arg; `DesignedSystem` already exposes one — wire it through in `dispatch_model.py`.
- `phi_fix_t` / `phi_var_t` series come from `fixed_dem_charges.csv` / `var_dem_charges.csv` already loaded in `DesignedSystem` (Phase 1).
- `BaselineState` is a placeholder; full schema needed in Phase 2 (SOC trajectory, dispatch, peak imports, etc.).

---

## 💻 Code Patterns

### Established Patterns
*Code patterns used in SDOM*

- **Solver configuration factory**: Use `get_default_solver_config_dict()` to create solver-specific configs with unified API but solver-specific option names
- **Dict-based configuration**: Solver configs use nested dicts: `solver_name`, `executable_path`, `options`, `solve_keywords`

### Anti-Patterns
*Patterns to avoid*

- Don't use generic option names across solvers (e.g., `mip_rel_gap`) - each solver has its own control names

---

## 🔧 API Decisions

### Public API
*Decisions about public API design*

- **2024-04-21**: `get_default_solver_config_dict()` changed to use keyword-only args for `mip_gap` and `time_limit` (backward compatible - positional args unchanged)

### Backward Compatibility
*Changes made with backward compatibility considerations*

- **Solver config**: Old usage `get_default_solver_config_dict("highs")` still works; new params are keyword-only

---

## ⚡ Performance Learnings

### Optimizations Applied
*Performance improvements implemented*

### Bottlenecks Identified
*Performance issues found*

---

## 🧪 Testing Patterns

### Effective Test Patterns
*Test patterns that work well for SDOM*

- **Optional dependency tests**: Use `pytest.importorskip("xpress")` at module level to skip entire test file if package not installed
- **Separate config tests from integration tests**: Config tests don't need solver license, integration tests do
- **Use `@pytest.mark.integration`** for tests requiring solver binaries/licenses

### Test Data Management
*Learnings about test data handling*

- Test data path: `REL_PATH_DATA_RUN_OF_RIVER_TEST` from `constants_test.py`

---

## 📦 Dependency Notes

### Pyomo
*Pyomo-specific learnings*

- **Solver interfaces**:
  - `cbc`: Shell solver, needs `executable=path`
  - `appsi_highs`: Python interface via highspy package
  - `xpress_direct`: Direct Python interface via xpress package
- **Solver option names differ**:
  - CBC: `ratioGap` for MIP gap
  - HiGHS: `mip_rel_gap` for MIP gap
  - Xpress: `miprelstop` for MIP gap, `maxtime` for time limit, `outputlog` for verbosity
- Xpress requires `xpress.init()` for license validation (handled automatically by Pyomo)

### pandas
*pandas patterns used*

---

## ⚠️ Gotchas & Edge Cases

*Implementation pitfalls discovered*

- **Xpress time limit**: Must be `int`, not `float` - use `int(time_limit)` when setting `maxtime`
- **Solver availability check**: Always call `solver.available()` after `SolverFactory()` - it validates license for commercial solvers
- **Option key errors**: Pyomo silently ignores invalid option names - always verify against solver docs

---

## 📝 Notes

*General learnings and observations*

---

## Resiliency Module — Phase 4 (2026-05-05)

### Scope
Deliverable A (`OutageSpec` dataclass) + Deliverable B (`build_outage_dispatch` LP builder). Pure additive; no Phase-3 refactor needed.

### Files created
- `src/sdom/resiliency/outage_scenarios.py` — `OutageSpec` + `VALID_COMPONENTS` + `MUST_RUN_COMPONENTS`.
- `src/sdom/resiliency/outage_dispatch.py` — `build_outage_dispatch(baseline_results, *, start_hour, outage_spec, ...)`.
- `tests/test_resiliency_outage_spec.py` (15 cases), `tests/test_resiliency_outage_dispatch.py` (10 cases).
- `__init__.py` re-exports updated.

### Patterns established
- TDD: write failing tests, then a stub returning `NotImplementedError` so Phase A tests can import the module before Phase B implementation lands.
- `OutageSpec.__post_init__` does *cheap* validation (component names, derating ranges, string selectors, positive durations). `validate(designed_system)` does the *heavy* per-asset universe check + dict-completeness check.
- Outage dispatch builder duplicates baseline sub-block logic with two changes: bound rules accept a `delta_map` capturing time-varying derating; storage block omits the `soc_initial` constraint and uses `Var.fix()` to seed initial SOC (single-row tighter LP).
- Must-run derating implemented as effective parameters (`hydro_eff_param[t] = hydro[t] * delta_hydro[t]`), exposed for tests to read directly via `pyo.value(model.hydro_eff_param[t])`.
- Imports asset_id is the canonical literal `"grid"`; tests rely on it.
- All metadata stashed under `model._sdom_outage_meta` for downstream consumers (Phase 5 runner) — includes recovery_target_MWh, deltas, designed_system handle.

### Gotchas
- `Var.fix(value)` requires `value` to lie within the variable bounds; the builder clips `init_value` to `[soc_min, cap_e]` before fixing to avoid infeasibility from numerical noise in the baseline trajectory.
- Empty `outaged_assets={}` is valid (no outage). Tests cover this for slack=0 sanity.
- `recovery_end_hour` is per-tech (the OutageSpec supports per-tech `recovery_hours`). Use `min(...recovery_per_tech.values())` for the model horizon endpoint.

### Open issues for Phase 5
- `DesignedSystem` and `BaselineDispatchResults` are picklable (plain pandas + nested dicts) but `OutageSpec` only contains scalars/dicts — verify pickle round-trip in the runner test.
- Per-worker initialisation: the runner should pickle `baseline_results` (with `metadata['designed_system']`) once and broadcast.
- Deterministic ordering: results indexed by `start_hour`, regardless of completion order.
- Reuse: consider extracting a `_resolve_dispatch_horizon(outage_spec, start_hour, n_hours)` helper if Phase 5 needs to compute clipped horizons without building the model.

---

## Resiliency Module - Phase 5 (2026-05-05)

### Scope
Deliverable: `run_resiliency_evaluation` orchestrator with serial + ProcessPoolExecutor parallel paths. `ResiliencyResults` lightweight container.

### Files created/modified
- `src/sdom/resiliency/runner.py` (new) - module-level `_solve_one_hour` worker for spawn-safe pickling.
- `src/sdom/resiliency/system_state.py` - added `ResiliencyResults` dataclass with `to_dataframe` + `eue_total`.
- `src/sdom/resiliency/dispatch_model.py` - stash `model._sdom_designed_system` in build, copy into `results.metadata['designed_system']` in run_baseline_dispatch.
- `src/sdom/resiliency/__init__.py` - re-export `run_resiliency_evaluation` + `ResiliencyResults`.
- `tests/test_resiliency_runner.py` (9 tests, serial path).
- `tests/test_resiliency_runner_parallel.py` (3 tests, ProcessPoolExecutor).

### Patterns established
- **Monkeypatching multiprocess code**: keep a module-level handle `_build_outage_dispatch = build_outage_dispatch` so `test_worker_failure_isolated` can substitute it for the SERIAL path. Subprocess workers re-import the module so the monkeypatch does NOT propagate to subprocesses (intentional: only serial path is monkeypatch-friendly).
- **Worker payload is a flat dict** of picklable items only (DesignedSystem, BaselineDispatchResults, OutageSpec, scalars, dict of options). Never pass Pyomo ConcreteModel through the pool - rebuild it inside the worker.
- **Order preservation**: `executor.map` preserves input order. Sort payloads by `start_hour` BEFORE submission, then sort records again post-hoc as defence in depth.
- **n_workers resolution**: `None -> max(1, os.cpu_count() - 1)`; clamp to `min(n, len(payloads))`. Use `os.cpu_count()` (with parentheses) so monkeypatch.setattr(os, 'cpu_count', lambda: N) works.
- **Failure isolation**: try/except inside the worker captures `traceback.format_exc()` into `error_message`, sets `solver_status='error'`. Numeric metrics zeroed except objective_value=NaN.
- **Truncation flag**: `truncated = (start_hour + duration + max_recovery - 1) > n_hours`. Computed in the worker (cheap) so it's on the per-hour record even if the solve fails.
- **Solver discovery**: `_resolve_solver` first tries `appsi_highs` then `highs`; reused per worker (each worker creates its own SolverFactory instance).

### Gotchas
- Storage with eta=1 will arbitrage SOC even in 'no-outage' tests; my first `test_run_with_explicit_designed_system_kwarg` predicted obj=3000 but optimum was 2700 (storage discharged 10MWh at hour 1 since recovery target only constrained final SOC). Fix: assert qualitative properties (EUE==0, status=='optimal') instead of pinning the objective.
- `ResiliencyResults.per_hour` index is named `hour` (not `start_hour`) but the underlying record dict uses `start_hour`; `set_index('start_hour')` then `index.name = 'hour'`. `to_dataframe` resets that to a column named `hour`.
- Windows `spawn` works fine for the runner because all worker code lives in the runner module (importable) and payloads only contain dataclasses/dicts/Series/DataFrames.

### Open issues for Phase 6
- Aggregate metrics: LOLP, LOLE, p50/p95/p99 of EUE - add `ResiliencyResults.metrics(level='aggregate')` plus convenience scalars (`lole()`, `lolp()`, `eue()`).
- Persistence: `save(path)` -> Parquet + JSON sidecar; `classmethod load(path)`.
- Optional full dispatch traces (`keep_full_traces=True`).
- Plotting (`plot_metric_distribution`, hist/ecdf/exceedance).
- Top-level `evaluate_resiliency` convenience that chains load -> baseline -> evaluation.
- Consider exposing `solve_time_s` aggregates to surface slow-hour outliers.
- The `_USE_EPS = 1e-6` slack tolerance may need to be solver-aware; HiGHS default tolerances are ~1e-7 so 1e-6 is conservative. Document or make configurable in Phase 6.

---

## Resiliency Module - Phase 6 (2026-05-05)

### Scope
Deliverables: (A) aggregate metrics on ResiliencyResults, (B) save/load Parquet+JSON sidecar, (C) plot_metric_distribution.

### Files modified/created
- `src/sdom/resiliency/system_state.py` - added `_summarize_outage_spec`, `metrics(level=...)`, `lolp/lole/eue`, `save/load`, `_build_summary_payload`, `_is_json_safe` helper. Added `json`, `Path`, `numpy` imports.
- `src/sdom/resiliency/plotting.py` (new) - lazy matplotlib import; supports kind in {hist, ecdf, exceedance}; rejects errored rows; validates metric name.
- `src/sdom/resiliency/__init__.py` - re-export `plot_metric_distribution`.
- `tests/test_resiliency_metrics.py` (5 tests).
- `tests/test_resiliency_results_persistence.py` (5 tests, `importorskip('pyarrow')`).
- `tests/test_resiliency_plotting.py` (6 tests, Agg backend).

### Patterns established
- **Default metric formulas** (math_model.md sec 7): LOLP = mean(EUE>0), LOLE = mean(USE_hours), mean_EUE = mean(EUE), p50/95/99 via `np.percentile(..., method='linear')`. Errored rows excluded from numerator and denominator; `n_errors` reported separately.
- **Persistence**: `./results_resiliency/` default path. `per_hour.parquet` + `summary.json`. JSON sidecar shape: `{version: '1', aggregate_metrics: {...}, metadata: {n_workers_used, n_hours, solver, outage_spec_summary}}`. Full `OutageSpec` is NOT pickled - only a summary dict (duration_hours, recovery_hours, outaged_assets_components). `load` does NOT reconstruct OutageSpec; metadata is JSON-only.
- **Optional pyarrow**: not added to `pyproject.toml`. `to_parquet/read_parquet(engine='auto')` raises a wrapped `ImportError` with hint. Tests gate on `pytest.importorskip('pyarrow')`. I installed pyarrow into `.venv` only via `uv pip install pyarrow` to exercise tests locally - do NOT propagate to pyproject.
- **Plotting**: lazy `import matplotlib.pyplot` inside the function so the module imports head-less. Filter `solver_status != 'error'` then drop NaNs. Exceedance: `y = 1 - arange(n)/n` so y[0]=1, y[-1]=1/n (matches 'monotonically decreasing from 1 to 0' spec). Only sets xlabel/ylabel when not already set, so external-ax callers can pre-style.
- **API discipline**: all new public methods are keyword-only beyond the primary object (`metrics(*, level=...)`, `eue(*, p=None)`, `save(path=None)`, `plot_metric_distribution(results, *, metric, kind, ax, **kwargs)`).

### Gotchas
- `np.percentile` keyword changed from `interpolation` to `method` in numpy 1.22; pin to `method='linear'` (numpy>=2.2 in this repo so safe).
- `json.dumps` with `default=str` rescues numpy scalars in aggregate_metrics, but I cast everything to plain `float`/`int` first to keep the JSON tidy.
- `ResiliencyResults.load` round-trip: pandas read_parquet preserves the `hour` index name correctly via pyarrow; no manual index restoration needed.
- `ax.has_data()` is True only after plotting; check after the call, not before.

### Open issues for Phase 7
- Top-level `evaluate_resiliency` convenience: load_designed_system -> run_baseline_dispatch -> run_resiliency_evaluation chain, returning `ResiliencyResults` with full metadata (including `baseline_objective`, `designed_system_summary`).
- Integration test on real PGnE 24h subset (mark slow) hitting metrics+save+load+plot end-to-end.
- Doc updates: `docs/user-guide/resiliency.md` for metrics/persistence/plotting; API reference autodoc; quickstart snippet.
- Consider adding `pyarrow` as an optional extra `[project.optional-dependencies] resiliency_io = ['pyarrow>=...']` once persistence is exercised by users.
- Plotting extras: hour-of-year scatter; SOC trajectory plot when `keep_full_traces=True` lands.

---

## Infrasys Results Package Refactor (2026-09-17)

### Scope
Replaced `src/sdom/infrasys_integration/results.py` with a responsibility-based `results/` package, preserving the public import path and all existing result attachment/reconstruction behavior.

### Layout and compatibility
- `results/__init__.py` re-exports `DEFAULT_COPPERPLATE_AREA_NAME`, `add_results_to_system`, `optimization_results_from_system`, and `query_result_attributes` under the unchanged public path.
- `api.py` owns public orchestration; `context.py` owns run metadata, filters, and result querying; `attach.py` owns supplemental-attribute attachment; `rebuild.py` owns reconstruction; `ownership.py` owns component lookups/ownership resolution; `helpers.py` owns scalar, frame, and constant helpers; `_shared.py` centralizes type imports.
- Keep `_validate_storage_dispatch_owners` available from the package root for existing private-import consumers. It still runs before the first attached attribute, so unresolved storage dispatch owners leave the system unchanged.
- Use `LOGGER = logging.getLogger("sdom.infrasys_integration.results")` in `helpers.py` to retain the pre-refactor logger namespace used by existing `caplog` tests.
- `.gitignore` has a narrow exception for this package because the repository-wide `results/` pattern otherwise ignores source modules with that directory name.

### Validation
- `uv run pytest tests/infrasys_integration/test_results.py -q`: 11 passed.
- `uv run pytest tests/infrasys_integration -q`: 57 passed.
- Diagnostics clean across the eight new package modules.

---

## Infrasys Parametric Plotting (2026-09-17)

### Scope
- Added `plot_system_parametric_results` in `infrasys_integration.plotting` and a lazy package export.
- The private `_SystemParametricStudyAdapter` supplies only `case_metadata` and `output_dir`, then delegates all rendering to `analytic_tools.plot_parametric_results`.

### Contract and gotchas
- Query `SDOMScenarioMetadata` for the requested `run_id`, sort by `metadata["case_index"]`, and reconstruct each result using the stored `metadata["scenario_id"]` (falling back to the attribute's `scenario_name`).
- Rebuild plot metadata from `case_name`, `case_index`, and `sweep_values`; standard `add_parametric_results_to_system` guarantees these fields. Older/manual attachments without a scenario id fail clearly because individual case reconstruction would be ambiguous.
- The focused test uses `max_cases_per_figure=1` to lock capacity, generation, cost, and both curtailment output families across two chunks.

### Validation
- `uv run pytest tests/infrasys_integration/test_plotting.py -k system_parametric -q`: passed.
- `uv run pytest tests/infrasys_integration/test_plotting.py -q`: passed.
- `uv run pytest tests/infrasys_integration -q`: passed.

---

## Zonal Time-Series Parametric Sweeps (2026-09-17)

### Scope
- `_apply_ts_mutation` now scales both the top-level time-series source and the derived zonal `per_area_*` view used by `_build_per_area_data_slice`.
- Top-level column selection supports the legacy exact column name and every zonal tagged `<column>@<area>@` column via one vectorized pandas assignment.

### Mapping
- `load_data` -> `per_area_demand.Load`; `nuclear_data` -> `per_area_nuclear.Nuclear`; `other_renewables_data` -> `per_area_other_renewables.OtherRenewables`.
- All hydro keys map to the normalized `per_area_hydro` composite: `LargeHydro`, `LargeHydro_Max`, and `LargeHydro_Min`.
- Import/export capacity and price keys map to their respective combined `per_area_imports` / `per_area_exports` views.
- The public supported-key set remains `TS_KEY_TO_COLUMN`; no new time-series keys were introduced.

### Validation
- The initial zonal System helper and worker regression tests failed on the tagged `Load@A1@`/`Load@A2@` source columns; both pass after the mutation change.
- `uv run pytest tests/test_parametric.py -v`, `uv run pytest tests/infrasys_integration/test_system_parametric.py -v`, and `uv run pytest tests/test_zonal_parametric.py -v` passed.

---

## Hydro Feasibility and Sparse Zonal VRE (2026-09-17)

### Decisions
- `_validate_hydro_budget_feasibility` runs before copperplate model construction and once for each zonal legacy-shaped area slice. It reuses `get_formulation`, `VALID_HYDRO_FORMULATIONS_TO_BUDGET_MAP`, and `check_n_hours`.
- `generic_budget_rule` compares unscaled hydro budget availability with dispatch, while hourly min/max constraints multiply bounds by `AlphaLargHy`. Therefore validation compares unscaled budget totals against alpha-scaled bound totals.
- When a declared zonal area has no solar or wind capacity rows, `_build_per_area_data_slice` uses `data["cap_<type>"].iloc[0:0].copy()` to preserve the required `sc_gid` schema. Its capacity-factor fallback retains only the global time column, yielding no plant CF entries but allowing an empty plant set to initialize.

### Validation
- `uv run pytest tests/test_hydro_budget_feasibility.py tests/test_zonal_model_build.py -v` passed.
- `uv run ruff check src/sdom/optimization_main.py tests/test_hydro_budget_feasibility.py tests/test_zonal_model_build.py` still reports 38 pre-existing violations in `optimization_main.py`; the touched tests are clean.

---

## Zonal Empty Optional-Technology Partitions (#85, 2026-09-18)

### Decision
- Declared zonal areas may have demand and transmission endpoints while being absent from every optional technology partition. `_build_per_area_data_slice` now substitutes schema-preserving empty thermal/storage data and zero-valued hydro, nuclear, and other-renewable profiles using the shared time axis.
- VRE already follows this pattern through empty capacity tables and time-axis-only capacity-factor frames. Thermal additionally requires `add_thermal_variables` to treat the one-unit capacity-bound branch as exactly one unit; applying it to an empty set attempted `plants_set[1]`.

### Validation
- `uv run pytest tests/test_zonal_model_build.py -k without_optional_assets -v`: passed (1 passed).
- `uv run pytest tests/test_zonal_model_build.py -v`: passed (13 tests, 0 failures).

## Documentation workflow examples

- Use `docs/examples/` for short downloadable workflows. The publication
  tests share one registry for subprocess runs and Sphinx include/download
  checks. Keep output paths isolated and use `MPLBACKEND=Agg` for plots.
- The seven-day Zonal figure generator remains a maintainer workflow;
  normal CI checks its fixture preparation, publication safeguards, and
  committed artifacts without regenerating the full sweep.
