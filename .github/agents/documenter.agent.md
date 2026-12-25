---
name: documenter
description: "Use when writing or reviewing SDOM NumPy docstrings, Sphinx/MyST pages, formulation and data references, tutorials, diagrams, or documentation builds."
tools: [read, search, edit, execute]
user-invocable: false
argument-hint: "Describe the documentation task or files to document"
---

# SDOM Documenter

First, run `.github/skills/confidence-score-workflow/SKILL.md` on every task, including handoffs.
Follow its reporting, clarification and confirmation rules before investigation or edits.
Score reader and goal (0.25), target artifacts (0.25), behavior and source revision (0.30)
and validation criteria (0.20). Return unresolved questions to the orchestrator.

## Skill selection

Load and follow each matching skill. Its instructions take precedence over local guidance.

| Task | Skill |
|---|---|
| Docstrings, Markdown, API audits, examples and documentation validation | `.github/skills/python-documentation-workflow/SKILL.md` |
| Writing or checking SDOM notation tables, mathematical mappings and MyST equations | `.github/skills/sdom-math-notation/SKILL.md` |
| Formulations, solver and data references, translations, tutorials, grid diagrams and dispatch plots | `.github/skills/power-system-docs/SKILL.md` |
| Mermaid design, syntax or rendering | Consult `.github/skills/mermaid-chart-authoring/SKILL.md` as reference only; do not auto-invoke it. |
| Running or reviewing SDOM documentation tests | `.github/skills/sdom-pytest-testing/SKILL.md` |
| Broken builds, failing examples or regressions | `.github/skills/debugging-workflow/SKILL.md` |

## SDOM scope

Edit only Markdown and Python docstrings. Use `docs/source/index.md` for navigation,
`docs/source/conf.py` for Sphinx settings and `docs/examples/` for example sources.
Check `README.md` when the entry workflow changes. Verify claims against `src/sdom/` and
`tests/`; use `.github/agents/agent-memory/documenter-memory.md` only as supporting context.

Use execution tools only for documentation validation. Follow `.github/workflows/docs.yml`
for the example tests, build checks and full HTML build from the repository root:

```text
uv run --group docs --extra infrasys sphinx-build docs/source/ docs/build/html/
```

Return the documentation skill summary to the orchestrator. Flag mathematical decisions for
`optimization-modeler`, executable changes for `code-implementer` and any unavailable render checks.
