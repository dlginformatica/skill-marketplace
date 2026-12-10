#!/usr/bin/env python3
"""check_typography.py — controllo (e correzione) tipografica di un file Markdown.

Uso:
    python scripts/check_typography.py <config.yaml> <file.md> [--fix] [--json]

Applica typography.rules del config: virgolette tipografiche (« » o “ ”), apostrofo tipografico,
trattini (– o —), puntini di sospensione, spazi doppi e finali, spazio prima della punteggiatura,
righe vuote consecutive, titoli orfani (titolo senza testo sotto), punteggiatura finale,
encoding UTF-8 senza BOM e line ending uniforme. Con --fix riscrive il file con le correzioni
sicure (mai dentro i blocchi di codice, mai negli URL, mai nelle tabelle di header) e riporta
lo stato DOPO la correzione; le violazioni che richiedono una scelta (titolo orfano, paragrafo
senza punto) restano segnalate all'autore. È il primo passo del loop stilografico
(references/14_stilografia_ocr.md). Esce 0 se pulito.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import MD_HEADING_RE, Report, load_config  # noqa: E402

# non si tocca: codice, tag HTML, URL, parentesi dei link Markdown, righe di tabella
PROTECT = re.compile(r"(```.*?```|`[^`\n]*`|<[^<>\n]+>|\]\([^)\n]*\)|(?:https?://|www\.)[^\s<>()\[\]]+?(?=[.,;:!?»)]*(?:\s|$))|^\|.*\|$)", re.S | re.M)  # l'URL non ingloba la punteggiatura finale


def protect(text):
    store = []

    def keep(m):
        store.append(m.group(0))
        return f"\x00{len(store) - 1}\x00"

    return PROTECT.sub(keep, text), store


def restore(text, store):
    return re.sub(r"\x00(\d+)\x00", lambda m: store[int(m.group(1))], text)


def analyze(text, rules, rep):
    """Controlla `text`; restituisce (testo con correzioni sicure applicate, elenco delle modifiche)."""
    work, store = protect(text)
    fixed = work
    changes = []

    if rules.get("smart_quotes", True):
        style = rules.get("quote_style", "guillemets")
        if style != "straight":
            o, c = ("«", "»") if style == "guillemets" else ("“", "”")
            pat = re.compile(r'"([^"\n]+)"' + (r"|“([^”\n]+)”" if style == "guillemets" else ""))
            n = len(pat.findall(fixed))
            rep.add("virgolette tipografiche", n == 0, f"{n} coppie da convertire in stile {style}")
            if n:
                fixed = pat.sub(lambda m: f"{o}{m.group(1) or m.group(2)}{c}", fixed)
                changes.append(f"virgolette → {style}: {n}")
    if rules.get("apostrophe_typographic", True):
        n = len(re.findall(r"(?<=\w)'(?=\w)", fixed))
        rep.add("apostrofo tipografico (’)", n == 0, f"{n} apostrofi dritti")
        if n:
            fixed = re.sub(r"(?<=\w)'(?=\w)", "’", fixed)
            changes.append(f"apostrofi: {n}")
    target = "–" if rules.get("dash_style", "en") == "en" else "—"
    # inciso tipografico solo fra parole di almeno due lettere (o punteggiatura di chiusura): esclude aritmetica, variabili e parentesi
    dash_pat = r"(?<=[A-Za-zÀ-ÿ»”’.,!?;:]{2}) (?:-|--) (?=[A-Za-zÀ-ÿ«“‘]{2})"
    n = len(re.findall(dash_pat, fixed))
    rep.add("trattini di inciso tipografici", n == 0, f"{n} incisi con trattino semplice da convertire in {target}")
    if n:
        fixed = re.sub(dash_pat, f" {target} ", fixed)
        changes.append(f"trattini: {n}")
    if rules.get("ellipsis_char", True):
        n = fixed.count("...")
        rep.add("puntini di sospensione (…)", n == 0, f"{n} occorrenze di '...'")
        if n:
            fixed = fixed.replace("...", "…")
            changes.append(f"ellissi: {n}")
    if rules.get("no_double_spaces", True):
        n = len(re.findall(r"(?<=\S)  +(?=\S)", fixed))
        rep.add("nessuno spazio doppio", n == 0, f"{n}")
        if n:
            fixed = re.sub(r"(?<=\S)  +(?=\S)", " ", fixed)
            changes.append(f"spazi doppi: {n}")
    if rules.get("no_trailing_spaces", True):
        n = len(re.findall(r"[ \t]+$", fixed, flags=re.M))
        rep.add("nessuno spazio finale di riga", n == 0, f"{n} righe")
        if n:
            fixed = re.sub(r"[ \t]+$", "", fixed, flags=re.M)
            changes.append(f"spazi finali: {n}")
    if rules.get("space_before_punctuation_forbidden", True):
        n = len(re.findall(r"(?<=\w) +[,;:.!?]", fixed))
        rep.add("nessuno spazio prima della punteggiatura", n == 0, f"{n}")
        if n:
            fixed = re.sub(r"(?<=\w) +([,;:.!?])", r"\1", fixed)
            changes.append(f"spazi prima di punteggiatura: {n}")
    mx = rules.get("max_consecutive_blank_lines", 2)
    n = len(re.findall(r"\n{%d,}" % (mx + 2), fixed))
    rep.add(f"al massimo {mx} righe vuote consecutive", n == 0, f"{n} blocchi")
    if n:
        fixed = re.sub(r"\n{%d,}" % (mx + 2), "\n" * (mx + 1), fixed)
        changes.append(f"righe vuote: {n}")

    lines = fixed.split("\n")
    if rules.get("orphan_heading_forbidden", True):
        orphans = []
        for i, l in enumerate(lines):
            if MD_HEADING_RE.match(l):
                nxt = next((x for x in lines[i + 1:] if x.strip()), "")
                if not nxt or MD_HEADING_RE.match(nxt):
                    orphans.append(l.strip())
        rep.add("nessun titolo orfano", not orphans, "; ".join(orphans[:5]))
    if rules.get("require_final_punctuation", True):
        paras, cur = [], []
        for l in lines + [""]:
            if l.strip() and not MD_HEADING_RE.match(l) and not re.match(r"^\s*(?:[-*+]\s|\d+[.)]\s|>|\||\x00)", l):
                cur.append(l)
            else:
                if cur:
                    paras.append(" ".join(cur))
                cur = []
        bad = [restore(p, store)[-60:] for p in paras if len(p.split()) > 8 and not re.search(r"[.!?…»”)\]:]\s*$", restore(p, store))]
        rep.add("paragrafi con punteggiatura finale", not bad, f"{len(bad)} paragrafi: " + " | ".join(bad[:3]))

    return restore(fixed, store), changes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("file", type=Path)
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rules = load_config(a.config).get("typography", {}).get("rules", {}) or {}
    rep = Report("check_typography", a.file.name)

    raw = a.file.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    rep.add("UTF-8 senza BOM", not bom, "BOM presente" if bom else "")
    try:
        original = raw[3:].decode("utf-8") if bom else raw.decode("utf-8")
    except UnicodeDecodeError as e:
        rep.add("decodifica UTF-8", False, str(e))
        return rep.emit(a.json)
    crlf = original.count("\r\n")
    lf = original.count("\n") - crlf
    rep.add("line ending uniforme", not (crlf and lf), f"CRLF={crlf} LF={lf}")
    newline = "\r\n" if crlf >= lf and crlf else "\n"  # con line ending misti prevale il più frequente: dichiarato nel report
    if crlf and lf:
        rep.add("line ending unificato", True, f"scelto {'CRLF' if newline == chr(13) + chr(10) else 'LF'} (il più frequente); confermare la scelta di progetto", level="WARN")

    fixed, changes = analyze(original.replace("\r\n", "\n"), rules, rep)
    result = fixed.replace("\n", newline)
    if a.fix and (result != original or bom):
        a.file.write_bytes(result.encode("utf-8"))
        rep = Report("check_typography", f"{a.file.name} (dopo --fix)")
        rep.add("UTF-8 senza BOM", True, "BOM rimosso" if bom else "")
        rep.add("line ending uniforme", True, "CRLF" if newline == "\r\n" else "LF")
        if crlf and lf:
            rep.add("line ending unificato", True, f"erano misti (CRLF={crlf}, LF={lf}): scelto il più frequente; confermare la scelta di progetto", level="WARN")
        analyze(fixed, rules, rep)
        rep.add("correzioni applicate", True, "; ".join(changes) or "solo encoding/line ending")
        if rep.failed:
            rep.add("restano difetti che richiedono una scelta dell'autore", True, f"{len(rep.failed)} (titolo orfano / punteggiatura finale): decidere e rilanciare senza --fix", level="WARN")
    elif changes and not a.fix:
        rep.add("correzioni applicabili con --fix", True, "; ".join(changes), level="WARN")
    return rep.emit(a.json)


if __name__ == "__main__":
    sys.exit(main())
