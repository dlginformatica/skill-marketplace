#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Contatore preventivo dei token delle istruzioni operative (regola R52).

Calcola, prima di affrontare il prompt dell'utente, quanti token costano le istruzioni
che il thread deve caricare: nucleo, SKILL.md, moduli base e moduli a condizione previsti,
piu' (facoltativi) il prompt dell'utente e gli allegati testuali.

Due metodi, sempre dichiarati nell'uscita:
  - STIMA (default): caratteri / caratteri_per_token. Il rapporto e' un valore assunto,
    non misurato (default 3,0; banda da 2,5 a 3,5). Non richiede rete ne' chiavi.
  - ESATTO (--esatto): conteggio dell'API di Anthropic (POST /v1/messages/count_tokens).
    Richiede rete e la variabile d'ambiente ANTHROPIC_API_KEY; il testo viene inviato
    all'API: non usarlo con contenuti riservati senza autorizzazione (R7).

Esempi:
  python conta_token.py                          preventivo dei soli moduli base
  python conta_token.py --moduli 08 --prompt richiesta.txt
  python conta_token.py --pacchetto --livello L3 --nucleo 02_istruzioni-progetto-v8.5.2.md
  python conta_token.py --tutti --json
  python conta_token.py --tabella                tabella dei pesi in Markdown (per SKILL.md)

