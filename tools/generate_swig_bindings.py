#!/usr/bin/env python3
"""Thin shim delegating multi-language SWIG codegen to carlkidcrypto/shared-workflows."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path
from types import ModuleType
from typing import Sequence

SHARED_WORKFLOWS_REF = "e81b0e5715f292f1345242a415aa4da1e4a95899"
SCRIPT_NAME = "generate_swig_bindings.py"
ROOT = Path(__file__).resolve().parent.parent
INTERFACE_FILE = ROOT / "interface" / "purpleair_data_logger.i"
INCLUDE_DIR = ROOT / "include"
INTERFACE_DIR = ROOT / "interface"


def _resolve_shared_script() -> Path:
    sibling = ROOT.parent / "shared-workflows" / "scripts" / SCRIPT_NAME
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
SUPPORTED_LANGUAGES = _shared.SUPPORTED_LANGUAGES
SwigGenerationConfig = _shared.SwigGenerationConfig
validate_swig_executable = _shared.validate_swig_executable
build_language_flags = _shared.build_language_flags

DEFAULT_CONFIG = SwigGenerationConfig(
    interface_file=INTERFACE_FILE,
    include_dirs=(INCLUDE_DIR, INTERFACE_DIR),
    python_threads=True,
    csharp_namespace="PurpleAirDataLogger",
    csharp_dllimport="purpleair_data_logger_csharp",
    wrapper_pattern="{stem}_{lang}_wrap.cxx",
)

LANGUAGE_SPECS: dict[str, dict[str, object]] = {
    lang: {
        "flags": build_language_flags(lang, DEFAULT_CONFIG),
        "wrapper": DEFAULT_CONFIG.wrapper_pattern.format(
            stem=INTERFACE_FILE.stem, lang=lang
        ),
    }
    for lang in SUPPORTED_LANGUAGES
}
SWIG_LANGUAGE_TARGETS = LANGUAGE_SPECS


def generate_for_language(
    swig_bin: str,
    lang: str,
    out_base: Path,
    config: SwigGenerationConfig | None = None,
) -> dict[str, object]:
    """Generate SWIG bindings for a single target language using purpleair_data_logger defaults."""
    return _shared.generate_for_language(
        swig_bin, lang, out_base, config or DEFAULT_CONFIG
    )


def generate_language(swig_bin: str, lang: str, out_base: Path) -> Path:
    """Generate SWIG bindings for one language and return the wrapper path."""
    res = generate_for_language(swig_bin, lang, out_base)
    if not res["ok"]:
        raise subprocess.CalledProcessError(
            int(res.get("returncode", 1)),
            res.get("command", [swig_bin]),
            output=str(res.get("stdout", "")),
            stderr=str(res.get("stderr", "")),
        )
    return Path(str(res["wrapper"]))


def _has_flag(args: Sequence[str], *flags: str) -> bool:
    return any(a == flag or a.startswith(f"{flag}=") for a in args for flag in flags)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint delegating to shared-workflows with purpleair_data_logger defaults."""
    args = list(sys.argv[1:] if argv is None else argv)
    prefix: list[str] = []
    if not _has_flag(args, "--interface"):
        prefix.extend(["--interface", str(INTERFACE_FILE)])
    if not _has_flag(args, "--include-dir"):
        prefix.extend(
            ["--include-dir", str(INCLUDE_DIR), "--include-dir", str(INTERFACE_DIR)]
        )
    if not _has_flag(args, "--out-dir", "--output-dir"):
        prefix.extend(["--out-dir", str(ROOT / "generated_swig")])
    if not _has_flag(args, "--python-threads"):
        prefix.append("--python-threads")
    if not _has_flag(args, "--csharp-namespace"):
        prefix.extend(["--csharp-namespace", "PurpleAirDataLogger"])
    if not _has_flag(args, "--csharp-dllimport"):
        prefix.extend(["--csharp-dllimport", "purpleair_data_logger_csharp"])
    if not _has_flag(args, "--wrapper-pattern"):
        prefix.extend(["--wrapper-pattern", "{stem}_{lang}_wrap.cxx"])
    return int(_shared.main([*prefix, *args]))


if __name__ == "__main__":
    raise SystemExit(main())
