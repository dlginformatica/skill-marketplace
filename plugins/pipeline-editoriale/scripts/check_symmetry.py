#!/usr/bin/env python3
"""check_symmetry.py — segnali AI misurabili: liste simmetriche, ritmo piatto, titoli col due punti, formule.

Uso:
    python scripts/check_symmetry.py <config.yaml> <testo.md> [--json]

Conta i segnali meccanici e li confronta con review.thresholds.ai_signals_rewrite_at: il numero
di segnali è l'input del verdetto (≥ soglia → riscrittura, non lima). Non pretende di riconoscere
"il tono da assistente": quello resta al revisore e al pantheon. Esce 0 se i segnali sono sotto
la soglia, 1 altrimenti.
"""
import argparse
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import MD_HEADING_RE, MD_LIST_RE, Report, load_config, read_text, sentences, strip_markdown  # noqa: E402


def list_blocks(text):
    """Raggruppa righe di lista contigue in blocchi."""
    blocks, cur = [], []
    for line in text.splitlines():
        m = MD_LIST_RE.match(line)
        if m:
            cur.append(m.group(1).strip())
        else:
            if cur:
                blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    return blocks


def symmetric(block, tol):
    lens = [len(x.split()) for x in block]
    if len(lens) < 2:
        return False
    mean = statistics.mean(lens)
    if mean == 0:
        return False
    return all(abs(l - mean) / mean <= tol for l in lens)


def bold_lead_pattern(block):
    """Ogni voce inizia con **Parola**: — la lista 'da assistente'."""
    return len(block) >= 3 and all(re.match(r"^\*\*[^*]+\*\*\s*[:—-]", x) for x in block)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("text", type=Path)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    cfg = load_config(a.config)
    ai = (cfg.get("review", {}).get("ai_signals") or {})
    thr = cfg.get("review", {}).get("thresholds", {}).get("ai_signals_rewrite_at", 3)
    polish_max = cfg.get("review", {}).get("thresholds", {}).get("polish_max_ai_signals", 1)
    min_items = ai.get("symmetric_list_min_items", 3)
    tol = ai.get("symmetric_list_tolerance", 0.15)
    var_floor = ai.get("max_sentence_length_variance_floor", 0.25)
    colon_max = ai.get("headings_with_colon_max", 2)
    text = read_text(a.text)
    rep = Report("check_symmetry", a.text.name)
    signals = 0

    blocks = list_blocks(text)
    sym = [b for b in blocks if len(b) >= min_items and symmetric(b, tol)]
    rep.add("liste simmetriche", not sym, f"{len(sym)} blocchi con voci di lunghezza quasi uguale (±{int(tol*100)}%)")
    signals += len(sym)

    bold = [b for b in blocks if bold_lead_pattern(b)]
    rep.add("liste '**Parola**: spiegazione'", not bold, f"{len(bold)} blocchi")
    signals += len(bold)

    sents = sentences(text)
    if len(sents) >= 6:
        lens = [len(s.split()) for s in sents]
        cv = statistics.pstdev(lens) / statistics.mean(lens) if statistics.mean(lens) else 0
        flat = cv < var_floor
        rep.add("ritmo delle frasi non piatto", not flat, f"coefficiente di variazione {cv:.2f} (soglia {var_floor})")
        signals += int(flat)
    else:
        rep.add("ritmo delle frasi", True, "troppo poche frasi per misurare", level="WARN")

    heads = [m.group(2) for m in (MD_HEADING_RE.match(l) for l in text.splitlines()) if m]
    colon = [h for h in heads if re.search(r"(?<!\d):(?!\d)", h)]  # esclude gli orari (10:30)
    rep.add("titoli col due punti", len(colon) <= colon_max, f"{len(colon)} titoli (max {colon_max})")
    signals += int(len(colon) > colon_max)

    plain = strip_markdown(text)
    banned = [b for b in ai.get("banned_phrases", []) if b.lower() in plain.lower()]
    rep.add("formule standard", not banned, "; ".join(banned))
    signals += len(banned)

    art = r"(?:(?:il|lo|la|i|gli|le|l’|l'|un|uno|una|del|dello|della|dei|degli|delle|al|alla|ai|alle|nel|nella|nei|nelle)\s+)?"
    triads = re.findall(r"\b" + art + r"\w+, " + art + r"\w+ e " + art + r"\w+\b", plain)
    many_triads = len(triads) >= 4
    rep.add("triadi a raffica ('x, y e z')", not many_triads, f"{len(triads)} triadi")
    signals += int(many_triads)

    closing = plain.strip().splitlines()[-1] if plain.strip() else ""
    recap = bool(re.match(r"(?i)^(in (sintesi|conclusione|definitiva)|per (concludere|riassumere)|riassumendo|ricapitolando)", closing.strip()))
    rep.add("chiusura non riassuntiva", not recap, closing[:80])
    signals += int(recap)

    rep.add(f"segnali AI totali sotto la soglia di riscrittura ({thr})", signals < thr, f"{signals} segnali")
    # fascia del verdetto per il solo criterio no_ai_signals (07 §3): ≤ polish_max → lima; fra polish_max e thr → rewrite_partial; ≥ thr → riscrittura
    band = "polish" if signals <= polish_max else ("rewrite_partial" if signals < thr else "rewrite")
    rep.add(f"fascia di verdetto per i segnali AI (lima fino a {polish_max}, riscrittura da {thr})", band == "polish", f"{signals} segnali → {band}", level="WARN")
    return rep.emit(a.json)


if __name__ == "__main__":
    sys.exit(main())
