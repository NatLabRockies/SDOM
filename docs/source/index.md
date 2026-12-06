# SDOM Documentation

The **Storage Deployment Optimization Model (SDOM)** is an open-source,
hourly capacity-expansion model developed by the National Laboratory of the
Rockies. Start with [Getting Started](getting_started/index.md) to install SDOM
and verify a short solve.

## Key Features

- Optimize investment in and operation of storage, renewables, and thermal generation.
- Model a full year of hourly dispatch or use a short horizon to check a scenario.
- Use a Copperplate system balance or multiple areas connected by transfer limits.

## Documentation Contents

```{toctree}
:maxdepth: 2

getting_started/index
tutorials/index
how_to/index
concepts/index
formulation/index
data_inputs/index
api/index
developer_guide/index
Publications <publications/sdom_publications>
```

(sdom-installation)=
## Installation

### System Setup and Prerequisites

See the [supported Python versions and setup](getting_started/index.md#install-from-a-checkout).

### Installing SDOM python package

See [installing the published package](getting_started/index.md#install-the-package).

(sdom-quick-start)=
## Quick Start

### System-first quick start

Follow the [tested Copperplate tutorial](tutorials/copperplate.md)
or the [two-area Zonal tutorial](tutorials/two_area_zonal.md). For existing
dictionary-based scripts, see [running and outputs](how_to/running_and_outputs.md#legacy-interface).

## Publications and Use Cases

See the [publications page](publications/sdom_publications.md) for research using SDOM.

## Contributing

See the [Developer Guide](developer_guide/index.md) for setup, tests, and extension points.

## License

SDOM is released under the [MIT License](https://github.com/NatLabRockies/SDOM/blob/main/LICENSE.txt).

## Indices and tables

- {ref}`genindex`
- {ref}`modindex`
- {ref}`search`
