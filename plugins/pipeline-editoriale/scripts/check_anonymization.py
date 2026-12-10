#!/usr/bin/env python3
"""check_anonymization.py — verifica che un testo della sorgente laterale non contenga identificativi.

Uso:
    python scripts/check_anonymization.py <config.yaml> <testo.md> [--denylist file] [--json]

Copre le entità elencate in lateral_source.anonymization.entities con pattern deterministici
(email, telefoni, partita IVA, codice fiscale, IBAN, URL, importi) e con una denylist di nomi
propri del progetto (clienti, persone). Il riconoscimento di nomi non in denylist è euristico
(sequenze di parole con iniziale maiuscola non a inizio frase) e viene segnalato come WARN:
sta al revisore confermare. Un FAIL blocca l'ingresso in pipeline: il controllo è dello script,
non dell'autore La denylist è obbligatoria: senza, il controllo
non è eseguibile e fallisce — un controllo non eseguito non è un controllo superato. Esce 0 se nessun FAIL.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import Report, load_config, read_text  # noqa: E402

PATTERNS = {
    "EMAIL": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "PHONE": re.compile(r"(?<!\d)(?:\+39\s?)?(?:0\d{1,3}[\s./-]?\d{5,8}|3\d{2}[\s./-]?\d{6,7})(?!\d)"),
    "VAT": re.compile(r"(?i)\b(?:p\.?\s?iva|partita iva)\s*:?\s*\d{11}\b|\bIT\d{11}\b"),
    "TAXCODE": re.compile(r"\b[A-Z]{6}\d{2}[A-Z]\d{2}[A-Z]\d{3}[A-Z]\b"),
    "IBAN": re.compile(r"\bIT\d{2}[A-Z]\d{10}[0-9A-Z]{12}\b"),
    "URL": re.compile(r"https?://\S+|www\.\S+"),
    "AMOUNT": re.compile(r"(?:€\s?\d[\d.]*(?:,\d+)?|\d[\d.]*(?:,\d+)?\s?(?:€|euro|k€|mln|milioni))"),
    "ADDRESS": re.compile(r"\b(?:[Vv]ia|[Vv]iale|[Pp]iazza|[Cc]orso|[Ll]argo|[Vv]icolo|[Ss]trada)\s+[A-ZÀ-Ý][^\d,\n]{1,40}?,?\s*\d{1,4}\b|\b\d{5}\s+[A-ZÀ-Ý][a-zà-ÿ]+\b"),
}
NO_PATTERN = {"PERSON", "ORG"}  # coperti da denylist + euristica: dichiarato, non finto
CAP_SEQ = re.compile(r"(?<![.!?»\n]\s)(?<!^)\b([A-ZÀ-Ý][a-zà-ÿ]+(?:\s+[A-ZÀ-Ý][a-zà-ÿ]+){1,3})\b")
ALLOWED_CAPS = {"Il Sole", "Harvard Business", "Business Review", "Azienda", "Referente"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("text", type=Path)
    ap.add_argument("--denylist", type=Path)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    cfg = load_config(a.config)
    anon = cfg.get("lateral_source", {}).get("anonymization", {}) or {}
    entities = anon.get("entities", list(PATTERNS))
    text = read_text(a.text)
    rep = Report("check_anonymization", a.text.name)

    vat_digits = {re.sub(r"\D", "", h) for h in PATTERNS["VAT"].findall(text)}
    for ent in entities:
        if ent not in PATTERNS and ent not in NO_PATTERN:
            rep.add(f"entità {ent}", False, "nessun pattern disponibile: controllo non eseguibile")
        if ent in PATTERNS:
            hits = PATTERNS[ent].findall(text)
            if ent == "PHONE":
                hits = [h for h in hits if re.sub(r"\D", "", h) not in vat_digits]  # una P.IVA non è un telefono
            level = "WARN" if ent in ("AMOUNT", "URL") else "FAIL"  # importi e URL identificano solo in combinazione: al revisore
            rep.add(f"nessun {ent}", not hits, ", ".join(str(h)[:40] for h in hits[:5]), level=level)

    deny_path = a.denylist or (Path(a.config).parent / anon["denylist_file"] if anon.get("denylist_file") else None)
    if deny_path and Path(deny_path).exists():
        names = [l.strip() for l in read_text(deny_path).splitlines() if l.strip() and not l.startswith("#")]
        hits = [n for n in names if re.search(r"(?i)\b" + re.escape(n) + r"\b", text)]
        rep.add("nessun nome della denylist", not hits, ", ".join(hits))
    else:
        rep.add("denylist disponibile", False, "nessuna denylist trovata: i nomi del progetto non sono verificabili — creare lateral_source.anonymization.denylist_file (anche vuoto) o passare --denylist")

    if "PERSON" in entities or "ORG" in entities:
        caps = sorted({m.group(1) for m in CAP_SEQ.finditer(text)} - ALLOWED_CAPS)
        pseud = anon.get("pseudonym_patterns", {}) or {}
        prefixes = tuple(p.split("{")[0].strip() for p in pseud.values())
        caps = [c for c in caps if not (prefixes and c.startswith(prefixes))]
        rep.add("sequenze di nomi propri da verificare", not caps, ", ".join(caps[:10]), level="WARN")

    return rep.emit(a.json)


if __name__ == "__main__":
    sys.exit(main())
