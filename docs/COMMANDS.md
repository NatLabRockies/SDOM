# SDOM Documentation Build Commands

## Step-by-Step Setup and Build Instructions

### Prerequisites
- Python 3.11 through 3.13
- `uv` package manager installed
- Git repository cloned

---

## For Windows PowerShell

### 1. Install uv (if not already installed)
```powershell
# Install uv
pip install uv
```

### 2. Install Package and Documentation Dependencies
From the checkout root, let uv create the environment. No activation is needed.
```powershell
uv sync --group dev --group docs --extra infrasys
```

### 3. Build Documentation
```powershell
uv run --group docs --extra infrasys sphinx-build -E -a -b html docs\source docs\build\html
```

### 4. View Documentation
```powershell
Invoke-Item docs\build\html\index.html
```

### 5. Live Preview with Auto-Reload (Optional)
```powershell
uv run --group docs --extra infrasys sphinx-autobuild docs\source docs\build\html --open-browser
```

### 6. Run Documentation Tests
```powershell
uv run --group docs --extra infrasys pytest tests\test_docs_build.py tests\test_docs_examples.py tests\test_zonal_documentation_examples.py
```

---

## For Unix/Linux/MacOS

### 1. Install uv (if not already installed)
```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add to PATH if needed
export PATH="$HOME/.cargo/bin:$PATH"
```

### 2. Install Dependencies, Test, and Build

Run the [Developer Guide commands](source/developer_guide/sdom_Developers_guide.md#build-the-documentation-locally)
from the checkout root. No virtual environment activation is needed.

### 3. View Documentation
```bash
# MacOS:
open docs/build/html/index.html

# Linux:
xdg-open docs/build/html/index.html
```

---

## Advanced Build Commands

### Build Different Formats

```bash
# HTML (default)
make html

# Single-page HTML
make singlehtml

# PDF (requires LaTeX)
make latexpdf

# EPUB
make epub

# Check for broken links
make linkcheck

# Show all available build targets
make help
```

### Sphinx-build Options

```bash
# Build with warnings as errors
sphinx-build -W -b html source build/html

# Build with verbose output
sphinx-build -v -b html source build/html

# Build with specific warnings
sphinx-build -W --keep-going -b html source build/html

# Build only changed files (incremental)
sphinx-build -b html source build/html

# Full rebuild (clean first)
rm -rf build/ && sphinx-build -b html source build/html
```

---

## CI/CD Pipeline

### GitHub Actions Deployment

The documentation is automatically built and deployed on push to master/main:

1. **Automatic**: Workflow runs on every push
2. **Manual**: Trigger via Actions tab → "Build and Deploy Documentation" → Run workflow

### Local Simulation of CI Build

```bash
# Simulate what CI will do
cd /path/to/SDOM

# Install uv (if needed)
pip install uv

# Create and activate venv
uv venv .venv
source .venv/bin/activate  # or .venv\Scripts\Activate.ps1 on Windows

# Install dependencies (project + docs group)
uv sync --group docs

# Build docs
cd docs
make html

# Check for errors
echo $?  # Should be 0 on success
```

---

## Troubleshooting Commands

### Fix Import Errors

```bash
# Verify package is installed
python -c "import sdom; print(sdom.__version__)"

# Check Python path
python -c "import sys; print('\n'.join(sys.path))"

# Reinstall package
uv pip install -e . --force-reinstall --no-deps
```

### Fix Theme/Extension Errors

```bash
# Reinstall documentation dependencies
uv sync --group docs --upgrade

# Check Sphinx version
sphinx-build --version

# Test conf.py syntax
python docs/source/conf.py
```

### Debug Build Issues

```bash
# Build with maximum verbosity
sphinx-build -vvv -b html source build/html

# Build with warnings shown
sphinx-build -W --keep-going -b html source build/html

# Check for broken internal links
make linkcheck

# Validate all .md files
find docs/source -name "*.md" -exec python -m myst_parser {} \;
```

---

## Quick Reference

| Task | Windows PowerShell | Unix/Linux/MacOS |
|------|-------------------|------------------|
| Activate venv | `.\.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Install deps | `uv sync --group docs` | `uv sync --group docs` |
| Build HTML | `cd docs; .\make.bat html` | `cd docs && make html` |
| Clean | `.\make.bat clean` | `make clean` |
| View | `start build\html\index.html` | `open build/html/index.html` |
| Live server | `sphinx-autobuild source build\html` | `sphinx-autobuild source build/html` |
| Test | `pytest tests\test_docs_build.py` | `pytest tests/test_docs_build.py` |

---

## Notes

- All commands assume you're starting from the repository root unless otherwise specified
- The `.venv` directory should already exist (created during initial SDOM setup)
- Documentation dependencies are separate from SDOM runtime dependencies
- Building docs does not require solver executables or licenses (CBC/HiGHS/Xpress)
- First build may take longer; subsequent builds are incremental
