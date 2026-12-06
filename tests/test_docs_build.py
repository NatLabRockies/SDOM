"""
Test that documentation builds successfully.

This test ensures that Sphinx documentation can be built without errors.
Run with: pytest tests/test_docs_build.py
"""

import os
import re
import subprocess
import sys
import tomllib
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from posixpath import dirname, join, normpath
from urllib.parse import unquote, urlsplit

import pandas as pd
import pytest
from pyomo.environ import Block, Expression, Param, Var
from test_docs_examples import PUBLISHED_EXAMPLES

from sdom import initialize_model, load_data


def test_docs_directory_exists():
    """Test that the docs directory exists."""
    repo_root = Path(__file__).parent.parent
    docs_dir = repo_root / "docs"
    assert docs_dir.exists(), "docs/ directory not found"
    assert docs_dir.is_dir(), "docs/ is not a directory"


def test_docs_source_directory_exists():
    """Test that the docs/source directory exists."""
    repo_root = Path(__file__).parent.parent
    source_dir = repo_root / "docs" / "source"
    assert source_dir.exists(), "docs/source/ directory not found"
    assert source_dir.is_dir(), "docs/source/ is not a directory"


def test_conf_py_exists():
    """Test that conf.py exists."""
    repo_root = Path(__file__).parent.parent
    conf_file = repo_root / "docs" / "source" / "conf.py"
    assert conf_file.exists(), "docs/source/conf.py not found"
    assert conf_file.is_file(), "conf.py is not a file"


def test_index_file_exists():
    """Test that index.md exists."""
    repo_root = Path(__file__).parent.parent
    index_file = repo_root / "docs" / "source" / "index.md"
    assert index_file.exists(), "docs/source/index.md not found"
    assert index_file.is_file(), "index.md is not a file"


def test_docs_dependency_group_declared():
    """Test that the ``docs`` dependency group is declared in pyproject.toml."""
    repo_root = Path(__file__).parent.parent
    pyproject_path = repo_root / "pyproject.toml"
    with pyproject_path.open("rb") as f:
        pyproject_data = tomllib.load(f)
    groups = pyproject_data.get("dependency-groups", {})
    assert "docs" in groups, "pyproject.toml is missing a [dependency-groups].docs entry"
    assert groups["docs"], "[dependency-groups].docs is empty"


def test_docs_version_matches_pyproject():
    """Test that docs version in conf.py matches pyproject.toml."""
    repo_root = Path(__file__).parent.parent
    pyproject_path = repo_root / "pyproject.toml"
    conf_path = repo_root / "docs" / "source" / "conf.py"

    with pyproject_path.open("rb") as f:
        pyproject_data = tomllib.load(f)
    expected_version = pyproject_data["project"]["version"]

    conf_text = conf_path.read_text(encoding="utf-8")
    assert "release = _pyproject_data['project']['version']" in conf_text
    assert "version = release" in conf_text
    assert expected_version, "pyproject.toml project.version is empty"


@pytest.mark.skipif(
    sys.platform == "win32" and not os.path.exists("docs/make.bat"),
    reason="make.bat not found on Windows"
)
def test_makefile_exists():
    """Test that Makefile or make.bat exists."""
    repo_root = Path(__file__).parent.parent
    docs_dir = repo_root / "docs"
    
    if sys.platform == "win32":
        make_file = docs_dir / "make.bat"
    else:
        make_file = docs_dir / "Makefile"
    
    assert make_file.exists(), f"{make_file.name} not found in docs/"


def test_sphinx_build_imports():
    """Test that Sphinx can be imported."""
    try:
        import sphinx
        assert sphinx.__version__ is not None
    except ImportError:
        pytest.skip("Sphinx not installed - install with: uv sync --group docs")


def test_myst_parser_imports():
    """Test that myst_parser can be imported."""
    try:
        import myst_parser
        assert myst_parser.__version__ is not None
    except ImportError:
        pytest.skip("myst_parser not installed - install with: uv sync --group docs")


