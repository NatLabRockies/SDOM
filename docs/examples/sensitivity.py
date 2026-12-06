# example-start
"""Compare two clean-generation targets using a 24-hour System study."""

from argparse import ArgumentParser
from pathlib import Path

from sdom import get_default_solver_config_dict
from sdom.infrasys_integration import (
    SystemParametricStudy,
    add_parametric_results_to_system,
    plot_system_parametric_results,
)
from sdom.infrasys_integration.make_system import load_system


def main() -> None:
    """Solve and plot two cases from the repository's Copperplate fixture."""
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    output_dir = parser.parse_args().output_dir

    system = load_system("Data/no_exchange_run_of_river")
    solver = get_default_solver_config_dict(solver_name="highs", executable_path="")
    study = SystemParametricStudy(system, solver, n_hours=24, output_dir=str(output_dir), n_cores=1)
    targets = [0.8, 1.0]
    study.add_genmix_sweep(targets)
    results = study.run()
    statuses = [result.termination_condition for result in results]
    if len(results) != len(targets) or not all(result.is_optimal for result in results):
        raise SystemExit(f"Expected two optimal study cases; received {statuses}")

    run_id = "genmix-24h"
    add_parametric_results_to_system(system, study, results=results, run_id=run_id)
    plot_system_parametric_results(system, run_id=run_id, group_by="GenMix_Target", output_dir=output_dir)
    print(f"{len(results)} optimal cases. Outputs: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
# example-end
