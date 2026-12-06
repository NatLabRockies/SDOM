# Getting Started

## Install from a checkout

For a verified first solve you need Git, [uv](https://docs.astral.sh/uv/getting-started/installation/),
and a supported Python version (3.11 through 3.13; uv can install one).
Clone the repository so you have the input fixtures and example scripts:

```powershell
git clone https://github.com/NatLabRockies/SDOM.git
cd SDOM
uv sync --extra infrasys
```

HiGHS comes with SDOM; no solver executable or commercial license is needed.
On Windows, if `uv` is not recognized, reopen the terminal after installing it
and check `Get-Command uv`.

## Run and verify your first solve

Follow the [Copperplate tutorial](../tutorials/copperplate.md). Run its
24-hour example from the checkout root and look for
`Copperplate termination: optimal`. Open the dispatch CSV and check that it
contains hours 1 through 24. The tutorial shows how to check the hourly
balance and find the installed wind capacity. If the run fails, see
[Troubleshooting](../how_to/running_and_outputs.md#troubleshooting).

## Install the package

For an existing Python environment, install the published package with
`python -m pip install "sdom[infrasys]"`. Omit `[infrasys]` if you only need
the base package. Package installation does not supply the checkout fixtures
used by the tutorials.

## Next steps

- Follow the [two-area Zonal tutorial](../tutorials/two_area_zonal.md) if you
  need separate areas and inter-area transfer limits.
- [Prepare a scenario](../how_to/prepare_scenario.md) using your own data.
- Browse [other tutorials](../tutorials/index.md) for sensitivity or outage studies.

## Documentation migration notes

Pages formerly under `user_guide/` now live in their corresponding sections.
Old URLs redirect to the new pages, including links to specific headings.
Start at the section indexes to find the
canonical [input schemas](../data_inputs/index.md) and
[model equations](../formulation/index.md), with links between inputs and
the equations that use them.

The worked examples now provide downloadable scripts. Run them from a
checkout so they can read the input fixtures. Install the `infrasys` extra
for the System-first Copperplate, Zonal, results, and sensitivity workflows;
existing dictionary-based workflows remain supported.

For Pyomo, use [Inspecting the model](../how_to/exploring_model.md#inspecting-the-model)
to explore a model instance and [Pyomo model structure](../developer_guide/pyomo_model_structure.md)
to look up block ownership.
