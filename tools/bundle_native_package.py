#!/usr/bin/env python3
"""Thin shim delegating native library bundling to carlkidcrypto/shared-workflows."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import urllib.request
from pathlib import Path
from types import ModuleType

SHARED_WORKFLOWS_REF = "e81b0e5715f292f1345242a415aa4da1e4a95899"
SCRIPT_NAME = "bundle_native_package.py"
DEFAULT_PROJECT = "purpleair_data_logger"
ROOT_DIR = Path(__file__).resolve().parent.parent


def _resolve_shared_script() -> Path:
    sibling = ROOT_DIR.parent / "shared-workflows" / "scripts" / SCRIPT_NAME
    if sibling.is_file():
        return sibling
    cache_dir = (
        Path(tempfile.gettempdir())
        / "carlkidcrypto-shared-workflows"
        / SHARED_WORKFLOWS_REF
    )
    cached = cache_dir / SCRIPT_NAME
    if not cached.is_file():
        cache_dir.mkdir(parents=True, exist_ok=True)
        url = (
            "https://raw.githubusercontent.com/carlkidcrypto/shared-workflows/"
            f"{SHARED_WORKFLOWS_REF}/scripts/{SCRIPT_NAME}"
        )
        tmp = cache_dir / f".{SCRIPT_NAME}.tmp"
        with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310
            tmp.write_bytes(resp.read())
        tmp.replace(cached)
    return cached


def _load_shared_module() -> ModuleType:
    script_path = _resolve_shared_script()
    mod_name = f"_shared_{script_path.stem}"
    spec = importlib.util.spec_from_file_location(mod_name, script_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load shared script: {script_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    spec.loader.exec_module(module)
    return module


_shared = _load_shared_module()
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
