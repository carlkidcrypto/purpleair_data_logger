---
name: Matter Data Logger Standards Watcher
description: Monitor Matter standards releases and propose synchronized Matter data logger, test, and documentation updates.
on:
  schedule:
    - cron: "0 9 1 * *"
  workflow_dispatch:
  skip-if-match:
    query: "is:pr is:open head:automation/matter-data-logger-standards-watcher label:automated-pr"

permissions:
  actions: read
  contents: read
  copilot-requests: write

timeout-minutes: 30
max-ai-credits: 40
model: sonnet

safe-outputs:
  create-pull-request:
    title-prefix: "[matter-data-logger] "
    allowed-files:
      - purpleair_data_logger/PurpleAirMatterDataLogger.py
      - purpleair_data_logger/PurpleAirMatterDataLoggerConstants.py
      - tests/test_purpleair_matter_data_logger.py
      - README.md
      - docs/**
      - sphinx_docs_build/source/**

imports:
  - carlkidcrypto/shared-workflows/shared/matter-standards-watcher-core.md@1713fb5e0ec5186fb3b94f9e8db228240178ba37
  - carlkidcrypto/shared-workflows/shared/pr-preflight-checklist.md@1713fb5e0ec5186fb3b94f9e8db228240178ba37
---

## Review scope

The repository currently documents Matter 1.5.1 as its baseline. The data logger delegates
sensor-to-Matter conversion to `purpleair_api.PurpleAirMatterConverter`. This watcher owns the
data logger's integration, HTTP representation, tests, and documentation.

Inspect the current Matter version, device type IDs, cluster IDs, attribute IDs, enum values,
measurement units, scaling and encoding rules, required and optional cluster mappings, and source
references in:

- `purpleair_data_logger/PurpleAirMatterDataLogger.py`
- `purpleair_data_logger/PurpleAirMatterDataLoggerConstants.py`
- `tests/test_purpleair_matter_data_logger.py`
- `README.md`
- `docs/**` and `sphinx_docs_build/source/**`

Also verify that the logger's documented `purpleair_api` minimum version and the converter call
contract remain compatible. Use the published `purpleair_api` package or repository only for
confirming the converter interface, never as authority for the Matter standard itself.

## Repository constraints

- If a required converter change belongs in `purpleair_api`, describe that compatibility
  requirement in the PR and do not implement unrelated API changes in this repository.
- Preserve the public Python API and HTTP routes unless the standard requires a change, and do
  not add speculative, vendor-specific, or bridge-specific behavior.
- Do not modify `purpleair_api` or `tests/requirements.txt` (its `purpleair_api` pin is
  maintained independently by Dependabot).
- Do not remove existing mappings solely because a secondary implementation omits them.
- Create the draft PR on branch `automation/matter-data-logger-standards-watcher` against `main`.
