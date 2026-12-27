#!/usr/bin/env python3
"""Thin shim delegating icon asset generation to carlkidcrypto/shared-workflows."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import urllib.request
from pathlib import Path
from types import ModuleType
from typing import Sequence

SHARED_WORKFLOWS_REF = "e81b0e5715f292f1345242a415aa4da1e4a95899"
SCRIPT_NAME = "generate_icon_assets.py"
ROOT_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT_DIR / "purpleair_data_logger" / "gui" / "static"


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
