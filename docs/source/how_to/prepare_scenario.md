# Prepare a scenario

Start from a working fixture so you can validate one change at a time.
For a single system balance use `Data/no_exchange_run_of_river`. For separate
area balances and transfer limits use `Data/zonal_test`.

1. From a repository checkout, follow the
   [Copperplate](../tutorials/copperplate.md) or [Zonal](../tutorials/two_area_zonal.md)
   tutorial to verify that the unmodified fixture solves.
2. Copy the whole fixture to a new scenario directory; leave the tracked
   fixture unchanged. Check `formulations.csv` first. The
   {ref}`selector reference <input-selectors>`
   explains which formulations require additional inputs.
3. Replace the inputs in the copy using the
   [common input inventory](../user_guide/inputs.md#required-files).
   Keep identifiers and hourly indices aligned across files. For a Zonal
   scenario, also check the [Zonal supplement](../user_guide/zonal_inputs.md),
   including {ref}`interface endpoints and orientation <zonal-interface-orientation>`.
   Check capacity columns in both directions against the same line IDs.
4. Point the tutorial script's `load_system` call at the copy, and use a new
   output directory. For a Zonal CSV workflow you can also pass `--scenario`
   to the [export and plot script](../user_guide/running_and_outputs.md#full-workflow-example).
   Choose a short horizon compatible with any selected
   [hydro budget](../user_guide/inputs.md#large-hydropower).
5. Check the actual modeled horizon, the termination result, and the dispatch
   CSV before attempting the full horizon. For Zonal inputs, compare the area
   coverage and both directional limits with the input files. If loading or
   construction fails, correct the named file or selector before tuning solver
   settings. If the solve itself fails, use
   [solver troubleshooting](../user_guide/running_and_outputs.md#troubleshooting).

For the equations behind these checks, see the
[formulation reference](../formulation/index.md).