def test_infrasys_documentation_is_linked_and_mermaid_is_enabled():
    """Test that infrasys workflow docs are discoverable and render diagrams."""
    repo_root = Path(__file__).parent.parent
    source_dir = repo_root / "docs" / "source"
    user_guide_path = source_dir / "how_to" / "infrasys_integration.md"
    api_path = source_dir / "api" / "infrasys_integration.md"
    conf_text = (source_dir / "conf.py").read_text(encoding="utf-8")

    assert user_guide_path.is_file(), "Infrasys user-guide page not found"
    assert api_path.is_file(), "Infrasys API page not found"
    assert "sphinxcontrib.mermaid" in conf_text
    user_guide_text = user_guide_path.read_text(encoding="utf-8")
    assert "```mermaid" in user_guide_text
    assert "## Data Model" in user_guide_text
    assert "SDOMResultAttribute" in user_guide_text


@pytest.mark.parametrize(
    "formulation",
    [
        "DailyBudgetFormulation",
        "DailyBudgetUpperBoundFormulation",
        "MonthlyBudgetFormulation",
        "MonthlyBudgetUpperBoundFormulation",
    ],
)
def test_hydro_formulation_documentation_matches_registered_semantics(formulation):
    """Keep documented period lengths and budget senses aligned with the model."""
    from sdom.constants import HYDRO_FORMULATION_METADATA

    source_dir = Path(__file__).parent.parent / "docs" / "source"
    inputs = (source_dir / "data_inputs" / "inputs.md").read_text(encoding="utf-8")
    rows = [line for line in inputs.splitlines() if line.startswith(f"| hydro | {formulation} |")]
    assert len(rows) == 1
    metadata = HYDRO_FORMULATION_METADATA[formulation]
    description = rows[0].split("|")[3]
    assert f"{metadata.hours}-hour" in description
    assert metadata.budget_sense is not None
    assert metadata.budget_sense.replace("_", " ") in description
    for path in [
        source_dir / "formulation" / "sdom_math_formulation.md",
        source_dir / "api" / "models.md",
        source_dir / "api" / "utilities.md",
    ]:
        assert formulation in path.read_text(encoding="utf-8")


@pytest.mark.parametrize("filename", ["how_to/running_and_outputs.md", "formulation/sdom_math_formulation.md"])
def test_hydro_reporting_documentation_uses_exact_system_summary_schema(filename):
    """Document both hydro rows with the same technology and units as export."""
    source_dir = Path(__file__).parent.parent / "docs" / "source"
    text = (source_dir / filename).read_text(encoding="utf-8")
    rows = [
        tuple(cell.strip().strip("`") for cell in line.split("|")[1:-1])
        for line in text.splitlines()
        if line.startswith(("| `Total Hydro curtailment` |", "| `Hydro curtailment percentage` |"))
    ]
    assert rows == [
        ("Total Hydro curtailment", "Hydro", "TWh"),
        ("Hydro curtailment percentage", "Hydro", "%"),
    ]


@pytest.mark.parametrize("parameter", ["SolarCurtailmentCost", "WindCurtailmentCost", "HydroCurtailmentCost"])
def test_curtailment_scalar_documentation_links_to_objective_equation(parameter):
    source = Path(__file__).parent.parent / "docs" / "source" / "data_inputs"
    text = (source / "inputs.md").read_text(encoding="utf-8")
    rows = [line for line in text.splitlines() if line.startswith(f"| `{parameter}` |")]
    assert len(rows) == 1
    assert "USD/MWh" in rows[0]
    assert "0.0" in rows[0]
    links = re.findall(r"\]\(([^)]+)\)", rows[0])
    assert "../formulation/sdom_math_formulation.md#curtailment-costs" in links


@pytest.mark.parametrize("filename", ["how_to/running_and_outputs.md", "formulation/sdom_math_formulation.md"])
def test_curtailment_cost_documentation_uses_exact_summary_schema(filename):
    source = Path(__file__).parent.parent / "docs" / "source"
    rows = [
        tuple(cell.strip().strip("`") for cell in line.split("|")[1:-1])
        for line in (source / filename).read_text(encoding="utf-8").splitlines()
        if line.startswith(("| `Total Solar curtailment cost` |", "| `Total Wind curtailment cost` |",
                            "| `Total Hydro curtailment cost` |"))
    ]
    assert rows == [
        ("Total Solar curtailment cost", "Solar PV", "$US"),
        ("Total Wind curtailment cost", "Wind", "$US"),
        ("Total Hydro curtailment cost", "Hydro", "$US"),
    ]


