---
name: Docs Continuous Improvement
on:
  workflow_dispatch:
  schedule: every 3 days
  skip-if-match:
    query: 'is:pr is:open head:automation/docs-continuous-improvement label:documentation label:automated-pr'
permissions:
  actions: read
  contents: read
  copilot-requests: write
safe-outputs:
  noop:
    report-as-issue: true
  create-pull-request:
    title-prefix: "[docs-improvement] "
    labels: [documentation, automated-pr]
    draft: true
    preserve-branch-name: true
    recreate-ref: true
    if-no-changes: "ignore"
    base-branch: main
timeout-minutes: 15
max-ai-credits: 25
model: sonnet
imports:
  - carlkidcrypto/shared-workflows/shared/safe-outputs-pr.md@f28e00b87100cb559f0d890f66eeca8c5e347b1c
  - carlkidcrypto/shared-workflows/shared/docs-continuous-improvement-core.md@f28e00b87100cb559f0d890f66eeca8c5e347b1c
  - carlkidcrypto/shared-workflows/shared/pr-preflight-checklist.md@f28e00b87100cb559f0d890f66eeca8c5e347b1c
tools:
  github: false
  edit:
  bash: true
steps:
  - name: Pre-fetch and run docs audit
    run: |
      mkdir -p /tmp/gh-aw/agent
      if ! curl -fsSL --connect-timeout 10 --max-time 30 --retry 3 --retry-delay 2 --retry-max-time 90 --retry-all-errors \
        "https://raw.githubusercontent.com/carlkidcrypto/shared-workflows/75599aad2a535029909b7e47909b9a53e7e028c3/scripts/audit_docs.py" \
        -o /tmp/gh-aw/agent/audit_docs.py; then
        rm -f /tmp/gh-aw/agent/audit_docs.py
        echo "Audit unavailable: failed to fetch audit_docs.py" > /tmp/gh-aw/agent/docs_audit.txt
      fi
      if [ -f /tmp/gh-aw/agent/audit_docs.py ]; then
        python3 /tmp/gh-aw/agent/audit_docs.py --source-dir purpleair_data_logger > /tmp/gh-aw/agent/docs_audit.txt 2>&1 || true
        if [ -d "sphinx_docs_build/source" ]; then
          python3 -c "import importlib.util, pathlib; spec=importlib.util.spec_from_file_location('audit_docs','/tmp/gh-aw/agent/audit_docs.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); root=pathlib.Path('sphinx_docs_build/source'); [print(f'{f}:{ln}: {desc}') for f in sorted(root.rglob('*.rst')) if f.is_file() for ln,_,desc,_ in m.audit_file(f)]" >> /tmp/gh-aw/agent/docs_audit.txt 2>&1 || true
        fi
      fi
---

# Documentation Continuous Improvement

Review and improve repository documentation gradually over time.

## Scope

Audit and improve:

- `README.md`
- `sphinx_docs_build/source/*.rst`
- inline docstrings in Python files under `purpleair_data_logger/**`
- comments/doc text in interface/docs-related files where clearly incorrect or missing

## Hard Requirements & Scope Limits (Token Optimization)

- **Single-Target Scope**: Limit each run to at most 1–2 documentation files or 1 Python module's docstrings (1–3 focused improvements maximum). Do not attempt a repo-wide audit in a single run.
- **Bounded file reads**: Files larger than 20 KB must **not** be read in full. Use targeted `grep`, `head`, `tail`, or line-range views.
- **Turn Budget**: Complete inspection and edits within 10–12 turns. If no clear improvements are found, stop cleanly without editing.

## Goals

- Fix typos, grammar, and broken wording
- Fix inaccurate or misleading statements
- Improve clarity where current text could cause user confusion
- Add or correct missing/incorrect Python docstrings for public functions/classes
- Keep edits small and focused each run (no massive rewrites)

## Constraints

- Do not change API behavior or runtime logic; documentation-only edits
- Avoid changing generated artifacts (files under `docs/`)
- If no meaningful improvements are found, do not edit files

## Pull Request

If changes are made, create or update one PR:

- Branch: `automation/docs-continuous-improvement`
- Base: `main`
- Title style: `[docs-improvement] <short summary>`

PR body must include:

- Files updated
- Types of improvements (typos, clarifications, docstrings, etc.)
- Any follow-up documentation gaps discovered

## Pre-Computed Audit

- Read `/tmp/gh-aw/agent/docs_audit.txt` first (generated before the agent started). Never curl `raw.githubusercontent.com` or external URLs for `audit_docs.py` inside the sandbox.
- If `/tmp/gh-aw/agent/audit_docs.py` is present, re-run `python3 /tmp/gh-aw/agent/audit_docs.py --source-dir purpleair_data_logger` and scan `sphinx_docs_build/source/**/*.rst` via `audit_file()` (unpacking `ln, _, desc, _`) locally after edits to verify zero regressions.
- If `/tmp/gh-aw/agent/audit_docs.py` is unavailable (pre-fetch failed), do not attempt to download it; run targeted local validation on the modified files (RST/Sphinx syntax check, linter/formatter, or link/line-length check) instead.
