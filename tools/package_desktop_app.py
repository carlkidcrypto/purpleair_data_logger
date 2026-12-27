#!/usr/bin/env python3
"""Thin shim delegating desktop app packaging to carlkidcrypto/shared-workflows."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import subprocess
import sys

try:
    from _shared_workflows_loader import ROOT_DIR, load_shared_script
except ModuleNotFoundError:
    from tools._shared_workflows_loader import ROOT_DIR, load_shared_script

SCRIPT_NAME = "package_desktop_app.py"
DEFAULT_PRESET = "purpleair_data_logger"

_shared = load_shared_script(SCRIPT_NAME)
APP_PRESETS = _shared.APP_PRESETS
DesktopAppConfig = _shared.DesktopAppConfig
DEFAULT_CONFIG = replace(APP_PRESETS[DEFAULT_PRESET], repo_root=ROOT_DIR)

build_arg_parser = _shared.build_arg_parser
build_deb_package = _shared.build_deb_package
find_iscc_compiler = _shared.find_iscc_compiler
find_makeappx = _shared.find_makeappx
format_msix_version = _shared.format_msix_version
resolve_platform = _shared.resolve_platform


def read_version(config: DesktopAppConfig | None = None) -> str:
    """Read the current purpleair_data_logger CalSemVer string."""
    return str(_shared.read_version(config or DEFAULT_CONFIG))


def build_pyinstaller_cmd(
    target_os: str,
    version: str,
    dist_dir: Path,
    build_dir: Path,
) -> list[str]:
    """Assemble the PyInstaller command for purpleair_data_logger."""
    _ = version
    return list(
        _shared.build_pyinstaller_cmd(DEFAULT_CONFIG, target_os, dist_dir, build_dir)
    )


def package_macos_dmg(dist_dir: Path, version: str, arch: str) -> Path:
    """Wrap PurpleAirDataLogger.app into a compressed macOS DMG and ZIP."""
    return _shared.package_macos_dmg(DEFAULT_CONFIG, dist_dir, version, arch)


def build_msix_package(
    dist_dir: Path,
    exe_src: Path,
    version: str,
    arch: str,
) -> Path | None:
    """Build a Windows Store-ready .msix package using MakeAppx.exe."""
    orig_find_makeappx = _shared.find_makeappx
    _shared.find_makeappx = find_makeappx
    try:
        return _shared.build_msix_package(
            DEFAULT_CONFIG, dist_dir, exe_src, version, arch
        )
    finally:
        _shared.find_makeappx = orig_find_makeappx


def package_windows_artifacts(
    dist_dir: Path,
    version: str,
    arch: str,
    skip_installer: bool = False,
) -> list[Path]:
    """Generate standalone Windows artifacts for purpleair_data_logger."""
    return _shared.package_windows_artifacts(
        DEFAULT_CONFIG, dist_dir, version, arch, skip_installer=skip_installer
    )


def package_linux_artifacts(
    dist_dir: Path,
    version: str,
    arch: str,
    skip_deb: bool = False,
    skip_rpm: bool = False,
) -> list[Path]:
    """Generate standalone Linux artifacts for purpleair_data_logger."""
    return _shared.package_linux_artifacts(
        DEFAULT_CONFIG,
        dist_dir,
        version,
        arch,
        skip_deb=skip_deb,
        skip_rpm=skip_rpm,
    )


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint delegating to shared-workflows with --preset purpleair_data_logger."""
    args = list(sys.argv[1:] if argv is None else argv)
    prefix: list[str] = []
    if not any(a == "--repo-root" or a.startswith("--repo-root=") for a in args):
        prefix.extend(["--repo-root", str(ROOT_DIR)])
    return int(_shared.main([*prefix, *args], default_preset=DEFAULT_PRESET))


if __name__ == "__main__":
    raise SystemExit(main())