def test_pyomo_diagrams_use_standard_markdown_mermaid_fences():
    """Expose diagrams to Markdown preview Mermaid renderers as language fences."""
    markdown_it = pytest.importorskip("markdown_it", reason="Install documentation dependencies with uv sync --group docs")
    root = Path(__file__).resolve().parents[1]
    reference = (root / "docs" / "source" / "developer_guide" / "pyomo_model_structure.md").read_text(
        encoding="utf-8"
    )
    diagrams = [
        token for token in markdown_it.MarkdownIt().parse(reference)
        if token.type == "fence" and token.content.startswith("flowchart ")
    ]
    assert diagrams, "No model diagrams found"
    assert {token.info for token in diagrams} == {"mermaid"}


@pytest.mark.parametrize("scenario", ["copperplate", "enabled-copperplate", "zonal", "charged-zonal"])
def test_pyomo_block_reference_covers_constructed_fields(scenario):
    """Verify documented ownership and field types against real model construction."""
    root = Path(__file__).resolve().parents[1]
    reference = (root / "docs" / "source" / "developer_guide" / "pyomo_model_structure.md").read_text(
        encoding="utf-8"
    )
    zonal = scenario.endswith("zonal")
    folder = "zonal_test" if zonal else "exchange_hydro_daily_budget_multiple_balancing_p95"
    data = load_data(str(root / "Data" / folder))
    if scenario == "charged-zonal":
        data["lines"][0].update(hurdle_rateFT=3, hurdle_rateTF=5)
    if scenario != "copperplate":
        data["formulations"].loc[data["formulations"]["Component"] == "Thermal", "Formulation"] = (
            "NoRampsMinDispatchFormulation"
        )
        data["thermal_min_dispatch_fraction"] = pd.DataFrame(
            {"Hour": range(1, 8761), **{str(plant): 0.1 for plant in data["thermal_data"]["Plant_id"]}}
        )
        data["formulations"] = pd.concat(
            [data["formulations"], pd.DataFrame({"Component": ["Reserves"], "Formulation": ["CapacityMarginFormulation"]})],
            ignore_index=True,
        )
    model = initialize_model(data, n_hours=24, with_resilience_constraints=scenario == "enabled-copperplate")
    for block in [model, *model.component_data_objects(Block, descend_into=True)]:
        if block is model:
            title = "Zonal root" if zonal else "Host"
        elif block.parent_component().local_name == "area":
            title = "Host"
        elif block.local_name in ("pv", "wind"):
            title = "PV and wind"
        elif block.local_name == "other_renewables":
            title = "Other renewables"
        else:
            title = block.local_name.capitalize()
        section = re.search(rf"(?ms)^## {re.escape(title)}\n(.*?)(?=^## |\Z)", reference)
        assert section is not None, f"Missing block section: {title}"
        documented = {
            (field.split("[", 1)[0], kind)
            for field, kind in re.findall(r"^\| `([^`]+)` \| (Param|Var|Expression) \|", section[1], re.MULTILINE)
        }
        actual = {
            (member.local_name, kind.__name__)
            for kind in (Param, Var, Expression)
            for member in block.component_objects(kind, descend_into=False)
        }
        assert actual <= documented, f"Undocumented fields in {block.name}: {actual - documented}"
        if hasattr(block, "properties_set") and hasattr(block, "data"):
            entries = set(re.findall(r'^\| `data\["([^"]+)",', section[1], re.MULTILINE))
            assert set(block.properties_set) <= entries


