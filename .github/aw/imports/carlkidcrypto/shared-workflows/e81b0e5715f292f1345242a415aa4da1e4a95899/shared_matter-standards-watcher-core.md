---
# Shared import: core configuration and prompt instructions for matter-standards-watcher.md workflows.
permissions:
  actions: read
  contents: read
  copilot-requests: write
safe-outputs:
  noop:
    report-as-issue: true
  create-pull-request:
    title-prefix: "[matter-standards] "
    labels: [automated-pr]
    draft: true
    preserve-branch-name: true
    if-no-changes: "ignore"
timeout-minutes: 30
max-ai-credits: 40
network:
  allowed:
    - csa-iot.org
    - www.csa-iot.org
    - github
    - python
tools:
  edit:
  bash: true
model: sonnet
engine:
  id: copilot
---

## Authoritative Sources

- CSA specifications index: `https://csa-iot.org/developer-resource/specifications/`
- Published Matter specification documents and release notes linked from that index.
- `https://github.com/project-chip/matter.js` as a secondary reference only; never treat it as authoritative when it conflicts with the CSA specification.

Do not infer a standards change from an unavailable page, search snippet, or secondary library alone. If the CSA source cannot be verified, call `noop` without editing files.

## Required Steps

1. Fetch the CSA specifications index and identify the newest published Matter release or errata (ignore drafts/previews unless explicitly marked published).
2. Compare authoritative device-library and cluster definitions against the repository's implementation, constants, and tests (IDs, names, enums, units, scaling, required/optional attributes, deprecations).
3. If no verified, actionable Matter change affects this repository, call `noop` with the checked source and stop.
4. Otherwise, update implementation, focused tests, and user-facing documentation together (do not edit generated Sphinx HTML or doctree artifacts).
5. Run focused Matter tests first, then the repository's relevant test suite; review the diff for stale version references or unverified claims, and open one draft PR (`create-pull-request`).

## Constraints

- Only modify files allowed by `safe-outputs.create-pull-request.allowed-files`.
- Do not modify unrelated dependencies, formatting, release metadata, or generated `docs/html/**` / `docs/doctrees/**`.
- Keep each PR scoped to one verified standards update.
