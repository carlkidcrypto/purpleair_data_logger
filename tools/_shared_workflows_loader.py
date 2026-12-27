#!/usr/bin/env python3
"""Shared loader for carlkidcrypto/shared-workflows helper scripts."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import urllib.request
from pathlib import Path
from types import ModuleType

SHARED_WORKFLOWS_REF = "e81b0e5715f292f1345242a415aa4da1e4a95899"
ROOT_DIR = Path(__file__).resolve().parent.parent


def resolve_shared_script(
    script_name: str,
    *,
    ref: str = SHARED_WORKFLOWS_REF,
    root_dir: Path = ROOT_DIR,
) -> Path:
    """Locate script_name in a sibling shared-workflows checkout or download and cache it."""
    sibling = root_dir.parent / "shared-workflows" / "scripts" / script_name
    if sibling.is_file():
        return sibling
    cache_dir = Path(tempfile.gettempdir()) / "carlkidcrypto-shared-workflows" / ref
    cached = cache_dir / script_name
    if not cached.is_file():
        cache_dir.mkdir(parents=True, exist_ok=True)
        url = (
            "https://raw.githubusercontent.com/carlkidcrypto/shared-workflows/"
            f"{ref}/scripts/{script_name}"
        )
        tmp = cache_dir / f".{script_name}.tmp"
        with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310
            tmp.write_bytes(resp.read())
        tmp.replace(cached)
    return cached


def load_shared_script(
    script_name: str,
    *,
    ref: str = SHARED_WORKFLOWS_REF,
    root_dir: Path = ROOT_DIR,
) -> ModuleType:
    """Import and return a script module from carlkidcrypto/shared-workflows."""
    script_path = resolve_shared_script(script_name, ref=ref, root_dir=root_dir)
    mod_name = f"_shared_{script_path.stem}"
    existing = sys.modules.get(mod_name)
    if existing is not None:
        return existing
    spec = importlib.util.spec_from_file_location(mod_name, script_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load shared script: {script_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    spec.loader.exec_module(module)
    return module
