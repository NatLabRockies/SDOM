"""Execute the downloadable SDOM tutorials and verify their exported results."""

import os
import shutil
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

import pandas as pd
import pytest
from PIL import Image

requires_infrasys = pytest.mark.skipif(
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


def run_example(
    case: str, output_dir: Path | None = None, *, cwd: Path = ROOT, args: tuple[str, ...] = ()
) -> subprocess.CompletedProcess[str]:
    output_args = [str(output_dir)] if output_dir is not None else []
    return subprocess.run(
        [sys.executable, str(EXAMPLES / f"{case}.py"), *output_args, *args],
        cwd=cwd,
        env={**os.environ, "MPLBACKEND": "Agg"},
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )


def check_copperplate(result, tmp_path):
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


def check_zonal(result, tmp_path):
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


@requires_infrasys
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


def check_inspection(result, _tmp_path, *, network):
    host = "area[A1].SupplyBalance" if network == "zonal" else "SupplyBalance"
    assert f"{host}[1]: bounds=(0, 0);" in result.stdout
    assert "storage.SOC" in result.stdout
    assert "bounds=(0, None)" in result.stdout
    if network == "zonal":
        fixture = ROOT / "Data" / "zonal_test"
        forward = float(pd.read_csv(fixture / "LineCap_FT.csv").loc[0, "L_A1_A2"])
        reverse = float(pd.read_csv(fixture / "LineCap_TF.csv").loc[0, "L_A1_A2"])
        assert f"f_upper[L_A1_A2,1]: bounds=(None, {forward});" in result.stdout
        assert f"f_lower[L_A1_A2,1]: bounds=({-reverse}, None);" in result.stdout


def assert_plot(path):
    with Image.open(path) as image:
        assert image.format == "PNG"
        assert min(image.size) > 100
        image.verify()


def check_export_and_plot(result, tmp_path):
    assert "optimal: CSV files and plots" in result.stdout
    dispatch = pd.read_csv(tmp_path / "OutputGenerationPerArea_zonal.csv")
    assert set(dispatch["Area"]) == {"A1", "A2"}
    assert dispatch.groupby("Area")["Hour"].apply(list).tolist() == [HOURS, HOURS]
    assert_plot(tmp_path / "plots" / "line_flow_heatmap.png")


def check_system_results(result, tmp_path, *, network):
    assert "optimal: restored" in result.stdout
    assert (tmp_path / "system.json").is_file()
    dispatch = pd.read_csv(tmp_path / f"OutputGeneration_{network}.csv")
    assert dispatch["Hour"].tolist() == HOURS
    assert (dispatch["Load (MW)"] > 0).all()
    assert_plot(tmp_path / "plots" / ("line_flow_heatmap.png" if network == "zonal" else "capacity_donut.png"))


def check_sensitivity(result, tmp_path):
    assert "2 optimal cases" in result.stdout
    summary = pd.read_csv(tmp_path / "parametric_summary.csv")
    assert summary["scalars.GenMix_Target"].tolist() == [0.8, 1.0]
    assert summary["termination_condition"].tolist() == ["optimal", "optimal"]
    assert_plot(tmp_path / "sensitivity_plots" / "cost_comparison.png")


def check_resiliency(_result, tmp_path):
    outages = pd.read_csv(tmp_path / "outages.csv")
    assert outages["hour"].tolist() == [1, 5, 10]
    assert outages["solver_status"].tolist() == ["optimal"] * 3
    assert outages["EUE"].between(0, 100).all()
    assert_plot(tmp_path / "outage_eue.png")


PUBLISHED_EXAMPLES = {
    "tutorials/copperplate": ("copperplate", check_copperplate, [()], True),
    "tutorials/two_area_zonal": ("zonal", check_zonal, [()], True),
    "user_guide/exploring_model": ("inspect_model", check_inspection, [("copperplate",), ("zonal",)], False),
    "user_guide/running_and_outputs": ("export_and_plot", check_export_and_plot, [("--areas", "A1")], False),
    "user_guide/infrasys_integration": ("system_results", check_system_results, [("copperplate",), ("zonal",)], True),
    "user_guide/parametric_analysis": ("sensitivity", check_sensitivity, [()], True),
    "user_guide/resiliency": ("resiliency", check_resiliency, [()], False),
}


@pytest.mark.parametrize(
    ("script", "check", "args"),
    [
        pytest.param(script, check, args, marks=[requires_infrasys] if optional else [], id="-".join((script, *args)))
        for script, check, invocations, optional in PUBLISHED_EXAMPLES.values()
        for args in invocations
    ],
)
def test_published_example_runs(script, check, args, tmp_path):
    if script in {"system_results", "inspect_model"}:
        (network,) = args
        output_dir = None if script == "inspect_model" else tmp_path
        result = run_example(script, output_dir, args=("--network", network))
        assert result.returncode == 0, result.stderr
        check(result, tmp_path, network=network)
    else:
        result = run_example(script, tmp_path, args=args)
        assert result.returncode == 0, result.stderr
        check(result, tmp_path)