Solo libreria standard di Python 3.8 o successivo. Codifica dei file: UTF-8.
"""
import argparse, glob, json, math, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(QUI)
BASE = ["01", "02", "03", "05", "06"]
CONDIZIONI = {
    "00": "orientamento o ricerca del modulo di un codice",
    "04": "PDF formali, deliverable self-contained, livello L3",
    "07": "pacchetto di dominio attivo",
    "08": "apertura di un progetto L2-L3",
    "15": "lavoro di livello L2 o L3; regole R0-R4, R10, R12, R13, R51 da applicare",
    "16": "lavoro di livello L2 o L3; revisione R14-R16; skill verticali R24, R26",
    "09": "R25 attivata",
    "10": "pacchetto di dominio attivo",
    "11": "termine del corpus da chiarire",
    "12": "pacchetto di dominio attivo",
    "13": "note tecniche (DOCX con pandoc, header YAML, cache del filesystem)",
    "14": "testo storico v.4.0 di R29 e R30: dubbio non risolto dal modulo 01, profili",
    "17": "manuale: domande su installazione, verifica, aggiornamento o uso del sistema",
}
CPT_DEFAULT, CPT_MIN, CPT_MAX = 3.0, 2.5, 3.5
FINESTRA_DEFAULT, SOGLIA_DEFAULT = 200000, 60000
NUCLEO_CARATTERI_DEFAULT = 16000  # limite delle istruzioni di progetto: usato se il file del nucleo non e' indicato


def leggi(percorso):
    with open(percorso, "rb") as f:
        return f.read().decode("utf-8", errors="replace").replace("\r\n", "\n")


def moduli():
    out = {}
    for p in sorted(glob.glob(os.path.join(SKILL, "references", "*.md"))):
        out[os.path.basename(p)[:2]] = p
    return out


def stima(caratteri, cpt):
    return int(math.ceil(caratteri / cpt))


def esatto(testo, modello):
    import urllib.request
    chiave = os.environ.get("ANTHROPIC_API_KEY")
    if not chiave:
        raise RuntimeError("ANTHROPIC_API_KEY non impostata: conteggio esatto non disponibile")
    corpo = json.dumps({"model": modello, "messages": [{"role": "user", "content": testo}]}).encode("utf-8")
    req = urllib.request.Request("https://api.anthropic.com/v1/messages/count_tokens", data=corpo, method="POST",
                                 headers={"x-api-key": chiave, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(json.loads(r.read().decode("utf-8"))["input_tokens"])


def voci(args):
    m = moduli()
    scelti = list(BASE)
    extra = [x.strip().zfill(2) for x in (args.moduli or "").split(",") if x.strip()]
    if args.pacchetto: extra += ["07", "10", "12"]
    if args.livello in ("L2", "L3"): extra += ["08", "15", "16"]
    if args.livello == "L3": extra += ["04"]
    if args.r25: extra += ["09"]
    if args.tutti: extra += sorted(CONDIZIONI)
    for x in extra:
        if x not in scelti: scelti.append(x)
    righe = []
    if args.nucleo:
        righe.append(("nucleo", os.path.basename(args.nucleo), leggi(args.nucleo), "nucleo"))
    else:
        righe.append(("nucleo", "nucleo (file non indicato: assunto il limite di %d caratteri)" % NUCLEO_CARATTERI_DEFAULT, None, "nucleo"))
    righe.append(("skill", "SKILL.md", leggi(os.path.join(SKILL, "SKILL.md")), "skill"))
    for x in sorted(scelti):
        if x not in m:
            raise SystemExit("modulo %s non trovato in references/" % x)
        righe.append((x, os.path.basename(m[x]), leggi(m[x]), "base" if x in BASE else "condizione"))
    if args.prompt:
        t = sys.stdin.read() if args.prompt == "-" else leggi(args.prompt)
        righe.append(("prompt", "prompt dell'utente", t, "prompt"))
    for a in args.allegati or []:
        righe.append(("allegato", os.path.basename(a), leggi(a), "allegato"))
    return righe


def tabella(cpt):
    """Tabella dei pesi per SKILL.md: caratteri misurati sui file, token stimati con il rapporto dichiarato."""
    m = moduli()
    r = ["| File | Caricamento | Caratteri | Token stimati |", "|---|---|---:|---:|"]
    def riga(nome, quando, testo):
        c = len(testo); r.append("| `%s` | %s | %s | %s |" % (nome, quando, f"{c:,}".replace(",", "."), f"{stima(c, cpt):,}".replace(",", ".")))
        return c
    tot_b = riga("SKILL.md", "sempre", leggi(os.path.join(SKILL, "SKILL.md")))
    tot_c = 0
    for x in sorted(m):
        t = leggi(m[x])
        if x in BASE: tot_b += riga("references/" + os.path.basename(m[x]), "sempre (base)", t)
        else: tot_c += riga("references/" + os.path.basename(m[x]), "a condizione", t)
    return "\n".join(r), tot_b, tot_c


def main():
    ap = argparse.ArgumentParser(description="Preventivo dei token delle istruzioni operative (R52)")
    ap.add_argument("--nucleo", help="file del nucleo (istruzioni del progetto); se assente si assume il limite di 16.000 caratteri")
    ap.add_argument("--moduli", help="moduli a condizione previsti, separati da virgola (es. 04,08)")
    ap.add_argument("--livello", choices=["L0", "L1", "L2", "L3"], help="livello di modulazione R29: L2 aggiunge 08, 15, 16; L3 aggiunge anche 04")
    ap.add_argument("--pacchetto", action="store_true", help="pacchetto di dominio attivo: aggiunge 07, 10, 12")
    ap.add_argument("--r25", action="store_true", help="R25 attivata: aggiunge 09")
    ap.add_argument("--tutti", action="store_true", help="tutti i moduli (caso peggiore)")
    ap.add_argument("--prompt", help="file con il prompt dell'utente, oppure - per lo standard input")
    ap.add_argument("--allegati", nargs="*", help="allegati testuali da sommare al preventivo")
    ap.add_argument("--cpt", type=float, default=CPT_DEFAULT, help="caratteri per token (default %.1f, valore assunto)" % CPT_DEFAULT)
    ap.add_argument("--finestra", type=int, default=FINESTRA_DEFAULT, help="finestra di contesto in token (default %d)" % FINESTRA_DEFAULT)
    ap.add_argument("--soglia", type=int, default=SOGLIA_DEFAULT, help="soglia di allarme in token (parametro preventivo_allarme_token)")
    ap.add_argument("--esatto", action="store_true", help="conteggio esatto con l'API di Anthropic (richiede ANTHROPIC_API_KEY)")
    ap.add_argument("--modello", default="claude-sonnet-5-5", help="modello per il conteggio esatto")
    ap.add_argument("--json", action="store_true", help="uscita in JSON")
    ap.add_argument("--tabella", action="store_true", help="stampa la tabella dei pesi in Markdown ed esce")
    a = ap.parse_args()
    if a.cpt <= 0: raise SystemExit("--cpt deve essere positivo")
    if a.tabella:
        t, b, c = tabella(a.cpt); print(t); return 0
    righe, tot, per_ruolo, out = voci(a), 0, {}, []
    metodo = "esatto (API count_tokens, modello %s)" % a.modello if a.esatto else "stima (caratteri / %.2f; valore assunto)" % a.cpt
    for cod, nome, testo, ruolo in righe:
        car = NUCLEO_CARATTERI_DEFAULT if testo is None else len(testo)
        tok = esatto(testo, a.modello) if (a.esatto and testo is not None) else stima(car, a.cpt)
        tot += tok; per_ruolo[ruolo] = per_ruolo.get(ruolo, 0) + tok
        out.append({"codice": cod, "file": nome, "ruolo": ruolo, "caratteri": car, "token": tok})
    car_tot = sum(v["caratteri"] for v in out)
    banda = None if a.esatto else [stima(car_tot, CPT_MAX), stima(car_tot, CPT_MIN)]
    esito = {"metodo": metodo, "voci": out, "token_per_ruolo": per_ruolo, "token_totali": tot, "banda": banda,
             "finestra": a.finestra, "quota_finestra_percento": round(100.0 * tot / a.finestra, 1),
             "soglia": a.soglia, "allarme": tot > a.soglia}
    if a.json:
        print(json.dumps(esito, ensure_ascii=False, indent=1)); return 1 if esito["allarme"] else 0
    print("PREVENTIVO DEI TOKEN (R52) - metodo: " + metodo)
    for v in out:
        print("- %-78s %8d caratteri %8d token [%s]" % (v["file"][:78], v["caratteri"], v["token"], v["ruolo"]))
    print("Per ruolo: " + ", ".join("%s %d" % (k, v) for k, v in per_ruolo.items()))
    print("Totale: %d token%s; %.1f%% di una finestra di %d token." % (tot, (" (banda %d-%d)" % tuple(banda)) if banda else "", esito["quota_finestra_percento"], a.finestra))
    print("Soglia di allarme %d token: %s" % (a.soglia, "SUPERATA - informare l'utente e proporre le opzioni di R52.4" if esito["allarme"] else "non superata"))
    print("Riga da dichiarare: «Preventivo istruzioni: circa %s token (%s), %.0f%% della finestra; %s»." % (
        f"{int(round(tot, -2)):,}".replace(",", "."), ", ".join("%s %s" % (k, f"{int(round(v, -2)):,}".replace(",", ".")) for k, v in per_ruolo.items()),
        esito["quota_finestra_percento"], "conteggio esatto" if a.esatto else "stima, margine di circa il 20%"))
    return 1 if esito["allarme"] else 0


if __name__ == "__main__":
    sys.exit(main())
