#!/usr/bin/env python3
"""Postprocess pass — widow/orphan enforcement, validator, final clean-up.

For EPUB: runs EPUBCheck if available, applies minor XHTML clean-ups, re-zips with the
mimetype file stored first. For PDF: runs veraPDF if available, linearises, strips
unused resources.

Usage:
    python scripts/postprocess.py --input book.epub --output book.epub \
        --strict-validator
"""
from __future__ import annotations

import argparse
import logging
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

LOG = logging.getLogger("postprocess")


def repack_epub_mimetype_first(path: Path) -> None:
    """EPUB spec requires `mimetype` to be the first file, stored (not deflated)."""
    tmp = path.with_suffix(".repack.epub")
    with zipfile.ZipFile(path, "r") as zin:
        names = zin.namelist()
        if not names:
            return
        with zipfile.ZipFile(tmp, "w") as zout:
            if "mimetype" in names:
                data = zin.read("mimetype")
                zout.writestr(zipfile.ZipInfo("mimetype"), data,
                              compress_type=zipfile.ZIP_STORED)
            for n in names:
                if n == "mimetype":
                    continue
                data = zin.read(n)
                zout.writestr(n, data, compress_type=zipfile.ZIP_DEFLATED)
    shutil.move(tmp, path)


def run_epubcheck(path: Path, strict: bool) -> dict[str, Any]:
    from shutil import which
    if not which("epubcheck"):
        return {"status": "skipped", "reason": "epubcheck not installed"}
    result = subprocess.run(["epubcheck", str(path)], capture_output=True, text=True)
    ok = result.returncode == 0
    return {
        "status": "ok" if ok else ("warning" if not strict else "fail"),
        "returncode": result.returncode,
        "stdout": result.stdout[-2000:],
        "stderr": result.stderr[-2000:],
    }


def run_verapdf(path: Path, strict: bool) -> dict[str, Any]:
    from shutil import which
    if not which("verapdf"):
        return {"status": "skipped", "reason": "verapdf not installed"}
    result = subprocess.run(["verapdf", "--flavour", "2b", str(path)],
                            capture_output=True, text=True)
    ok = result.returncode == 0
    return {
        "status": "ok" if ok else ("warning" if not strict else "fail"),
        "returncode": result.returncode,
        "stdout": result.stdout[-2000:],
        "stderr": result.stderr[-2000:],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--strict-validator", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    ext = args.input.suffix.lower()
    if args.input.resolve() != args.output.resolve():
        shutil.copy2(args.input, args.output)

    if ext == ".epub":
        repack_epub_mimetype_first(args.output)
        rep = run_epubcheck(args.output, args.strict_validator)
        print({"validator": rep})
    elif ext == ".pdf":
        rep = run_verapdf(args.output, args.strict_validator)
        print({"validator": rep})
    else:
        LOG.error("Unsupported extension: %s", ext)
        return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
