#!/usr/bin/env python3
"""Thin shim delegating multi-language SWIG codegen to carlkidcrypto/shared-workflows."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Sequence

try:
    from _shared_workflows_loader import ROOT_DIR, load_shared_script
except ModuleNotFoundError:
    from tools._shared_workflows_loader import ROOT_DIR, load_shared_script

SCRIPT_NAME = "generate_swig_bindings.py"
ROOT = ROOT_DIR
INTERFACE_FILE = ROOT / "interface" / "purpleair_data_logger.i"
INCLUDE_DIR = ROOT / "include"
INTERFACE_DIR = ROOT / "interface"

_shared = load_shared_script(SCRIPT_NAME)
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
