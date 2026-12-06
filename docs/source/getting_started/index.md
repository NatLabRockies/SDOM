# Getting Started

## Install the package

Use these steps to install the published SDOM package in a new virtual
environment. The package does not include the input fixtures used by the
tutorials. For those, follow [Install from a checkout](#install-from-a-checkout).

### 1. Check the requirements

- **Python 3.11–3.13:** This guide uses Python 3.12. Let uv download it when
  creating the environment, or install it yourself from the
  [Python downloads page](https://www.python.org/downloads/).
- **Editor (optional):** Download [Visual Studio Code](https://code.visualstudio.com/Download).
  On Windows, choose **User Installer** if you do not have administrator
  access. SDOM can also run from a terminal without an editor.
- **Recommended VS Code extensions:** [Python](https://marketplace.visualstudio.com/items?itemName=ms-python.python)
  for interpreter selection and debugging, [Edit CSV](https://marketplace.visualstudio.com/items?itemName=janisdd.vscode-edit-csv)
  for scenario inputs and results, and [vscode-pdf](https://marketplace.visualstudio.com/items?itemName=tomoki1207.pdf)
  for viewing PDFs.

### 2. Install uv for your user account

In a regular (non-administrator) Windows PowerShell terminal, run the
[official uv installer](https://docs.astral.sh/uv/getting-started/installation/):

```powershell
powershell -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
```

The installer places uv in your user profile by default. `Bypass` applies
only to the child PowerShell process running the installer; it does not
change the policy for your account or computer. If your organization blocks
the installer, ask IT for an approved installation method. On macOS or
Linux, use the corresponding installer from the same uv guide.

Open a new terminal and run `uv --version`. You should see `uv` followed by
its version. If the command is not found, check that the installation
directory printed by the installer is on your user `PATH`.

### 3. Create and activate a virtual environment

Open a terminal in a new folder you can write to, such as `sdom-work` in
your home directory. Then run:

```powershell
uv venv --python 3.12
.\.venv\Scripts\Activate.ps1
```

uv reports the Python version and `Creating virtual environment at: .venv`.
If PowerShell blocks the activation script, and your organization permits
it, allow locally created scripts for the **current terminal only** and
retry. This does not require administrator rights:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

If a managed policy still blocks the script, activation is optional. From
the same folder, run the `uv pip` commands below without activating: uv finds
the local `.venv` automatically. Run Python directly with
`.\.venv\Scripts\python.exe` instead of `python`. On macOS or Linux, activate
with `source .venv/bin/activate`. In VS Code, use **Python: Select Interpreter**
and choose the interpreter in `.venv`.

### 4. Install and verify SDOM

```powershell
uv pip install sdom
uv pip list
```

A fresh install reports `Resolved … packages`, then `Installed … packages`
and a `+ sdom==…` entry. `uv pip list` shows the packages and versions in
the environment. This example is from a Windows install with Python 3.12;
versions and transitive dependencies may differ:

```text
Package         Version
--------------- -------
contourpy       1.4.0
cycler          0.12.1
fonttools       4.69.1
highspy         1.15.1
kiwisolver      1.5.1
matplotlib      3.11.2
numpy           2.5.5
packaging       26.4
pandas          2.3.3
pillow          13.0.0
pyomo           6.10.1
pyparsing       3.3.3
python-dateutil 4.0.0
pytz            2026.6
sdom            0.2.14
tzdata          2026.6
```

Confirm that SDOM imports with `python -c "import sdom"`; success produces
no output. For System-first workflows, run `uv pip install "sdom[infrasys]"`
and confirm that `uv pip list` also shows `infrasys`.

## Run and verify your first solve

Follow the [Copperplate tutorial](../tutorials/copperplate.md). Run its
24-hour example from the checkout root and look for
`Copperplate termination: optimal`. Open the dispatch CSV and check that it
contains hours 1 through 24. The tutorial shows how to check the hourly
balance and find the installed wind capacity. If the run fails, see
[Troubleshooting](../how_to/running_and_outputs.md#troubleshooting).

## Next steps

- Follow the [two-area Zonal tutorial](../tutorials/two_area_zonal.md) if you
  need separate areas and inter-area transfer limits.
- [Prepare a scenario](../how_to/prepare_scenario.md) using your own data.
- Browse [other tutorials](../tutorials/index.md) for sensitivity or outage studies.

## Documentation migration notes

Pages formerly under `user_guide/` now live in their corresponding sections.
Old URLs redirect to the new pages, including links to specific headings.
Start at the section indexes to find the
canonical [input schemas](../data_inputs/index.md) and
[model equations](../formulation/index.md), with links between inputs and
the equations that use them.

The worked examples now provide downloadable scripts. Run them from a
checkout so they can read the input fixtures. Install the `infrasys` extra
for the System-first Copperplate, Zonal, results, and sensitivity workflows;
existing dictionary-based workflows remain supported.

For Pyomo, use [Inspecting the model](../how_to/exploring_model.md#inspecting-the-model)
to explore a model instance and [Pyomo model structure](../developer_guide/pyomo_model_structure.md)
to look up block ownership.
