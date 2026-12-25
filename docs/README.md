# SDOM Documentation Setup

This directory contains the Sphinx documentation for SDOM (Storage Deployment Optimization Model).

## Quick Start

Follow the [Developer Guide](source/developer_guide/sdom_Developers_guide.md#build-the-documentation-locally)
to install the docs group and Infrasys, test the examples, and build and open
the site. No virtual environment activation is needed.

### Live Preview with Auto-Reload

From the repository root:

```bash
uv run --group docs --extra infrasys sphinx-autobuild docs/source docs/build/html --open-browser
```

## Directory Structure

```
docs/
├── source/                    # Documentation source files
│   ├── conf.py               # Sphinx configuration
│   ├── index.md              # Main documentation index
│   ├── _static/              # Static files (CSS, images, etc.)
│   ├── _templates/           # Custom templates
│   ├── concepts/             # Model overview and choices
│   ├── data_inputs/          # Scenario CSV schemas
│   ├── developer_guide/      # Implementation and contributor reference
│   ├── formulation/          # Mathematical formulation
│   ├── getting_started/      # Installation and first solve
│   ├── how_to/               # Task-oriented workflows
│   ├── publications/         # Research and use cases
│   ├── tutorials/            # Worked examples
│   └── api/                  # API reference pages
│       ├── index.md
│       ├── core.md
│       ├── models.md
│       ├── io_manager.md
│       └── utilities.md
├── build/                    # Built documentation (gitignored)
│   └── html/                 # HTML output
├── Makefile                  # Unix build commands
└── make.bat                  # Windows build commands
```

## Build Commands

### Standard Builds

```bash
# HTML (default)
make html

# PDF (requires LaTeX)
make latexpdf

# Single-page HTML
make singlehtml

# EPUB
make epub

# Check for broken links
make linkcheck

# Clean build directory
make clean
```

### Advanced Sphinx Options

```bash
# Build with warnings as errors
sphinx-build -W -b html source build/html

# Build with verbose output
sphinx-build -v -b html source build/html

# Build specific files only (incremental)
sphinx-build -b html source build/html

# Clean and rebuild everything
rm -rf build/
make html
```

## Updating Documentation

### Adding New Documentation Pages

1. Create the `.md` file in the corresponding section under `source/`.
2. Add it to the `toctree` in that section's `index.md`. For example, in
   `source/how_to/index.md`:

````markdown
```{toctree}
prepare_scenario
new_page
```
````

### Adding New API Documentation

1. Create new `.md` file in `source/api/`
2. Add autodoc directives:

```markdown
# My New Module

```{eval-rst}
.. automodule:: sdom.my_module
   :members:
   :undoc-members:
```
```

3. Add to `source/api/index.md` toctree

### Using MyST Markdown Features

Use standard `mermaid` fences for diagrams. The published site renders them
in the browser with Mermaid's neutral theme.

```markdown
# Cross-references
See {doc}`concepts/introduction` for details.
See {func}`sdom.load_data` for the function.

# Admonitions
```{note}
This is a note.
```

```{warning}
This is a warning!
```

# Code blocks with syntax highlighting
```python
from sdom import load_data
data = load_data('./Data/')
```

# Math equations
Inline math: $E = mc^2$

Display math:
$$
\text{Total Cost} = \sum_{t} \text{CAPEX}_t + \text{OPEX}_t
$$
```

## Testing Documentation

### Run Documentation Tests

From the repository root, run `uv run --group docs --extra infrasys pytest
tests/test_docs_build.py tests/test_docs_examples.py`. The documentation
workflow installs the optional Infrasys dependency and requires these tests
before publishing.

Keep new runnable tutorials in `docs/examples/`. Include the complete script
between the `example-start` and `example-end` markers with `literalinclude`,
provide a `download` link to the same file, and register the page and script in
the [HTML build check](../tests/test_docs_build.py). Add a
[runtime check](../tests/test_docs_examples.py) that invokes the documented
script with a temporary output directory and verifies a meaningful result.

### Check for Issues

```bash
# Check for broken links
make linkcheck

# Check for syntax errors
python -m py_compile source/conf.py

# Validate all imports work
python -c "import sdom; print(sdom.__version__)"
```

## Continuous Integration

The [documentation workflow](../.github/workflows/docs.yml) tests examples and builds
the site on pull requests. Pushes to `main` and successful runs of the `Release`
workflow publish both versions together:

- [Development](https://natlabrockies.github.io/SDOM/) uses `main`.
- [Stable](https://natlabrockies.github.io/SDOM/stable/) uses the source and dependencies
  from the latest published GitHub release, as selected by `gh release view`.

### Enabling GitHub Pages

1. Go to repository Settings → Pages
2. Set Source to "Deploy from a branch" and select `gh-pages` and `/ (root)`.
3. Push to main to trigger deployment
4. Documentation will be available at: `https://natlabrockies.github.io/SDOM/`

## Alternative: ReadTheDocs

To use ReadTheDocs instead of GitHub Pages:

1. Create `.readthedocs.yml` in repository root:

```yaml
version: 2

build:
  os: ubuntu-22.04
  tools:
    python: "3.10"

python:
  install:
    - method: pip
      path: .
    - requirements: docs/requirements.txt

sphinx:
  configuration: docs/source/conf.py
```

> **Note**: SDOM no longer ships a `docs/requirements.txt`. The docs dependencies live in the `docs` group in `pyproject.toml` (PEP 735). Read the Docs supports dependency groups as of 2025 — use the `python.groups` key (`groups: [docs]`) instead of `requirements` when configuring RTD against this repo.

2. Import project at https://readthedocs.org/
3. Documentation builds automatically on every commit

## Troubleshooting

### Common Issues

**ImportError when building docs**
```bash
# Make sure package is installed
uv pip install -e .

# Check Python path in conf.py is correct
python -c "import sys; print(sys.path)"
```

**MyST parsing errors**
```bash
# Check MyST syntax
# Make sure code blocks are properly closed
# Verify indentation is correct
```

**Theme not found**
```bash
# Reinstall theme
uv pip install --upgrade sphinx-rtd-theme
```

**Autodoc import errors**
```bash
# Ensure all dependencies are installed
uv pip install -e .
uv pip install numpy pandas pyomo

# Check that modules can be imported
python -c "from sdom import load_data"
```

**Missing files in build**
```bash
# Clean and rebuild
make clean
make html
```

### Getting Help

- Sphinx documentation: https://www.sphinx-doc.org/
- MyST Parser: https://myst-parser.readthedocs.io/
- Read the Docs Theme: https://sphinx-rtd-theme.readthedocs.io/
- SDOM Issues: https://github.com/NatLabRockies/SDOM/issues

## Configuration

Key settings in `source/conf.py`:

- `project`, `author`, `version`: Project metadata
- `extensions`: Enabled Sphinx extensions
- `html_theme`: Theme selection
- `autodoc_default_options`: Autodoc behavior
- `myst_enable_extensions`: MyST features

Edit these to customize your documentation build.