def test_docs_build_html(tmp_path):
    """Build the site and check its navigation and public deep links.
    
    This test runs sphinx-build to build the HTML documentation.
    Mark as slow since it takes time to build.
    
    Note: Warnings are not treated as errors because there are some expected
    warnings (e.g., intersphinx SSL errors due to network restrictions,
    duplicate object descriptions from autodoc, and Pygments lexer warnings).
    """
    try:
        import sphinx
    except ImportError:
        pytest.skip("Sphinx not installed")
    
    repo_root = Path(__file__).parent.parent
    docs_dir = repo_root / "docs"
    source_dir = docs_dir / "source"
    build_dir = tmp_path / "html"
    
    # Build documentation
    # Note: We don't use -W (warnings as errors) because there are expected
    # warnings from intersphinx, duplicate autodoc entries, and Pygments lexer
    cmd = [
        sys.executable, "-m", "sphinx",
        "-b", "html",          # Build HTML
        str(source_dir),       # Source directory
        str(build_dir)         # Build directory
    ]
    
    result = subprocess.run(
        cmd,
        cwd=str(docs_dir),
        capture_output=True,
        text=True
    )
    
    # Print output for debugging
    if result.returncode != 0:
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
    
    assert result.returncode == 0, f"Documentation build failed: {result.stderr}"
    unresolved = [
        line for line in result.stderr.splitlines()
        if "[myst.xref_missing]" in line or "[docutils]" in line and "Unknown target name" in line
    ]
    assert not unresolved, "\n".join(unresolved)
    
    # Check that index.html was created
    index_html = build_dir / "index.html"
    assert index_html.exists(), "index.html not generated"
    hydro_html = (build_dir / "formulation" / "sdom_math_formulation.html").read_text(encoding="utf-8")
    for anchor in [
        "energy-budget-equality", "energy-budget-upper-bound", "hydro-curtailment-reporting", "curtailment-costs"
    ]:
        assert f'id="{anchor}"' in hydro_html, f"Hydro documentation anchor not rendered: {anchor}"
    structure_html = (build_dir / "developer_guide" / "pyomo_model_structure.html").read_text(encoding="utf-8")
    for anchor in ["composition-and-conventions", "host", "pv-and-wind", "storage", "resiliency", "zonal-root"]:
        assert f'id="{anchor}"' in structure_html
    assert len(re.findall(r'<pre\s+class="mermaid"', structure_html)) == 15

    navigation = {
        "index.html": [
            "getting_started/index.html", "tutorials/index.html", "how_to/index.html",
            "concepts/index.html", "formulation/index.html", "data_inputs/index.html",
            "api/index.html", "developer_guide/index.html", "publications/sdom_publications.html",
        ],
        "tutorials/index.html": [
            "copperplate.html", "two_area_zonal.html",
            "zonal_model.html", "parametric_analysis.html", "resiliency.html",
        ],
        "how_to/index.html": [
            "prepare_scenario.html", "running_and_outputs.html", "infrasys_integration.html",
            "exploring_model.html",
        ],
        "concepts/index.html": ["introduction.html"],
        "formulation/index.html": [
            "sdom_math_formulation.html", "zonal_math_formulation.html", "resiliency_math.html",
        ],
        "data_inputs/index.html": ["inputs.html", "zonal_inputs.html"],
        "api/index.html": [
            "core.html", "results.html", "models.html", "io_manager.html", "utilities.html",
            "parametric.html", "resiliency.html", "infrasys_integration.html",
        ],
        "developer_guide/index.html": [
            "sdom_Developers_guide.html", "pyomo_model_structure.html",
            "../parametric_implementation.html",
        ],
    }
    for page, targets in navigation.items():
        html = (build_dir / page).read_text(encoding="utf-8")
        body = html.split('role="main"', 1)[1].split("<footer", 1)[0]
        entries = re.findall(r'<li class="toctree-l1"><a[^>]*href="([^"#]+\.html)"', body)
        if page == "api/index.html":
            entries = [entry for entry in entries if not entry.startswith("_autosummary/")]
        assert entries == targets, f"Wrong navigation order or targets on {page}: {entries}"
        for target in targets:
            assert (build_dir / page).parent.joinpath(target).is_file(), f"{page} links to missing {target}"

    public_fragments = {
        "index.html": ["installation", "quick-start", "system-first-quick-start"],
        "concepts/introduction.html": ["overview", "simplified-mathematical-formulation"],
        "data_inputs/inputs.html": [
            "required-files", "formulations-configuration", "large-hydropower", "optional-curtailment-cost-scalars",
        ],
        "data_inputs/zonal_inputs.html": ["interconnections-csv", "network-selector", "validation-summary"],
        "developer_guide/pyomo_model_structure.html": ["inspecting-actual-ownership", "zonal-root"],
        "formulation/resiliency_math.html": ["objective-functions", "constraints"],
        "formulation/sdom_math_formulation.html": ["objective-function", "curtailment-costs"],
        "formulation/zonal_math_formulation.html": ["network-constraints", "directional-hurdle-costs"],
        "how_to/running_and_outputs.html": [
            "running-an-optimization", "solver-configuration", "outputs-results",
            "marginal-prices", "visualising-results", "infeasible-solutions",
        ],
        "tutorials/parametric_analysis.html": ["quick-start-example", "sample-results-of-this-example"],
        "tutorials/resiliency.html": ["inputs", "quickstart", "results"],
        "tutorials/zonal_model.html": ["when-to-use-zonal-mode", "run-example"],
        "how_to/exploring_model.html": ["inspecting-the-model", "model-architecture"],
        "how_to/infrasys_integration.html": [
            "data-model", "copperplate-workflow", "zonal-workflow", "migrating-a-dict-workflow",
        ],
        "developer_guide/sdom_Developers_guide.html": [
            "repository-structure-and-responsibilities", "results-package-responsibilities", "testing-and-documentation",
        ],
        "publications/sdom_publications.html": ["external-entities", "nlr-studies"],
        "api/infrasys_integration.html": ["system-loading-and-source-data"],
    }
    for page, anchors in public_fragments.items():
        html = (build_dir / page).read_text(encoding="utf-8")
        for anchor in anchors:
            assert f'id="{anchor}"' in html, f"Missing public target {page}#{anchor}"

    root_redirects = {"developer_guide/sdom_Developers_guide.html", "publications/sdom_publications.html"}
    moved_pages = set(public_fragments) - root_redirects - {"index.html", "api/infrasys_integration.html"}
    assert {page.name for page in (build_dir / "user_guide").glob("*.html")} == {
        Path(page).name for page in moved_pages
    }
    for page in moved_pages:
        legacy = build_dir / "user_guide" / Path(page).name
        assert HtmlTargets(legacy).links == {f"../{page}"}, f"Wrong redirect destination for {legacy.name}"

    for page in root_redirects:
        legacy = build_dir / Path(page).name
        assert HtmlTargets(legacy).links == {page}, f"Wrong redirect destination for {legacy.name}"

    section_links = {
        "getting_started/index.html": [
            "../how_to/running_and_outputs.html#troubleshooting",
        ],
        "how_to/exploring_model.html": ["../developer_guide/pyomo_model_structure.html#zonal-root"],
        "developer_guide/pyomo_model_structure.html": ["../how_to/exploring_model.html#inspecting-the-model"],
        "data_inputs/index.html": ["../how_to/running_and_outputs.html#sdom-outputs"],
    }
    getting_started = (build_dir / "getting_started" / "index.html").read_text(encoding="utf-8")
    assert 'href="../tutorials/copperplate.html"' in getting_started.split('role="main"', 1)[1]
    for page, links in section_links.items():
        html = (build_dir / page).read_text(encoding="utf-8")
        for link in links:
            target, anchor = link.split("#")
            assert f'href="{link}"' in html, f"Missing link on {page}: {link}"
            target_html = (build_dir / page).parent.joinpath(target).read_text(encoding="utf-8")
            assert f'id="{anchor}"' in target_html, f"Missing target for {link}"

    input_equation_pairs = {
        ("inputs", "sdom_math_formulation"): [
            ("input-demand", "planning-balance"),
            ("input-vre", "planning-vre"),
            ("input-vre", "planning-vre-cost"),
            ("input-fixed-generation", "planning-fixed-generation"),
            ("input-hydro", "planning-hydro-budget"),
            ("input-storage", "planning-storage"),
            ("input-storage", "planning-storage-cost"),
            ("input-thermal", "planning-thermal"),
            ("input-thermal", "planning-thermal-cost"),
            ("input-thermal-floor", "planning-thermal-floor"),
            ("input-capacity-margin", "planning-capacity-margin"),
            ("input-trade", "planning-trade"),
            ("input-trade", "planning-trade-cost"),
        ],
        ("zonal_inputs", "zonal_math_formulation"): [
            ("zonal-interface-orientation", "zonal-flow-bounds"),
            ("zonal-forward-capacity", "zonal-flow-bounds"),
            ("zonal-reverse-capacity", "zonal-flow-bounds"),
            ("zonal-interface-orientation", "zonal-hurdle-costs"),
        ],
    }
    for (inputs, math), pairs in input_equation_pairs.items():
        inputs_body, math_body = (
            (build_dir / section / f"{page}.html").read_text(encoding="utf-8").split('role="main"', 1)[1]
            for section, page in (("data_inputs", inputs), ("formulation", math))
        )
        for input_id, equation_id in pairs:
            input_target = f"../data_inputs/{inputs}.html#{input_id}"
            equation_target = f"../formulation/{math}.html#{equation_id}"
            assert f'id="{input_id}"' in inputs_body, f"Missing target {input_target}"
            assert f'id="{equation_id}"' in math_body, f"Missing target {equation_target}"
            assert f'href="{equation_target}"' in inputs_body, f"{inputs} does not link to {equation_target}"
            assert f'href="{input_target}"' in math_body, f"{math} does not link to {input_target}"

    for page, (name, _, _, _) in PUBLISHED_EXAMPLES.items():
        assert_published_example(build_dir / f"{page}.html", docs_dir / "examples" / f"{name}.py")

    assert not (broken := broken_internal_links(build_dir)), "\n".join(broken)


