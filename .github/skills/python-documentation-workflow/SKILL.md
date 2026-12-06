---
name: python-documentation-workflow
description: "Create and review Python docstrings and Markdown docs. Use when updating NumPy docstrings, auditing documentation quality, writing docs sections, and validating documentation completeness."
argument-hint: "Describe the docs task, target files, and expected output"
user-invocable: false
---

# Python Documentation Workflow

Reusable workflow for documentation-only tasks in Python repositories.

## Purpose
- Standardize Python documentation using NumPy-style docstrings for functions, classes, and modules.
- Define how to document scientific models, input data contracts, and runnable workflows.
- Keep the documentation aligned with the implementation, tests, and published version.

## Why NumPy Style
- Structured and consistent sections (`Parameters`, `Returns`, `Raises`, `Examples`).
- Readable in plain text and `help()` output.
- Well supported by Sphinx and similar tooling.
- Widely adopted in scientific and data-focused Python projects.

## Outcome
- Produce consistent NumPy-style docstrings for functions and classes.
- Keep Markdown documentation complete, navigable, and accurate.
- Return a concise change summary with quality checks.

## Use When
- Updating or adding Python docstrings.
- Auditing API docs for completeness.
- Writing or revising Markdown documentation.
- Documenting optimization equations, input schemas, or runnable examples.
- Reviewing docs quality after implementation changes.

## Constraints
- Do not implement product features or business logic.
- Limit edits to documentation artifacts (`.py` docstrings and `.md` files).

## Procedure

### 1. Gather Context
1. Read the target files and nearby examples to match local style.
2. Identify the reader, their task, and the version or source revision in scope. Compare published docs with local sources before declaring content missing.
3. Verify signatures, formulation selectors, defaults, units, and behavior against public exports, loaders, model builders, result collectors, tests, and CI. Treat contradictions as findings to resolve, not prose to reconcile by guessing.
4. Capture task-specific conventions from active agent and repository instructions.

### 2. Update Python Docstrings (NumPy)
1. Ensure each documented symbol has a one-line summary starting with a verb.
2. Add an extended description focused on behavior and intent.
3. Document parameters with types and constraints.
4. Document returns with type and meaning when values are returned.
5. Document raised exceptions when applicable.
6. Add `See Also`, `Notes`, and `References` when useful.
7. Add examples when usage could be ambiguous.

#### NumPy Section Breakdown
- `Summary` (required): one line, imperative mood.
- `Extended description` (recommended): behavior, assumptions, caveats.
- `Parameters` (required if applicable): `name : type` and clear descriptions.
- `Returns` (required if applicable): output type/name and meaning.
- `Raises` (when applicable): public exceptions with actionable trigger conditions; do not promise incidental exceptions.
- `See Also` (optional): related functions for discoverability.
- `Notes` (optional): algorithms, formulas, performance considerations.
- `References` (optional): papers, standards, URLs.
- `Examples` (when useful): a tested usage example or a link to a tested workflow.

#### Function Template
```python
def function_name(param1, param2, *, keyword_param=None):
    """Short one-line summary starting with verb.

    Extended description focused on behavior and intent.

    Parameters
    ----------
    param1 : type
        Description of param1.
    param2 : type
        Description of param2.
    keyword_param : type, optional
        Description of keyword_param. Default is None.

    Returns
    -------
    type
        Description of return value.

    Raises
    ------
    ValueError
        When input values are invalid.

    See Also
    --------
    related_function : Brief description of relationship.

    Notes
    -----
    Optional implementation notes, formulas, or caveats.

    References
    ----------
    .. [1] https://example.com/reference

    Examples
    --------
    >>> result = function_name(1, 2)
    >>> result
    3
    """
```

#### Class Template
```python
class ClassName:
    """Short one-line summary starting with verb.

    Extended description of the class purpose.

    Parameters
    ----------
    param1 : type
        Description of constructor parameter.

    Attributes
    ----------
    attr1 : type
        Description of public attribute.

    Methods
    -------
    method_name(param)
        Brief description of method purpose.

    Examples
    --------
    >>> obj = ClassName(param1="value")
    >>> obj.method_name()
    """
```

