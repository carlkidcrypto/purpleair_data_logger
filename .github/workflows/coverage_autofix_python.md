---
name: Coverage Autofix Python
on:
  schedule:
    - cron: "0 9 */3 * *"
  workflow_dispatch:
  skip-if-match:
    query: 'is:pr is:open head:automation/coverage-autofix-python label:automated-pr'
permissions:
  actions: read
  contents: read
  copilot-requests: write
safe-outputs:
  noop:
    report-as-issue: true
  create-pull-request:
    title-prefix: "[coverage-autofix-py] "
    labels: [automated-pr]
    draft: true
    preserve-branch-name: true
    if-no-changes: "ignore"
    allowed-base-branches: [main]
  add-labels:
    target: "*"
    allowed: [coverage, tests, python]
    max: 3
timeout-minutes: 20
max-ai-credits: 40
model: sonnet
network:
  allowed: [defaults, python]
tools:
  github: false
  edit:
  bash: true
imports:
  - carlkidcrypto/shared-workflows/shared/copilot-defaults.md@f28e00b87100cb559f0d890f66eeca8c5e347b1c
  - carlkidcrypto/shared-workflows/shared/safe-outputs-pr.md@f28e00b87100cb559f0d890f66eeca8c5e347b1c
  - carlkidcrypto/shared-workflows/shared/codecov-coverage.md@f28e00b87100cb559f0d890f66eeca8c5e347b1c
  - carlkidcrypto/shared-workflows/shared/pr-preflight-checklist.md@f28e00b87100cb559f0d890f66eeca8c5e347b1c
---

# Coverage Checks And Suggested Fixes

Run an end-to-end coverage health check for Python tests, then propose and
implement minimal, safe fixes that improve coverage and reliability.

## Hard Requirements

- Focus only on this repository; limit each run to at most 1 target test file (1–3 focused test cases).
- Prefer tests first when improving coverage; if no meaningful change is needed, emit `noop`.
- Do not open a new pull request if an open automation PR already exists for `automation/coverage-autofix-python`.

## Coverage Check Procedure

Use the pre-fetched Codecov summary (`/tmp/gh-aw/agent/codecov/summary.md`, dashboard: https://app.codecov.io/gh/carlkidcrypto/purpleair_data_logger) as the primary source of missed/partial lines in `purpleair_data_logger/*.py`.

If Codecov data is unavailable or you need to confirm locally:
```bash
python -m pip install -r tests/requirements.txt coverage requests_mock purpleair_api
cd tests && coverage run -m unittest && coverage xml -o coverage.xml && coverage report
```
Target: act if Python coverage is below 90% or tests reveal clear reliability gaps.

## Fix Strategy

- Prioritize uncovered branches/paths in `purpleair_data_logger/*.py`, brittle/flaky tests in `tests/`, or small correctness fixes.
- Add new tests to `tests/test_purpleair_data_logger.py` or `tests/test_purpleair_data_logger_helpers.py` (unittest style); use `requests_mock` for HTTP mocking.
- Do not modify `behave_tests/` unless the fix is specifically for a behaviour described there.
- Format modified Python files with `black` before opening the PR.

## Pull Request Output

- Branch: `automation/coverage-autofix-python` (base: `main`)
- Title: `[coverage-autofix-py] <short summary>`
- Include Python coverage before/after (if measurable), summary of tests added/updated, and any limitations.
- Best-effort supplemental labels: `coverage`, `tests`, `python` (non-critical if labeling fails).