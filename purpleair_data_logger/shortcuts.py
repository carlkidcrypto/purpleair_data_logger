"""Cross-platform Desktop and Start Menu shortcut installer for PurpleAir Data Logger.

Creates Smart App Control-safe Windows `.lnk` shortcuts targeting the active signed
``pythonw.exe`` / ``python.exe`` (rather than unsigned pip ``.exe`` launcher shims),
as well as Linux ``.desktop`` entries and macOS ``.command`` launchers.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
from typing import Sequence

APP_DISPLAY_NAME = "PurpleAir Data Logger"
APP_SLUG = "purpleair-data-logger"
APP_APPDATA_DIR = "PurpleAirDataLogger"
CLI_MODULE = "purpleair_data_logger.cli"
APP_DESCRIPTION = "PurpleAir Data Logger Desktop Studio"


def resolve_gui_python(
    executable: str | Path | None = None, platform: str | None = None
) -> Path:
    """Return ``pythonw.exe`` next to ``sys.executable`` on Windows when present."""
    plat = platform or sys.platform
    exe = Path(executable or sys.executable)
    if plat == "win32" and exe.name.lower() == "python.exe":
        pythonw = exe.with_name("pythonw.exe")
        if pythonw.is_file():
            return pythonw
    return exe


def resolve_icon_path(platform: str | None = None) -> Path | None:
    """Locate the bundled application icon inside ``purpleair_data_logger/gui/static``."""
    plat = platform or sys.platform
    static_dir = Path(__file__).resolve().parent / "gui" / "static"
    candidates = (
        ("app_icon.ico", "app_icon.png")
        if plat == "win32"
        else ("app_icon.png", "app_icon.ico")
    )
    for name in candidates:
        path = static_dir / name
        if path.is_file():
            return path
    return None


def _ps_single_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def build_windows_shortcut_script(
    *,
    target_exe: Path,
    arguments: str,
    working_dir: Path,
    icon_path: Path | None,
    desktop: bool = True,
    start_menu: bool = True,
) -> str:
    """Build a PowerShell script that creates Windows ``.lnk`` shortcuts via WScript.Shell."""
    lines = [
        "$ErrorActionPreference = 'Stop'",
        f"New-Item -ItemType Directory -Force -Path {_ps_single_quote(str(working_dir))} | Out-Null",
        "$wsh = New-Object -ComObject WScript.Shell",
        "$dirs = @()",
    ]
    if desktop:
        lines.append("$dirs += [Environment]::GetFolderPath('Desktop')")
    if start_menu:
        lines.append(
            "$dirs += (Join-Path $env:APPDATA 'Microsoft\\Windows\\Start Menu\\Programs')"
        )
    lines.extend(
        [
            "foreach ($dir in $dirs) {",
            "  if (-not $dir) { continue }",
            "  New-Item -ItemType Directory -Force -Path $dir | Out-Null",
            f"  $lnk = Join-Path $dir {_ps_single_quote(APP_DISPLAY_NAME + '.lnk')}",
            "  $sc = $wsh.CreateShortcut($lnk)",
            f"  $sc.TargetPath = {_ps_single_quote(str(target_exe))}",
            f"  $sc.Arguments = {_ps_single_quote(arguments)}",
            f"  $sc.WorkingDirectory = {_ps_single_quote(str(working_dir))}",
            f"  $sc.Description = {_ps_single_quote(APP_DESCRIPTION)}",
        ]
    )
    if icon_path is not None:
        lines.append(f"  $sc.IconLocation = {_ps_single_quote(str(icon_path) + ',0')}")
    lines.extend(
        [
            "  $sc.Save()",
            "  Write-Output $lnk",
            "}",
        ]
    )
    return "\n".join(lines)


def install_shortcuts(
    *,
    frontend: str = "tk",
    desktop: bool = True,
    start_menu: bool = True,
    dry_run: bool = False,
    platform: str | None = None,
    executable: str | Path | None = None,
    home_dir: Path | None = None,
) -> list[str]:
    """Create Desktop and/or Start Menu shortcuts for the current OS."""
    plat = platform or sys.platform
    py_exe = resolve_gui_python(executable=executable, platform=plat)
    icon_path = resolve_icon_path(platform=plat)
    args_str = f"-m {CLI_MODULE} gui --frontend {frontend}"

    if not desktop and not start_menu:
        return []

    if plat == "win32":
        appdata = Path(os.environ.get("APPDATA") or (home_dir or Path.home()))
        working_dir = appdata / APP_APPDATA_DIR
        script = build_windows_shortcut_script(
            target_exe=py_exe,
            arguments=args_str,
            working_dir=working_dir,
            icon_path=icon_path,
            desktop=desktop,
            start_menu=start_menu,
        )
        if dry_run:
            planned = []
            if desktop:
                planned.append(
                    f"<Desktop>\\{APP_DISPLAY_NAME}.lnk -> {py_exe} {args_str}"
                )
            if start_menu:
                planned.append(
                    f"<StartMenu>\\{APP_DISPLAY_NAME}.lnk -> {py_exe} {args_str}"
                )
            return planned
        proc = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True,
            text=True,
            check=True,
        )
        return [line.strip() for line in proc.stdout.splitlines() if line.strip()]

    home = home_dir or Path.home()
    created: list[str] = []

    if plat == "darwin":
        if desktop:
            launcher = home / "Desktop" / f"{APP_DISPLAY_NAME}.command"
            content = f'#!/bin/bash\nexec "{py_exe}" {args_str}\n'
            if not dry_run:
                launcher.parent.mkdir(parents=True, exist_ok=True)
                launcher.write_text(content, encoding="utf-8")
                launcher.chmod(0o755)
            created.append(str(launcher))
        return created

    entry = "\n".join(
        [
            "[Desktop Entry]",
            "Type=Application",
            f"Name={APP_DISPLAY_NAME}",
            f"Comment={APP_DESCRIPTION}",
            f'Exec="{py_exe}" {args_str}',
            f"Icon={icon_path}" if icon_path else f"Icon={APP_SLUG}",
            "Terminal=false",
            "Categories=Utility;Science;Monitor;",
            "",
        ]
    )
    targets: list[Path] = []
    if start_menu:
        targets.append(
            home / ".local" / "share" / "applications" / f"{APP_SLUG}.desktop"
        )
    if desktop:
        targets.append(home / "Desktop" / f"{APP_SLUG}.desktop")

    for target in targets:
        if not dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(entry, encoding="utf-8")
            target.chmod(0o755)
        created.append(str(target))
    return created


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for ``install-shortcuts``."""
    parser = argparse.ArgumentParser(
        prog=f"{APP_SLUG} install-shortcuts",
        description=f"Create Desktop and Start Menu shortcuts for {APP_DISPLAY_NAME}.",
    )
    parser.add_argument(
        "--frontend",
        choices=("tk", "web"),
        default="tk",
        help="GUI frontend to launch from the shortcut (default: tk).",
    )
    parser.add_argument(
        "--no-desktop",
        action="store_true",
        help="Skip creating a Desktop shortcut.",
    )
    parser.add_argument(
        "--no-start-menu",
        action="store_true",
        help="Skip creating a Start Menu / Applications menu shortcut.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned shortcuts without creating files.",
    )
    ns = parser.parse_args(list(argv) if argv is not None else [])
    paths = install_shortcuts(
        frontend=ns.frontend,
        desktop=not ns.no_desktop,
        start_menu=not ns.no_start_menu,
        dry_run=ns.dry_run,
    )
    prefix = "[dry-run] " if ns.dry_run else "Created shortcut: "
    for p in paths:
        print(f"{prefix}{p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