#### Module Template
```python
"""One-line summary of the module.

Extended description of module purpose and scope.

Classes
-------
ClassName
    Brief description.

Functions
---------
function_name
    Brief description.

Constants
---------
CONSTANT_NAME : type
    Description.

Examples
--------
>>> import module_name
>>> module_name.function_name(...)
"""
```

#### Type Hints and Docstrings
- Keep both type hints and docstrings.
- Type hints support static analysis; docstrings provide behavior context and usage guidance.

### 3. Choose the Page Type and Tone

| Reader need | Page type | Contents |
| --- | --- | --- |
| Start using the project | Getting Started | Prerequisites, install, first result, and where to go next |
| Learn a workflow | Tutorial | One complete scenario, runnable steps, and an observable result |
| Solve a known problem | How-To | Inputs and prerequisites, steps, verification, and recovery |
| Understand model choices | Concepts | Assumptions, trade-offs, and links to equations |
| Verify a contract | Formulation, data, or API reference | Complete equations, exact schemas, or callable contracts, each in its own reference |
| Contribute changes | Developer Guide | Architecture, local setup, tests, documentation builds, and release procedures |

Keep one canonical home for each contract; use relative cross-links rather
than copying equations, parameter tables, or signatures. Use one page title,
ordered headings, and language tags on code fences. Use declarative prose
for facts and imperative steps for tasks. Name the actor and outcome;
avoid conversational asides, PR commentary, and unexplained shorthand.

### 4. Document Errors and Version Boundaries

- State valid configurations first: required inputs, accepted values,
  defaults, units, and supported combinations. In a guide, explain the
  visible effect of a failure and how to recover. For example: "Use an empty
  output directory or move unrelated files before regenerating plots."
- In a schema reference, give the condition, affected field or file, and
  correction. In an API `Raises` section, name the exception only when it
  is a supported contract callers can act on. Distinguish invalid input,
  configuration warnings, solver infeasibility, and unavailable outputs.
- Put behavior changes and upgrade steps in release notes or a migration
  guide. Put private mechanisms (such as file-ownership manifests), temporary
  workarounds, low-level error handling, and implementation rationale in
  developer documentation or source notes if readers there need them.
  Keep supported compatibility requirements user-facing when they affect
  what the reader can run.

### 5. Specify Mathematical Formulations

1. State the model scope, objective, time resolution and boundary conditions,
   and the selectors that activate each variant. Separate formulation equations
   from post-solve calculations and reporting conventions.
2. Define sets and indices first, then parameters, decision variables, and
   derived expressions. For each symbol give its meaning, index set, units,
   and domain when applicable. Use the existing project notation; explicitly
   define any extension, such as an area index or an oriented line.
3. Use LaTeX in MyST (`$...$` inline; labeled `{math}` blocks for referenced
   equations). Use `\mathcal{}` for sets, consistent subscripts for indices,
   and `\mathrm{}` for unit symbols. Number or label objective and constraint
   families with stable, descriptive labels; reference them with `{eq}` or
   link to the corresponding labeled section.
4. State the index range for every equation, including asset ownership,
   time boundaries, and special or empty sets. Explain step duration and
   weights where they convert MW to MWh or scale costs; do not assume variable
   timesteps are supported. Show objective units, sign conventions, and
   domains (continuous, integer, or binary). Use `aligned` where it improves
   readability.
5. Show shared equations once. For a model extension, give the index
   substitutions and state exactly which equations are retained, replaced,
   added, or unsupported. Verify each family against the active builder and
   representative tests. Link input parameters to canonical file/field rows;
   keep Pyomo ownership and private helper details in implementation reference.

### 6. Specify Input Data

- Begin with a file inventory: `Filename | Requirement | Applies when |
  Purpose`. Use **Mandatory**, **Conditional** (mandatory when the stated
  predicate holds), or **Optional** (with omission behavior). Distinguish
  file presence from column presence and blank-cell handling.
