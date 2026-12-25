# example-start
"""Inspect indices and bounds without solving an SDOM planning model."""

from argparse import ArgumentParser

import pyomo.environ as pyo

from sdom import initialize_model, load_data


def main() -> None:
    """Inspect the selected 24-hour fixture from the repository root."""
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--network", choices=("copperplate", "zonal"), default="copperplate")
    zonal = parser.parse_args().network == "zonal"

    scenario = "Data/zonal_test" if zonal else "Data/no_exchange_run_of_river"
    model = initialize_model(load_data(scenario), n_hours=24)
    host = model.area[model.A.first()] if zonal else model
    hour = model.h.first()

    print(f"{len(model.h)} hours; inspecting {host.name}")
    for component in host.component_objects(pyo.Constraint, active=True, descend_into=False):
        print(f"{component.name}: {len(component)} constraint rows")

    balance = host.SupplyBalance[hour]
    print(f"{balance.name}: bounds=({balance.lb}, {balance.ub}); {balance.expr}")
    soc = host.storage.SOC
    index = next(iter(soc))
    print(f"{soc.name}: index={index}, bounds={soc[index].bounds}")

    if zonal:
        line = model.L.first()
        flow = model.f[line, hour]
        print(f"{flow.name}: bounds={flow.bounds}")
        for constraint in (model.f_lower, model.f_upper):
            row = constraint[line, hour]
            print(f"{row.name}: bounds=({row.lb}, {row.ub}); {row.expr}")


if __name__ == "__main__":
    main()
# example-end
