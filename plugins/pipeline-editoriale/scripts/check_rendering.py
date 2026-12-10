#!/usr/bin/env python3
"""check_rendering.py — controlli deterministici di un rendering contro i limiti del canale.

Uso:
    python scripts/check_rendering.py <config.yaml> <channel_id> <rendering.md> [--cta-comment file] [--json]

Verifica ciò che non richiede giudizio: conteggi (parole, caratteri, righe, emoji, slide),
posizione del link e della CTA, frasi vietate della voce, encoding. Il giudizio editoriale
(hook, tesi, voce) resta al revisore: qui si eliminano solo i fallimenti meccanici, così la
revisione umana non spreca attenzione su ciò che una macchina vede meglio.
Esce 0 se tutti i controlli passano, 1 altrimenti.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import EMOJI_RE, URL_RE, Report, die, get_channel, get_voice, load_config, read_text, strip_markdown, word_count  # noqa: E402


CTA_RE = re.compile(r"(?i)\b(iscriviti|iscrivetevi|prenota|scarica|clicca|scopri di più|leggi qui|fai il test|calcola|contattami|scrivimi|link in bio)\b")


def count_slides(text):
    # Convenzione: slide separate da una riga '---' oppure da intestazioni '## Slide N'
    by_rule = len([l for l in text.splitlines() if l.strip() == "---"]) + 1
    by_head = len(re.findall(r"^#{1,3}\s*slide\b", text, flags=re.I | re.M))
    return max(by_head, by_rule if by_rule > 1 else 0) or 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("channel_id")
    ap.add_argument("rendering", type=Path)
    ap.add_argument("--cta-comment", type=Path, help="file con il primo commento (canali con cta_position=first_comment)")
    ap.add_argument("--allow-placeholders", action="store_true", help="stadio master: [FONTE DA VERIFICARE] è ammesso (bloccante solo in 07)")
    ap.add_argument("--skip-cta", action="store_true", help="stadio master: la posizione della CTA si giudica sui rendering, non sul master")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    cfg = load_config(a.config)
    try:
        ch = get_channel(cfg, a.channel_id)
    except KeyError as e:
        die(str(e))
    try:
        text = read_text(a.rendering)
    except (ValueError, UnicodeDecodeError) as e:
        die(f"encoding: {e}")
    voice = get_voice(cfg, ch.get("voice"))
    rep = Report("check_rendering", f"{a.channel_id} ← {a.rendering.name}")
    lim = ch.get("limits", {}) or {}
    plain = strip_markdown(text)
    cap_m = re.search(r"(?im)^caption:\s*$", text)
    body_text = text[:cap_m.start()] if cap_m else text  # per le quote card le righe si contano prima di CAPTION:
    lines = [l for l in body_text.splitlines() if l.strip()]

    if "words_min" in lim or "words_max" in lim:
        wc = word_count(text)
        lo, hi = lim.get("words_min", 0), lim.get("words_max", 10**9)
        rep.add("parole entro i limiti", lo <= wc <= hi, f"{wc} parole (limiti {lo}–{hi})")
    if "chars_max" in lim:
        n = len(plain.strip())
        rep.add("caratteri entro il limite", n <= lim["chars_max"], f"{n} caratteri (max {lim['chars_max']})")
    if "lines_max" in lim:
        rep.add("righe entro il limite", len(lines) <= lim["lines_max"], f"{len(lines)} righe (max {lim['lines_max']})")
    if "emoji_max" in lim:
        n = len(EMOJI_RE.findall(text))
        rep.add("emoji entro il limite", n <= lim["emoji_max"], f"{n} emoji (max {lim['emoji_max']})")
    if "slides_min" in lim or "slides_max" in lim:
        n = count_slides(text)
        rep.add("numero di slide", lim.get("slides_min", 1) <= n <= lim.get("slides_max", 10**9), f"{n} slide")
    if "caption_lines_max" in lim:
        # convenzione: la caption segue una riga 'CAPTION:'
        cap = text[cap_m.end():] if cap_m else ""
        n = len([l for l in cap.splitlines() if l.strip()])
        rep.add("righe della caption", n <= lim["caption_lines_max"], f"{n} righe (max {lim['caption_lines_max']})")
    if "seconds_min" in lim or "seconds_max" in lim:
        # stima del parlato: ~2.4 parole/secondo in italiano; è un avviso, il cronometro fa fede
        secs = word_count(text) / 2.4
        ok_s = lim.get("seconds_min", 0) <= secs <= lim.get("seconds_max", 10**9)
        rep.add("durata stimata del parlato", ok_s, f"≈{secs:.0f} s per {word_count(text)} parole (limiti {lim.get('seconds_min', 0)}–{lim.get('seconds_max', '∞')} s)", level="WARN")

    urls = URL_RE.findall(text)
    pos = "skip" if a.skip_cta else ch.get("cta_position", "body_end")
    fake = [u for u in urls if re.search(r"example|placeholder|segnaposto|xxx|tbd", u, re.I)]
    if fake:
        rep.add("link reali (nessun segnaposto URL)", False, ", ".join(fake[:3]) + " — compilare routing.destinations[].url e sostituire prima della firma", level="WARN")
    if ch.get("link_allowed", True) is False:
        rep.add("nessun link (canale senza link)", not urls, f"{len(urls)} link trovati")
    if pos == "first_comment":
        rep.add("link fuori dal corpo (va nel primo commento)", not urls, f"{len(urls)} link nel corpo")
        if a.cta_comment:
            ctext = read_text(a.cta_comment)
            rep.add("primo commento contiene il link o la CTA", bool(URL_RE.search(ctext)) or bool(CTA_RE.search(ctext)), "serve un link o un invito esplicito")
        else:
            rep.add("file del primo commento fornito", False, "usa --cta-comment", level="WARN")
    if pos == "none":
        rep.add("nessuna CTA/link nel corpo", not urls and not CTA_RE.search(plain), "")
    if pos == "body_end":
        cta_lines = [i for i, l in enumerate(lines) if URL_RE.search(l) or CTA_RE.search(l)]
        rep.add("una sola CTA, in fondo", len(cta_lines) <= 1 and (not cta_lines or cta_lines[0] >= len(lines) - 3), f"{len(cta_lines)} righe con link/invito")
    if pos == "body":
        cta_lines = [i for i, l in enumerate(lines) if URL_RE.search(l) or CTA_RE.search(l)]
        rep.add("una sola CTA nel corpo", len(cta_lines) <= 1, f"{len(cta_lines)} righe con link/invito")
    if pos == "link_is_cta":
        rep.add("il link è presente (è la CTA)", bool(urls), f"{len(urls)} link")

    banned = list(voice.get("banned_phrases", [])) + list((cfg.get("review", {}).get("ai_signals", {}) or {}).get("banned_phrases", []))
    hits = sorted({b for b in banned if b and b.lower() in plain.lower()})
    rep.add("nessuna frase vietata", not hits, "; ".join(hits))

    ph = re.findall(r"\[(?:FONTE DA VERIFICARE|TODO|TBD|XXX)\]|\{\{.*?\}\}|lorem ipsum", text, flags=re.I)
    rep.add("nessun segnaposto residuo", not ph, ", ".join(ph[:5]) + (" — ammesso a questo stadio, bloccante in 07" if ph and a.allow_placeholders else ""), level="WARN" if a.allow_placeholders else "FAIL")
    rep.add("nessun troncamento", not re.search(r"\[continua\]|e così via\.?$|il resto (è|rimane) invariato", plain, flags=re.I | re.M), "")

    return rep.emit(a.json)


if __name__ == "__main__":
    sys.exit(main())
