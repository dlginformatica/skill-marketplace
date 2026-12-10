#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""search_web_targeted.py — Skill ricerca-internet v1.0.0, modalità fonti.

Normalizza una query di ricerca per piattaforma e prepara la sintassi corretta
da sottoporre a WebSearch (Claude) o a un motore di ricerca esterno. Lo script
NON esegue la ricerca: prepara la query e la stampa, eventualmente la salva su
file. L'esecuzione spetta all'agente Claude tramite il tool WebSearch oppure
all'operatore tramite browser.

Uso:
    python search_web_targeted.py --piattaforma reddit \\
        --query "MG3 Hybrid+ 2025 DSP retrofit" \\
        --lingua it --output query_proposta.txt

    python search_web_targeted.py --piattaforma forum \\
        --dominio "forum.audison.com" --query "configurazione DSP"

    python search_web_targeted.py --piattaforma normativa \\
        --query "veicoli ibridi omologazione" --periodo "2023..2026"
"""
import argparse
import sys
from datetime import datetime

PIATTAFORME_VALIDE = [
    "normativa", "manuale_ufficiale", "manuale_terze_parti",
    "sito_specializzato", "sito_generalista", "forum", "reddit",
    "youtube", "facebook", "instagram", "newsgroup", "altro",
]

DOMINI_PREFERENZIALI = {
    "reddit": ["reddit.com"],
    "youtube": ["youtube.com"],
    "facebook": ["facebook.com"],
    "instagram": ["instagram.com"],
    "newsgroup": ["groups.google.com"],
    "normativa": [
        "eur-lex.europa.eu", "gazzettaufficiale.it", "anticorruzione.it",
        "garanteprivacy.it", "agcm.it", "agcom.it", "arera.it",
        "bancaditalia.it", "normattiva.it",
    ],
}


def costruisci_query(piattaforma, query, dominio=None, lingua=None, periodo=None):
    """Costruisce la stringa di query secondo la sintassi Google site-restricted."""
    parti = []
    if dominio:
        parti.append(f"site:{dominio}")
    elif piattaforma in DOMINI_PREFERENZIALI:
        domini = DOMINI_PREFERENZIALI[piattaforma]
        if len(domini) == 1:
            parti.append(f"site:{domini[0]}")
        else:
            site_or = " OR ".join(f"site:{d}" for d in domini)
            parti.append(f"({site_or})")
    parti.append(query)
    if lingua:
        # Google non ha operatore lingua: nel registro l'esito viene filtrato a valle.
        pass
    if periodo:
        # Formato accettato: "AAAA..AAAA" -> Google daterange (richiede formato Julian).
        # Qui lo riportiamo come testo per l'operatore, senza conversione automatica.
        parti.append(f'"{periodo}"' if " " in periodo else periodo)
    return " ".join(parti)


def main():
    ap = argparse.ArgumentParser(description="Normalizza una query di ricerca per piattaforma.")
    ap.add_argument("--piattaforma", required=True, choices=PIATTAFORME_VALIDE,
                    help="Classe piattaforma (vedi docs/fonti/tassonomia-piattaforme.md)")
    ap.add_argument("--query", required=True, help="Stringa di ricerca letterale")
    ap.add_argument("--dominio", help="Dominio specifico (sovrascrive il default per la piattaforma)")
    ap.add_argument("--lingua", help="Codice ISO 639-1 (it, en, de, fr, es)")
    ap.add_argument("--periodo", help="Intervallo di date AAAA..AAAA o testo libero")
    ap.add_argument("--output", help="Path di output per salvare la query proposta")
    args = ap.parse_args()

    query = costruisci_query(
        piattaforma=args.piattaforma,
        query=args.query,
        dominio=args.dominio,
        lingua=args.lingua,
        periodo=args.periodo,
    )

    ora = datetime.now().isoformat(timespec="seconds")
    blocco = (
        f"# Query normalizzata\n"
        f"# Generata: {ora}\n"
        f"# Piattaforma: {args.piattaforma}\n"
        f"# Lingua filtro: {args.lingua or '(qualsiasi)'}\n"
        f"# Periodo filtro: {args.periodo or '(qualsiasi)'}\n"
        f"#\n"
        f"# Istruzione per l'agente Claude: sottoporre la query qui sotto a WebSearch.\n"
        f"#\n"
        f"{query}\n"
    )
    print(blocco)
    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            f.write(blocco)
        print(f"Query salvata in: {args.output}")


if __name__ == "__main__":
    sys.exit(main())