class HtmlTargets(HTMLParser):
    def __init__(self, page: Path):
        super().__init__()
        self.ids: set[str] = set()
        self.links: set[str] = set()
        self.feed(page.read_text(encoding="utf-8"))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if anchor := attributes.get("id"):
            self.ids.add(anchor)
        if tag == "a" and (href := attributes.get("href")):
            self.links.add(href)


def broken_internal_links(build_dir: Path) -> list[str]:
    files = {path.relative_to(build_dir).as_posix() for path in build_dir.rglob("*") if path.is_file()}
    pages = {path: HtmlTargets(build_dir / path) for path in files if path.endswith(".html")}
    broken = []
    for path, page in pages.items():
        for href in page.links:
            url = urlsplit(href)
            if url.scheme or url.netloc:
                continue
            target = normpath(join(dirname(path), unquote(url.path))) if url.path else path
            if target not in files and join(target, "index.html") in files:
                target = join(target, "index.html")
            fragment = unquote(url.fragment)
            if target not in files or (fragment and target in pages and fragment not in pages[target].ids):
                broken.append(f"{path} -> {href}")
    return sorted(broken)


def test_broken_internal_links_distinguishes_local_targets_from_external_ones(tmp_path):
    (tmp_path / "index.html").write_text(
        '<a href="#present">OK</a><span id="present"></span>'
        '<a href="#missing">Broken anchor</a><a href="gone.html">Broken page</a>'
        '<a href="https://example.com/gone.html">External</a>',
        encoding="utf-8",
    )
    assert broken_internal_links(tmp_path) == ["index.html -> #missing", "index.html -> gone.html"]