- For each file use `Column name or pattern | CSV data type | Requirement |
  Units | Meaning and validation | Mathematical mapping`. Use exact spelling
  and case, and state allowed ranges or values, defaults, keys, and joins.
  Document the row grain, index/time conventions, and how dynamic headers
  expand. Add per-key specifications for wide/transposed tables and
  selector/scalar rows whose meaning or units vary by key.
- Specify on-disk units separately from any internal scaling; distinguish
  fractions from percentages, power from energy, and annualized costs from
  per-MWh rates. Mark IDs and metadata as such. Map numerical inputs to
  symbols and stable equation links; map identifiers to sets or ownership,
  selectors to equation families, and metadata to "No equation".
- Link back to the schema from formulation parameters. Show a valid fixture
  or a tested excerpt. Check conditional files, modes, and cross-file rules
  against the parser, loader, validators, and data fixtures.

### 7. Keep Examples Executable

1. Keep each runnable workflow in a canonical, version-controlled script,
   command file, or small testable example. Include the exact tested source
   or marked ranges with Sphinx `literalinclude`; do not paste a second
   executable copy. Where native doctests are more appropriate (e.g., a
   small NumPy docstring example), treat the collected text as the canonical
   source and execute it in CI.
2. State the invocation directory, dependencies, inputs, output location,
   and success criteria. Mark fragments, pseudo-code, and sample output
   explicitly; never present them as runnable. For a multi-block tutorial,
   make setup and execution order visible, and test the complete script.
3. Use short, deterministic fixtures, temporary outputs, and an available
   solver. Assert meaningful results (such as optimal status, balances,
   output schemas, or files), not merely process exit. Provision optional
   dependencies for documented workflows in a dedicated CI job or step.
4. Run the example suite and the docs build on changes to docs, example
   sources, fixtures, and runtime code or dependencies. Fail on missing
   includes or markers, untested runnable snippets, unexpected skips, and
   failed assertions. A successful Sphinx build does not execute examples.

### 8. Apply Docstring Style Rules
1. Use imperative mood in summaries (`Calculate...`, `Load...`, `Validate...`).
2. Capitalize and punctuate parameter descriptions.
3. Use 4-space indentation for wrapped descriptions.
4. Keep section spacing clean with one blank line between sections.

### 9. Check Common Parameter Patterns
1. File paths: `str or Path`.
2. Array-like inputs: `array-like of shape (...)`.
3. Enumerated choices: `{'opt1', 'opt2'}`.
4. Optional callbacks: `callable, optional` with signature notes.

### 10. Avoid Anti-patterns
1. Do not use overly terse summaries without sectioned details for non-trivial behavior.
2. Do not use `name(type):` syntax in NumPy sections.
3. Do not omit `Returns` when values are returned.

## Completion Criteria
- Docstrings follow NumPy structure and are internally consistent for all updated symbols.
- The page type fits the task; user guides describe actionable public behavior, not release history or internal mechanics.
- Affected schema requirements, units, symbols, equation labels, and cross-links agree with the implementation and tests.
- Run the relevant example tests and documentation checks. Verify includes, links, anchors, and rendering in the built site when affected. Report any checks that could not run.
- No feature logic changes were introduced.
- A final summary lists modified files and key documentation updates.

## Quick Validation Tools (Optional)
- `uv run pytest tests/test_docs_build.py` (SDOM)
- `uv run sphinx-build -b html docs/source docs/build/html` (SDOM)
- `python -m doctest module_name.py`
- `pydocstyle module_name.py`

## Return Summary Format
```markdown
## Documentation Summary

### Task Completed
[Brief description]

### Files Modified
- path/to/file.py - Updated docstrings for [...]
- docs/path/file.md - Added/updated section on [...]

### Quality Checks
1. [Check performed]
2. [Check performed]

### Notes
[Assumptions, limitations, or follow-ups]
```
