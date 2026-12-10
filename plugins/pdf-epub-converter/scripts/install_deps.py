#!/usr/bin/env python3
"""One-shot installer for PDF↔EPUB converter dependencies.

Usage:
    python scripts/install_deps.py            # install everything
    python scripts/install_deps.py --check    # only verify what's installed
"""
from __future__ import annotations

import argparse
import importlib
import subprocess
import sys
from dataclasses import dataclass


@dataclass
class Dependency:
    import_name: str
    pip_name: str
    purpose: str
    required: bool = True


# Intervalli con tetto (copia 6.4.0, 7 dicembre 2026): minimo storico della skill,
# tetto alla major successiva all'ultima pubblicata su PyPI a quella data.
# Le versioni dentro gli intervalli non sono state collaudate una per una.
DEPS: list[Dependency] = [
    Dependency("fitz", "PyMuPDF>=1.23,<3", "Primary PDF reader/analyser"),
    Dependency("pdfminer", "pdfminer.six>=20231228,<20270101", "Secondary PDF text extractor for reading-order recovery"),
    Dependency("ebooklib", "EbookLib>=0.18,<1", "EPUB read/write"),
    Dependency("weasyprint", "WeasyPrint>=62.0,<71", "HTML/CSS → PDF engine for epub→pdf"),
    Dependency("PIL", "Pillow>=10.2,<14", "Image processing and resizing"),
    Dependency("lxml", "lxml>=5.1,<7", "Fast XML/XHTML parsing"),
    Dependency("cssutils", "cssutils>=2.9,<3", "CSS parsing/serialisation"),
    Dependency("pikepdf", "pikepdf>=8.11,<11", "Low-level PDF post-processing for PDF/A"),
    Dependency("bs4", "beautifulsoup4>=4.12,<5", "HTML cleanup helper"),
    Dependency("langid", "langid>=1.1.6,<2", "Body-text language detection"),
    Dependency("camelot", "camelot-py[cv]>=0.11,<3", "Table detection in PDFs", required=False),
    Dependency("tabula", "tabula-py>=2.9,<3", "Fallback table detection", required=False),
    Dependency("fontTools", "fonttools>=4.48,<5", "Font subsetting and metadata"),
    Dependency("pyphen", "pyphen>=0.14,<1", "Hyphenation dictionaries"),
    Dependency("jinja2", "Jinja2>=3.1.6,<4", "QA-report HTML templating"),
]

EXTERNAL_TOOLS = [
    ("epubcheck", "EPUBCheck 5.x — `brew install epubcheck` / `apt install epubcheck`"),
    ("verapdf", "veraPDF — https://verapdf.org (PDF/A validator)"),
    ("ocrmypdf", "OCRmyPDF — only needed when the source PDF is scanned"),
]


def is_installed(dep: Dependency) -> bool:
    try:
        importlib.import_module(dep.import_name)
        return True
    except ImportError:
        return False


def pip_install(pkgs: list[str]) -> int:
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", *pkgs]
    print("+", " ".join(cmd))
    return subprocess.call(cmd)


def check_external(name: str, hint: str) -> None:
    from shutil import which
    status = "OK" if which(name) else "MISSING"
    print(f"  external tool {name:12s} [{status}]  -- {hint}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="Only verify installation status; do not install")
    parser.add_argument("--optional", action="store_true",
                        help="Also install optional deps (camelot, tabula)")
    args = parser.parse_args()

    missing_required: list[Dependency] = []
    missing_optional: list[Dependency] = []

    print("Python dependencies:")
    for dep in DEPS:
        status = "OK" if is_installed(dep) else "MISSING"
        tag = "" if dep.required else "  (optional)"
        print(f"  {dep.import_name:14s} [{status}]{tag}  -- {dep.purpose}")
        if not is_installed(dep):
            (missing_required if dep.required else missing_optional).append(dep)

    print("\nExternal tools:")
    for name, hint in EXTERNAL_TOOLS:
        check_external(name, hint)

    if args.check:
        return 0

    to_install = [d.pip_name for d in missing_required]
    if args.optional:
        to_install += [d.pip_name for d in missing_optional]

    if not to_install:
        print("\nAll required Python dependencies already installed.")
        return 0

    print(f"\nInstalling {len(to_install)} package(s)…")
    rc = pip_install(to_install)
    if rc != 0:
        print("pip install failed; re-run with `--break-system-packages` if needed.")
    return rc


if __name__ == "__main__":
    sys.exit(main())
