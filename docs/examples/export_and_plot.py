# example-start
"""Export a short Zonal solve and plot a selected area without changing system totals."""

from argparse import ArgumentParser
from pathlib import Path

from sdom import export_results, get_default_solver_config_dict, initialize_model, load_data, run_solver
from sdom.analytic_tools import plot_results


def main() -> None:
    """Write CSVs and plots for the repository's two-area fixture."""
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--scenario", default="Data/zonal_test")
    parser.add_argument("--areas", nargs="+", default=None, help="Select areas for zonal plots only")
    output = parser.parse_args()

    model = initialize_model(load_data(output.scenario), n_hours=24)
    solver = get_default_solver_config_dict(solver_name="highs", executable_path="")
    results = run_solver(model, solver, case_name="zonal")
    if not results.is_optimal:
        raise SystemExit(f"Cannot export or plot: {results.termination_condition}")

    export_results(results, case="zonal", output_dir=str(output.output_dir))
    plot_results(results, output_dir=str(output.output_dir), areas=output.areas)
    print(f"{results.termination_condition}: CSV files and plots in {output.output_dir.resolve()}")


if __name__ == "__main__":
    main()
# example-end
