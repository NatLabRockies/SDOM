# example-start
"""Solve the repository's 24-hour Copperplate case and export the results."""

from argparse import ArgumentParser
from pathlib import Path

from sdom import export_results, get_default_solver_config_dict, run_solver
from sdom.infrasys_integration.make_system import load_system
from sdom.infrasys_integration.pyomo_builder import initialize_copperplate_model_from_system


def main() -> None:
    """Run the Copperplate example from the SDOM repository root."""
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path, help="Directory for the exported CSV files")
    output_dir = parser.parse_args().output_dir

    system = load_system("Data/no_exchange_run_of_river", name="copperplate")
    model = initialize_copperplate_model_from_system(system, n_hours=24).create_instance()
    solver = get_default_solver_config_dict(solver_name="highs", executable_path="")
    results = run_solver(model, solver, case_name="copperplate")

    if not results.is_optimal:
        raise SystemExit(f"Copperplate solve did not terminate optimally: {results.termination_condition}")
    export_results(results, case="copperplate", output_dir=str(output_dir))
    print(f"Copperplate termination: {results.termination_condition}. CSV files: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
# example-end
