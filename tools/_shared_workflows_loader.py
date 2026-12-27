#!/usr/bin/env python3
"""Shared loader for carlkidcrypto/shared-workflows helper scripts."""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from types import ModuleType

SHARED_WORKFLOWS_REF = "e81b0e5715f292f1345242a415aa4da1e4a95899"
ROOT_DIR = Path(__file__).resolve().parent.parent
_RETRYABLE_HTTP_STATUS = frozenset({429, 500, 502, 503, 504})
_DOWNLOAD_MAX_ATTEMPTS = 5
_DOWNLOAD_INITIAL_DELAY_S = 1.0


def _download_script(
    url: str,
    *,
    max_attempts: int = _DOWNLOAD_MAX_ATTEMPTS,
    initial_delay: float = _DOWNLOAD_INITIAL_DELAY_S,
    timeout: float = 30.0,
) -> bytes:
    """Download *url* with exponential backoff on transient HTTP/network errors."""
    last_exc: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "purpleair_data_logger-shared-workflows-loader"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code not in _RETRYABLE_HTTP_STATUS or attempt == max_attempts:
                raise
            last_exc = exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if attempt == max_attempts:
                raise
            last_exc = exc
        time.sleep(initial_delay * (2 ** (attempt - 1)))
    if last_exc is not None:  # pragma: no cover - defensive
        raise last_exc
    raise RuntimeError(f"Failed to download shared script: {url}")  # pragma: no cover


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
        data = _download_script(url)
        tmp = cache_dir / f".{script_name}.{os.getpid()}.tmp"
        try:
            tmp.write_bytes(data)
            tmp.replace(cached)
        except Exception:
            tmp.unlink(missing_ok=True)
            raise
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
