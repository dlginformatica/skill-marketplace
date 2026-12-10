#!/usr/bin/env python3
"""manifest_hash.py — genera MANIFEST.md (SHA-256, byte, descrizione) per una cartella di release.

Uso:
    python scripts/manifest_hash.py <cartella> [--out MANIFEST.md] [--title "..."] [--version v.1.0]
                                    [--classification "USO INTERNO"] [--desc file=descrizione ...]
                                    [--crlf] [--verify MANIFEST.md]

Con --verify ricalcola gli hash e confronta con un manifest esistente (verifica di integrità a fine release).
Le descrizioni si passano con --desc "nome=testo" oppure vengono lette da un file
manifest.desc (righe 'nome=testo') nella cartella, se presente. Esce 0 se ok.
"""
import argparse
import datetime as dt
import hashlib
import re
import sys

# Console Windows (cp1252) e caratteri non ASCII nei report: forza UTF-8 su stdout/stderr (equivale a PYTHONUTF8=1)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

from pathlib import Path

EXCLUDE = {"MANIFEST.md", "manifest.desc", ".DS_Store", "Thumbs.db"}


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def scan(folder):
    return sorted(p for p in folder.rglob("*") if p.is_file() and p.name not in EXCLUDE and "__pycache__" not in p.parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--title", default="Manifest della release")
    ap.add_argument("--version", default="")
    ap.add_argument("--authors", default="")
    ap.add_argument("--classification", default="USO INTERNO")
    ap.add_argument("--desc", action="append", default=[])
    ap.add_argument("--crlf", action="store_true")
    ap.add_argument("--verify", type=Path)
    a = ap.parse_args()
    folder = a.folder.resolve()
    files = scan(folder)

    if a.verify:
        text = a.verify.read_text(encoding="utf-8")
        listed = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|", text, flags=re.M))
        bad, missing = [], []
        for p in files:
            rel = p.relative_to(folder).as_posix()
            if rel not in listed:
                missing.append(rel)
            elif listed[rel] != sha256(p):
                bad.append(rel)
        extra = [r for r in listed if not (folder / r).exists()]
        ok = not (bad or missing or extra)
        print("INTEGRITÀ OK" if ok else "INTEGRITÀ FALLITA")
        for r in bad: print("  hash diverso:", r)
        for r in missing: print("  non in manifest:", r)
        for r in extra: print("  in manifest ma assente:", r)
        return 0 if ok else 1

    desc = {}
    df = folder / "manifest.desc"
    if df.exists():
        for line in df.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1); desc[k.strip()] = v.strip()
    for d in a.desc:
        k, v = d.split("=", 1); desc[k.strip()] = v.strip()

    rows = []
    for p in files:
        rel = p.relative_to(folder).as_posix()
        rows.append(f"| `{rel}` | `{sha256(p)}` | {p.stat().st_size} | {desc.get(rel, '')} |")
    today = dt.date.today().isoformat()
    lines = [
        f"# MANIFEST.md — {a.title}", "",
        "| Campo | Valore |", "|---|---|",
        f"| Titolo | {a.title} |", f"| Versione | {a.version} |", f"| Data | {today} |",
        f"| Autori | {a.authors} |", "| Hash | SHA-256 per file, tabella sotto |", f"| Classificazione | {a.classification} |", "",
        f"Algoritmo: SHA-256. File: {len(files)}. Verifica: `python scripts/manifest_hash.py <cartella> --verify MANIFEST.md`.", "",
        "| File | SHA-256 | Byte | Descrizione |", "|---|---|---|---|", *rows, "",
    ]
    out = a.out or (folder / "MANIFEST.md")
    nl = "\r\n" if a.crlf else "\n"
    out.write_bytes(nl.join(lines).encode("utf-8"))
    print(f"Scritto {out} ({len(files)} file)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
