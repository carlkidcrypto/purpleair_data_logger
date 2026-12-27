#!/usr/bin/env python3
"""Thin shim delegating native library bundling to carlkidcrypto/shared-workflows."""

from __future__ import annotations

from pathlib import Path

try:
    from _shared_workflows_loader import load_shared_script
except ModuleNotFoundError:
    from tools._shared_workflows_loader import load_shared_script

SCRIPT_NAME = "bundle_native_package.py"
DEFAULT_PROJECT = "purpleair_data_logger"

_shared = load_shared_script(SCRIPT_NAME)
PROJECT_PRESETS = _shared.PROJECT_PRESETS
ProjectPreset = _shared.ProjectPreset
verify_self_contained = _shared.verify_self_contained


def collect_search_dirs(
    extra_search_dirs: list[Path] | None = None,
    project: str | None = DEFAULT_PROJECT,
    lib_names: list[str] | None = None,
    extra_env_vars: list[str] | None = None,
) -> list[Path]:
    """Collect runtime library search directories with purpleair_data_logger defaults."""
    return _shared.collect_search_dirs(
        extra_search_dirs=extra_search_dirs,
        project=project,
        lib_names=lib_names,
        extra_env_vars=extra_env_vars,
    )


def bundle_artifact(
    artifact: Path,
    libs_dir: Path | None = None,
    extra_search_dirs: list[Path] | None = None,
    project: str | None = DEFAULT_PROJECT,
    lib_names: list[str] | None = None,
    extra_env_vars: list[str] | None = None,
) -> dict[str, object]:
    """Bundle non-OS native libraries for artifact with purpleair_data_logger defaults."""
    return _shared.bundle_artifact(
        artifact,
        libs_dir=libs_dir,
        extra_search_dirs=extra_search_dirs,
        project=project,
        lib_names=lib_names,
        extra_env_vars=extra_env_vars,
    )


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint delegating to shared-workflows with --project purpleair_data_logger."""
    return int(_shared.main(argv, default_project=DEFAULT_PROJECT))


if __name__ == "__main__":
    raise SystemExit(main())