def test_guide_python_uses_registered_includes_or_labelled_fragments():
    markdown_it = pytest.importorskip("markdown_it", reason="Install the docs dependency group")
    docs = Path(__file__).resolve().parents[1] / "docs"
    source = docs / "source"
    includes = {}
    for doc in sorted(source.rglob("*.md")):
        page = doc.relative_to(source).with_suffix("").as_posix()
        text = doc.read_text(encoding="utf-8")
        lines = text.splitlines()
        for token in markdown_it.MarkdownIt().parse(text):
            if token.type not in {"fence", "code_block"}:
                continue
            info = token.info.strip()
            if info.startswith("{literalinclude}"):
                path = doc.parent / info.split(maxsplit=1)[1]
                assert path.suffix != ".py" or page not in includes, page
                if path.suffix == ".py":
                    includes[page] = path.resolve()
            elif re.match(r"^\{code-block\}\s+(?:python|py)\b|^(?:python|py|pycon)\b", info):
                assert token.map is not None
                preceding = next((line for line in reversed(lines[:token.map[0]]) if line.strip()), "")
                assert preceding.startswith("Illustrative ") and "not standalone" in preceding, doc
            elif token.type == "code_block":
                assert not re.search(r"^\s*`{3,}(?:python|py)\b", token.content, re.MULTILINE), doc
    assert includes == {page: docs / "examples" / f"{name}.py" for page, (name, _, _, _) in PUBLISHED_EXAMPLES.items()}
    assert set(includes.values()) == set((docs / "examples").glob("*.py"))


