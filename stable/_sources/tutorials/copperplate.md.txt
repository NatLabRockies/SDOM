# Copperplate storage planning

Solve the first 24 hours of a single-balance planning scenario and inspect
hourly dispatch and installed capacity. This example uses the repository's
`Data/no_exchange_run_of_river` fixture, the Infrasys System interface, and
HiGHS (included with SDOM; no separate solver executable is required).

From the SDOM checkout root, run
`uv run --extra infrasys python docs/examples/copperplate.py results/copperplate-example`.
Use a dedicated output directory; rerunning with the same directory overwrites
the example's CSV files. If you {download}`download the script <../../examples/copperplate.py>`,
substitute its path in the command and keep the checkout root as your working
directory.

```{literalinclude} ../../examples/copperplate.py
:language: python
:start-after: example-start
:end-before: example-end
```

The script reports `Copperplate termination: optimal` after writing the CSV
files. In `OutputGeneration_copperplate.csv`, generation minus
`Storage Charge/Discharge (MW)` meets load in each of the 24 hours: positive
storage values mean charging. In `OutputSummary_copperplate.csv`, look for
the `Capacity` row for `Wind` (MW). Capacity and dispatch answer
different questions: capacity is installed power, while dispatch is power
actually supplied in a given hour. This short run is not an annual plan.

For the equations, see the [Copperplate formulation](../formulation/sdom_math_formulation.md).
