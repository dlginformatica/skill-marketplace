#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fetch_youtube_transcript.py — Skill ricerca-internet v1.0.0, modalità fonti.

Estrae i sottotitoli (auto o ufficiali) da un URL YouTube tramite yt-dlp e li
converte in Markdown segmentato per blocchi di trenta secondi, ognuno con
timestamp ancorato. Archivia il risultato in un file `.transcript.md`
all'interno della cartella di archiviazione indicata.

Dipendenze esterne:
    yt-dlp >= 2026.3.17 (https://github.com/yt-dlp/yt-dlp)

Uso:
    python fetch_youtube_transcript.py \\
        --url "https://www.youtube.com/watch?v=ABC123" \\
        --output 02_MEDIA/transcripts/2026-05-21_canale_titolo.transcript.md \\
        --lingua it

Se la lingua richiesta non è disponibile, lo script tenta i fallback
[it, en, auto-generate] in quest'ordine e dichiara la lingua effettivamente
ottenuta nell'header del Markdown. Il fallback "auto-generate" scarica i soli
sottotitoli auto-generati nelle lingue preferite (lingua richiesta, poi it,
en) e dichiara la lingua reale del file VTT selezionato.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

FALLBACK_LINGUE = ["it", "en", "auto-generate"]


def estrai_video_id(url):
    """Estrae l'identificativo univoco YouTube da un URL."""
    m = re.search(r"(?:v=|youtu\.be/|/embed/|/shorts/)([A-Za-z0-9_-]{11})", url)
    if not m:
        raise ValueError(f"Impossibile estrarre video_id da URL: {url}")
    return m.group(1)


def lingua_da_vtt(vtt_path):
    """Deduce la lingua reale dal suffisso del file VTT (es. transcript.it.vtt -> it)."""
    m = re.search(r"\.([A-Za-z]{2,3}(?:-[A-Za-z0-9]+)?)\.vtt$",
                  os.path.basename(vtt_path))
    return m.group(1) if m else None


def scarica_vtt(url, lingua, working_dir, lingue_preferite=None):
    """Tenta lo scaricamento dei sottotitoli VTT in una lingua.

    Restituisce (path, lingua_reale) oppure (None, None).

    Per lingua == "auto-generate" scarica i soli sottotitoli auto-generati
    nelle lingue preferite (default: it,en), non tutte le lingue. La lingua
    dichiarata nel risultato è quella REALE del file .vtt selezionato,
    dedotta dal suffisso del nome file, non la stringa "auto-generate".
    """
    # Dal 1.1.0: solo indirizzi http(s); "--" impedisce che l'URL sia letto come opzione.
    if not isinstance(url, str) or not url.lower().startswith(("https://", "http://")):
        return None, None
    preferite = [l for l in (lingue_preferite or ["it", "en"])
                 if l != "auto-generate"] or ["it", "en"]
    if lingua == "auto-generate":
        sub_flag = "--write-auto-subs"
        sub_langs = ",".join(preferite)
    else:
        sub_flag = "--write-subs"
        sub_langs = lingua
    args = [
        "yt-dlp", "--skip-download",
        sub_flag,
        "--sub-langs", sub_langs,
        "--convert-subs", "vtt",
        "--output", os.path.join(working_dir, "transcript.%(ext)s"),
        "--", url,
    ]
    try:
        subprocess.run(args, check=True, capture_output=True, timeout=120)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return None, None
    candidati = [os.path.join(working_dir, f)
                 for f in sorted(os.listdir(working_dir)) if f.endswith(".vtt")]
    if not candidati:
        return None, None

    def priorita(path):
        l = lingua_da_vtt(path)
        base = l.split("-")[0].lower() if l else ""
        return preferite.index(base) if base in preferite else len(preferite)

    scelto = min(candidati, key=priorita)
    lingua_reale = lingua_da_vtt(scelto) or lingua
    return scelto, lingua_reale


def parse_vtt(vtt_path):
    """Converte un file VTT in lista di (timestamp_secondi, testo)."""
    with open(vtt_path, "r", encoding="utf-8") as f:
        contenuto = f.read()
    # Rimuove header WEBVTT e metadati di stile
    blocchi = re.split(r"\n\n+", contenuto)
    segmenti = []
    for blocco in blocchi:
        m = re.search(
            r"(\d{2}):(\d{2}):(\d{2})\.\d{3}\s*-->\s*(\d{2}):(\d{2}):(\d{2})\.\d{3}(.*)",
            blocco, re.DOTALL,
        )
        if not m:
            continue
        h, mm, s = int(m.group(1)), int(m.group(2)), int(m.group(3))
        secondi = h * 3600 + mm * 60 + s
        testo = m.group(7).strip()
        # Pulizia tag VTT inline e timecode interni
        testo = re.sub(r"<[^>]+>", "", testo)
        testo = re.sub(r"\s+", " ", testo).strip()
        if testo:
            segmenti.append((secondi, testo))
    return segmenti


def aggrega_per_30s(segmenti):
    """Aggrega i segmenti in blocchi di 30 secondi."""
    if not segmenti:
        return []
    blocchi = []
    blocco_corrente = []
    inizio_blocco = segmenti[0][0]
    for sec, testo in segmenti:
        if sec - inizio_blocco >= 30:
            blocchi.append((inizio_blocco, " ".join(blocco_corrente)))
            blocco_corrente = []
            inizio_blocco = sec
        blocco_corrente.append(testo)
    if blocco_corrente:
        blocchi.append((inizio_blocco, " ".join(blocco_corrente)))
    return blocchi


def formatta_timestamp(sec):
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def scrivi_markdown(blocchi, url, video_id, lingua_ottenuta, output_path):
    data_ora = datetime.now().isoformat(timespec="seconds")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    righe = [
        "---",
        f"titolo: Trascrizione video YouTube {video_id}",
        f"url_video: {url}",
        f"video_id: {video_id}",
        f"lingua_trascrizione: {lingua_ottenuta}",
        f"data_estrazione: {data_ora}",
        "classificazione: USO INTERNO",
        "skill: ricerca-internet, modalita fonti (v1.0.0)",
        "---",
        "",
        f"# Trascrizione video {video_id}",
        "",
        f"URL sorgente: {url}",
        f"Lingua trascrizione: {lingua_ottenuta}",
        f"Estratta il: {data_ora}",
        "",
        "## Trascrizione segmentata (blocchi di 30 secondi)",
        "",
    ]
    for sec, testo in blocchi:
        righe.append(f"### {formatta_timestamp(sec)}")
        righe.append("")
        righe.append(testo)
        righe.append("")
    righe.append("---")
    righe.append("Fine trascrizione.")
    contenuto = "\r\n".join(righe) + "\r\n"
    output_path.write_bytes(contenuto.encode("utf-8"))


def main():
    ap = argparse.ArgumentParser(description="Estrae trascrizione YouTube e produce Markdown segmentato.")
    ap.add_argument("--url", required=True, help="URL del video YouTube")
    ap.add_argument("--output", required=True, help="Path file output .transcript.md")
    ap.add_argument("--lingua", default="it", help="Lingua preferita (default: it)")
    args = ap.parse_args()

    try:
        video_id = estrai_video_id(args.url)
    except ValueError as e:
        print(f"Errore: {e}", file=sys.stderr)
        return 2

    lingue_da_tentare = [args.lingua] + [l for l in FALLBACK_LINGUE if l != args.lingua]
    lingue_preferite = [l for l in lingue_da_tentare if l != "auto-generate"]
    vtt_path = None
    lingua_ottenuta = None
    with tempfile.TemporaryDirectory() as tmpdir:
        for lng in lingue_da_tentare:
            vtt_path, lingua_ottenuta = scarica_vtt(args.url, lng, tmpdir,
                                                    lingue_preferite)
            if vtt_path:
                break
        if not vtt_path:
            print(f"Errore: nessuna trascrizione disponibile per {args.url}", file=sys.stderr)
            return 3
        segmenti = parse_vtt(vtt_path)

    if not segmenti:
        print(f"Errore: file VTT vuoto o non parsabile per {args.url}", file=sys.stderr)
        return 4

    blocchi = aggrega_per_30s(segmenti)
    scrivi_markdown(blocchi, args.url, video_id, lingua_ottenuta, args.output)
    print(f"Trascrizione salvata in: {args.output} ({len(blocchi)} blocchi 30s, lingua={lingua_ottenuta})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
