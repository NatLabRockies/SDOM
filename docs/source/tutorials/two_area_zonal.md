# Two-area Zonal planning

Solve the first 24 hours of the repository's `Data/zonal_test` scenario and
inspect dispatch by area and transfers over the interface between `A1` and
`A2`. This example uses the Infrasys System interface and HiGHS (included with
SDOM; no separate solver executable is required).

From the SDOM checkout root, run
`uv run --extra infrasys python docs/examples/zonal.py results/zonal-example`.
Use a dedicated output directory; rerunning with the same directory overwrites
the example's CSV files. If you {download}`download the script <../../examples/zonal.py>`,
substitute its path in the command and keep the checkout root as your working
directory.

```{literalinclude} ../../examples/zonal.py
:language: python
:start-after: example-start
:end-before: example-end
```

The script reports `Zonal termination: optimal`. `OutputGenerationPerArea_zonal.csv`
contains 24 dispatch rows for each area. In `OutputInterregionalExchanges_zonal.csv`,
`L_A1_A2` is oriented from `A1` to `A2`: positive `flow_signed_MW` means
`A1` to `A2`, and negative means `A2` to `A1`. This run shows reverse flow.
For each hour, the signed value must be between `-cap_TF_MW` and `cap_FT_MW`;
the two positive capacity columns come from the fixture's directional capacity files.

For the constraint and input contracts, see the
[Zonal formulation](../formulation/zonal_math_formulation.md) and
[Zonal inputs](../data_inputs/zonal_inputs.md).