def assert_published_example(page: Path, script: Path) -> None:
    html = page.read_text(encoding="utf-8")
    blocks = re.findall(
        r'<div class="highlight-python notranslate"><div class="highlight"><pre>(.*?)</pre>',
        html,
        flags=re.DOTALL,
    )
    assert len(blocks) == 1, f"{page.name} must render one literalinclude and no inline code blocks"
    snippet = unescape(re.sub(r"<[^>]*>", "", blocks[0])).strip("\n")
    source = script.read_text(encoding="utf-8")
    expected = source.removeprefix("# example-start\n").removesuffix("# example-end\n").strip("\n")
    assert snippet == expected, f"{page.name} does not render the full tested script"
    download = re.search(rf'href="([^"]*_downloads/[^"]+/{re.escape(script.name)})"', html)
    assert download, f"{page.name} is missing the {script.name} download"
    assert (page.parent / download[1]).read_bytes() == script.read_bytes()


@pytest.mark.parametrize("failure", [None, "missing-include", "broken-marker", "inline-copy"])
def test_published_example_guard(tmp_path, failure):
    """Check the guard against real Sphinx HTML, including missing snippets."""
    pytest.importorskip("sphinx", reason="Install the docs dependency group")
    pytest.importorskip("myst_parser", reason="Install the docs dependency group")
    source = tmp_path / "source"
    source.mkdir()
    script = source / "pilot.py"
    script.write_text('# example-start\nprint("test")\n# example-end\n', encoding="utf-8")
    filename = "missing.py" if failure == "missing-include" else script.name
    marker = "broken-marker" if failure == "broken-marker" else "example-start"
    inline = '\n```python\nprint("untested copy")\n```\n' if failure == "inline-copy" else ""
    (source / "index.md").write_text(
        f"# Pilot\n\n{{download}}`Download <{script.name}>`\n\n"
        f"```{{literalinclude}} {filename}\n:language: python\n:start-after: {marker}\n:end-before: example-end\n```\n"
        f"{inline}",
        encoding="utf-8",
    )
    build_dir = tmp_path / "html"
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-C", "-D", "extensions=myst_parser", str(source), str(build_dir)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    if failure:
        with pytest.raises(AssertionError, match="must render one literalinclude"):
            assert_published_example(build_dir / "index.html", script)
    else:
        assert_published_example(build_dir / "index.html", script)


#@pytest.mark.slow
def test_docs_build_with_make():
    """Test that documentation builds with make/make.bat.
    
    This tests the Makefile/make.bat approach.
    """
    try:
        import sphinx
    except ImportError:
        pytest.skip("Sphinx not installed")
    
    repo_root = Path(__file__).parent.parent
    docs_dir = repo_root / "docs"
    
    # Determine command
    if sys.platform == "win32":
        if not (docs_dir / "make.bat").exists():
            pytest.skip("make.bat not found")
        cmd = ["make.bat", "html"]
    else:
        if not (docs_dir / "Makefile").exists():
            pytest.skip("Makefile not found")
        cmd = ["make", "html"]
    
    result = subprocess.run(
        cmd,
        cwd=str(docs_dir),
        capture_output=True,
        text=True,
        shell=(sys.platform == "win32")  # Shell needed for .bat on Windows
    )
    
    if result.returncode != 0:
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
    
    # Don't fail on warnings, just check it ran
    build_dir = docs_dir / "build" / "html"
    index_html = build_dir / "index.html"
    assert index_html.exists(), "index.html not generated with make"


def test_api_documentation_files_exist():
    """Test that API documentation files exist."""
    repo_root = Path(__file__).parent.parent
    api_dir = repo_root / "docs" / "source" / "api"
    
    expected_files = [
        "index.md",
        "core.md",
        "models.md",
        "io_manager.md",
        "utilities.md"
    ]
    
    for filename in expected_files:
        api_file = api_dir / filename
        assert api_file.exists(), f"API documentation file {filename} not found"


def test_section_sources_replace_user_guide():
    source = Path(__file__).resolve().parents[1] / "docs" / "source"
    assert not (source / "user_guide").exists()
    assert (source / "concepts" / "introduction.md").is_file()
    assert (source / "data_inputs" / "inputs.md").is_file()
    assert (source / "how_to" / "running_and_outputs.md").is_file()
    assert (source / "how_to" / "exploring_model.md").is_file()


if __name__ == "__main__":
    # Run tests when executed directly
    pytest.main([__file__, "-v"])
