# example-start
"""Evaluate three import outages on a fixed MEA design."""

from argparse import ArgumentParser
from pathlib import Path

from matplotlib import pyplot as plt

from sdom.resiliency import OutageSpec, evaluate_resiliency, plot_metric_distribution


def main() -> None:
    """Solve baseline and outage dispatch using the checked-in MEA fixture."""
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    output_dir = parser.parse_args().output_dir

    fixture = Path("Data/resiliency_eval")
    spec = OutageSpec(duration_hours=2, recovery_hours=2, outaged_assets={"imports": "all"})
    hours = [1, 5, 10]
    results = evaluate_resiliency(
        snapshot_dir=fixture / "NotLand_constr_48hrs_outage_48hrs_recovery",
        inputs_dir=fixture / "inputs_previous_stage/Paper_MEA/Paper",
        outage_spec=spec,
        year=2030,
        scenario_id=1,
        n_hours=24,
        hours=hours,
        critical_load_MW=50.0,
        n_workers=1,
        solver="highs",
    )
    outages = results.to_dataframe()
    if outages["hour"].tolist() != hours or not outages["solver_status"].eq("optimal").all():
        raise SystemExit(f"Outage evaluation did not complete optimally:\n{outages}")

    output_dir.mkdir(parents=True, exist_ok=True)
    outages.to_csv(output_dir / "outages.csv", index=False)
    ax = plot_metric_distribution(results, metric="EUE", kind="ecdf")
    ax.figure.savefig(output_dir / "outage_eue.png")
    plt.close(ax.figure)
    print(results.metrics(level="aggregate"))


if __name__ == "__main__":
    main()
# example-end
