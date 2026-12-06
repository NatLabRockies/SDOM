"""Execute the downloadable SDOM tutorials and verify their exported results."""

import shutil
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

import pandas as pd
import pytest

pytestmark = pytest.mark.skipif(
    find_spec("infrasys") is None,
    reason="Install the Infrasys extra to run the published System-first examples",
)

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "docs" / "examples"
HOURS = list(range(1, 25))
SUPPLY_COLUMNS = [
    "Solar PV Generation (MW)",
    "Wind Generation (MW)",
    "All Thermal Generation (MW)",
    "Hydro Generation (MW)",
    "Nuclear Generation (MW)",
    "Other Renewables Generation (MW)",
    "Imports (MW)",
]


def run_example(case: str, output_dir: Path, *, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(EXAMPLES / f"{case}.py"), str(output_dir)],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )


def test_copperplate_tutorial_exports_balanced_dispatch_and_capacity(tmp_path):
    result = run_example("copperplate", tmp_path)
    assert result.returncode == 0, result.stderr
    assert "Copperplate termination: optimal" in result.stdout

    dispatch = pd.read_csv(tmp_path / "OutputGeneration_copperplate.csv")
    assert dispatch["Hour"].tolist() == HOURS
    assert (dispatch["Load (MW)"] > 0).all()
    net_supply = (
        dispatch[SUPPLY_COLUMNS].sum(axis=1)
        - dispatch["Storage Charge/Discharge (MW)"]
        - dispatch["Exports (MW)"]
    )
    assert net_supply.tolist() == pytest.approx(dispatch["Load (MW)"].tolist(), abs=1e-5)

    summary = pd.read_csv(tmp_path / "OutputSummary_copperplate.csv")
    wind = summary.loc[(summary["Metric"] == "Capacity") & (summary["Technology"] == "Wind")]
    assert wind["Unit"].tolist() == ["MW"]
    assert 0 < wind["Optimal Value"].item() < float("inf")
    assert not (tmp_path / "OutputInterregionalExchanges_copperplate.csv").exists()


def test_zonal_tutorial_exports_directional_flow_within_fixture_limits(tmp_path):
    result = run_example("zonal", tmp_path)
    assert result.returncode == 0, result.stderr
    assert "Zonal termination: optimal" in result.stdout

    dispatch = pd.read_csv(tmp_path / "OutputGenerationPerArea_zonal.csv")
    assert set(dispatch["Area"]) == {"A1", "A2"}
    for _, area in dispatch.groupby("Area"):
        assert sorted(area["Hour"]) == HOURS
        assert (area["Load (MW)"] > 0).all()

    flows = pd.read_csv(tmp_path / "OutputInterregionalExchanges_zonal.csv").set_index("hour").sort_index()
    assert flows.index.tolist() == HOURS
    assert list(
        flows[["line_id", "from_area", "to_area"]].drop_duplicates().itertuples(index=False, name=None)
    ) == [("L_A1_A2", "A1", "A2")]
    for direction in ("FT", "TF"):
        limits = pd.read_csv(ROOT / "Data" / "zonal_test" / f"LineCap_{direction}.csv", index_col=0)
        assert flows[f"cap_{direction}_MW"].tolist() == limits.loc[HOURS, "L_A1_A2"].tolist()

    tolerance = 1e-6
    signed = flows["flow_signed_MW"]
    assert (signed < -tolerance).any(), "Expected a reverse (A2 to A1) transfer"
    assert (signed <= flows["cap_FT_MW"] + tolerance).all()
    assert (signed >= -flows["cap_TF_MW"] - tolerance).all()
    assert flows["flow_FT_MW"].tolist() == pytest.approx(signed.clip(lower=0).tolist(), abs=tolerance)
    assert flows["flow_TF_MW"].tolist() == pytest.approx((-signed).clip(lower=0).tolist(), abs=tolerance)


def test_infeasible_example_exits_nonzero_without_exporting(tmp_path):
    scenario = tmp_path / "Data" / "no_exchange_run_of_river"
    shutil.copytree(ROOT / "Data" / scenario.name, scenario, ignore=shutil.ignore_patterns("results"))
    load_path = scenario / "Load_hourly_2050.csv"
    load = pd.read_csv(load_path)
    load["Load"] = 10_000_000
    load.to_csv(load_path, index=False)

    output_dir = tmp_path / "output"
    result = run_example("copperplate", output_dir, cwd=tmp_path)
    assert result.returncode != 0
    assert "A feasible solution was not found" in result.stderr, result.stderr
    assert not output_dir.exists()
