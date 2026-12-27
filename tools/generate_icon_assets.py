#!/usr/bin/env python3
"""Thin shim delegating icon asset generation to carlkidcrypto/shared-workflows."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

try:
    from _shared_workflows_loader import ROOT_DIR, load_shared_script
except ModuleNotFoundError:
    from tools._shared_workflows_loader import ROOT_DIR, load_shared_script

SCRIPT_NAME = "generate_icon_assets.py"
STATIC_DIR = ROOT_DIR / "purpleair_data_logger" / "gui" / "static"

_shared = load_shared_script(SCRIPT_NAME)
write_ico = _shared.write_ico
resolve_logo_source = _shared.resolve_logo_source


def build_icons(
    static_dir: Path = STATIC_DIR,
    *,
    svg_favicon: Path | None = None,
    logo_candidates: Sequence[Path] = (),
    logo_output_name: str = "purpleair_logo.png",
    logo_output_size: int = 512,
    logo_crop_size: int = 0,
) -> list[Path]:
    """Generate browser favicons and desktop launcher icons for purpleair_data_logger."""
    return _shared.build_icons(
        static_dir,
        svg_favicon=svg_favicon,
        logo_candidates=logo_candidates,
        logo_output_name=logo_output_name,
        logo_output_size=logo_output_size,
        logo_crop_size=logo_crop_size,
    )


def _has_flag(args: Sequence[str], flag: str) -> bool:
    return any(a == flag or a.startswith(f"{flag}=") for a in args)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint delegating to shared-workflows with purpleair_data_logger defaults."""
    args = list(sys.argv[1:] if argv is None else argv)
    prefix: list[str] = []
    if not _has_flag(args, "--static-dir"):
        prefix.extend(["--static-dir", str(STATIC_DIR)])
    if not _has_flag(args, "--logo-output-name"):
        prefix.extend(["--logo-output-name", "purpleair_logo.png"])
    if not _has_flag(args, "--logo-output-size"):
        prefix.extend(["--logo-output-size", "512"])
    return int(_shared.main([*prefix, *args]))


if __name__ == "__main__":
    raise SystemExit(main())
