# example-start
"""Attach, persist, reload, and plot a solved Infrasys System."""

from argparse import ArgumentParser
from pathlib import Path

from infrasys import System

from sdom import export_results, get_default_solver_config_dict, run_solver
from sdom.infrasys_integration import (
    add_results_to_system,
    optimization_results_from_system,
    plot_system_results,
    query_result_attributes,
)
from sdom.infrasys_integration.make_system import load_system
from sdom.infrasys_integration.pyomo_builder import initialize_model_from_system


def main() -> None:
    """Round-trip a 24-hour Copperplate or Zonal solve from the repository root."""
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--network", choices=("copperplate", "zonal"), default="copperplate")
    args = parser.parse_args()

    scenario = "Data/zonal_test" if args.network == "zonal" else "Data/no_exchange_run_of_river"
    system = load_system(scenario, name=args.network)
    model = initialize_model_from_system(system, n_hours=24).create_instance()
    solver = get_default_solver_config_dict(solver_name="highs", executable_path="")
    results = run_solver(model, solver, case_name=args.network)
    if not results.is_optimal:
        raise SystemExit(f"Cannot attach results: {results.termination_condition}")

    run_id = f"{args.network}-24h"
    add_results_to_system(system, results, run_id=run_id)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    path = args.output_dir / "system.json"
    system.to_json(path, overwrite=True)

    loaded = System.from_json(path)
    attributes = query_result_attributes(loaded, run_id=run_id)
    restored = optimization_results_from_system(loaded, run_id=run_id)
    export_results(restored, case=args.network, output_dir=str(args.output_dir))
    plot_system_results(loaded, run_id=run_id, output_dir=args.output_dir)
    print(f"{restored.termination_condition}: restored {len(attributes)} attributes for {run_id}")


if __name__ == "__main__":
    main()
# example-end
