# Release Tools

Standardized automation and validation utilities for managing releases, version bumps, and documentation checks across `purpleair_data_logger`.

## Overview

The `release_tools/` directory provides release utilities for `purpleair_data_logger` following the unified `carlkidcrypto` ecosystem standard.

## Available Tools

### `release.sh` & `release_config.json`

`release.sh` is a thin shim pinned to `carlkidcrypto/shared-workflows/scripts/bump_version.py` and configured per repository via `release_tools/release_config.json`. It atomically bumps version strings across all tracked package, source, and documentation files.

- **Validation**: Supports CalSemVer (e.g. `2026.12.10`, `2026.12.10b0`) and SemVer 2.0.0 (`2026.12.10-beta.0`), rejecting invalid leading zeroes in CalSemVer months/days.
- **Auto-detection**: Automatically reads the current version from `version_source` (`setup.cfg`) in `release_tools/release_config.json`.
- **Safety checks**:
  - Preserves native PEP 440 vs. SemVer 2.0.0 formatting per manifest (`package.json`, `package-lock.json`, `*.csproj`).
  - Excludes historical files (`CHANGELOG.md`), generated HTML (`docs/**`), `.github/workflows/**` (external `purpleair_api` refs), and Matter specification files.

### Command-Line Usage

```bash
# Preview changes without modifying files
./release_tools/release.sh --dry-run 2026.12.10

# Bump version and automatically verify code formatting and tests
./release_tools/release.sh --verify 2026.12.10

# Bump version directly
./release_tools/release.sh 2026.12.10
```

### Options

| Flag | Long Option | Description |
| :--- | :--- | :--- |
| `-n` | `--dry-run` | Shows files that would be modified without writing changes. |
| `-v` | `--verify` | Runs Black formatting check on `conf.py` and `verify_commands` from `release_config.json`. |
| `--json` | `--json` | Emits machine-readable JSON output. |
| `-h` | `--help` | Displays help message and examples. |

---

## Managed File Touchpoints

When running `release.sh` in `purpleair_data_logger`, the following files are synchronized:

1. `setup.cfg` &mdash; Python package distribution version (`version = <VER>`)
2. `sphinx_docs_build/source/conf.py` &mdash; Sphinx documentation release variable (`release = "v<VER>"`)
3. `README.rst` &mdash; Documentation badges and release references

### Excluded Files

The following files are intentionally excluded from version bump scripts:
- `CHANGELOG.md` &mdash; Generated and maintained by `auto_change_log.md`
- `docs/**` &mdash; Built documentation deployment artifacts
- `sphinx_docs_build/landing/**` &mdash; Landing page and version matrix
- `tests/**` &mdash; Test suite files
- Matter-specific modules and dependencies

---

## Standard Release Checklist

1. **Create a release branch or worktree**:
   ```bash
   git checkout -b chore/bump-v1.6.0
   ```
2. **Execute version bump with verification**:
   ```bash
   ./release_tools/release.sh --verify 1.6.0
   ```
3. **Inspect the git status and diff**:
   ```bash
   git diff
   ```
4. **Commit and push**:
   ```bash
   git commit -am "chore: bump version to 1.6.0"
   git push -u origin chore/bump-v1.6.0
   ```
5. **Open Pull Request**:
   - Open a PR targeting `main`.
   - Wait for maintainer review and merge.
