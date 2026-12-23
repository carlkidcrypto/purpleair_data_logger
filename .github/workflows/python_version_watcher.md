---
name: Python Version Watcher

on:
  schedule:
    - cron: "0 9 1 * *"
  workflow_dispatch:
  skip-if-match:
    query: "is:pr is:open head:automation/python-version-watcher label:automated-pr"

permissions:
  actions: read
  contents: read
  copilot-requests: write

timeout-minutes: 15
max-ai-credits: 25
model: sonnet

safe-outputs:
  create-pull-request:
    recreate-ref: true
    allowed-files:
      - setup.cfg
      - pyproject.toml
      - .github/workflows/tests.yml

imports:
  - carlkidcrypto/shared-workflows/shared/python-version-watcher-core.md@15a01813136d3b32f1bbfc61e642c3c9d29adf6c
  - carlkidcrypto/shared-workflows/shared/pr-preflight-checklist.md@15a01813136d3b32f1bbfc61e642c3c9d29adf6c
---

## Repository Targets

- `setup.cfg` (`python_requires` range `>=<min>,<3.<max_minor + 1>`, `[tool:black]` `target-version` list)
- `pyproject.toml` (`requires-python` / classifiers if applicable)
- `.github/workflows/tests.yml` (`python-version` matrix list)
- Keep `.github/workflows/sphinx_build.yml` on Python 3.14+.
- Branch: `automation/python-version-watcher` against `main`.
