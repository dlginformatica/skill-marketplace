#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verifica_link.py — Skill ricerca-internet v1.0.0, modalità materiale.

Esegue il protocollo di verifica acquistabilità in quattro passaggi su un
URL candidato:
  1. Presenza pagina prodotto (HTTP 200, contenuto coerente)
  2. Spedizione disponibile verso destinazione (default: Italia)
  3. Fattura emessa (elettronica_it, altra_fattura, nessuna)
  4. Garanzia e reso documentati

Restituisce JSON con esito booleano per ogni passaggio + punteggio totale 0-4
+ note.

Esiti finali possibili (campo `esito_finale`):
  - `accettato`                  4 passaggi su 4;
  - `accettato_con_riserva`      3 passaggi su 4;
  - `da_verificare_manualmente`  pagina raggiungibile ma verifica automatica
                                 IMPEDITA: protezione anti-bot (challenge
                                 Cloudflare/Akamai, captcha, 403/429 di
                                 blocco) oppure corpo non analizzabile
                                 (shell JavaScript senza testo utile).
                                 NON e' un rifiuto: la voce va verificata a
                                 mano, resta nel registro con
                                 `flag_verifica_manuale: true`;
  - `scartato`                   pagina inesistente/irraggiungibile (404, 410,
                                 timeout, DNS) o store non idoneo (pagina
                                 leggibile ma requisiti non soddisfatti).

Codici di uscita: 0 accettato o accettato con riserva; 1 scartato;
2 da verificare manualmente.

Limiti del controllo automatico:
  - I passaggi 2, 3, 4 sono parzialmente euristici: leggono la pagina e
    cercano pattern testuali noti. In caso di pagina con JavaScript pesante
    o con informazioni esclusivamente in pagine di FAQ separate, il
    risultato è ambiguo e va annotato `flag_verifica_manuale`.
  - Il passaggio 3 (fattura) si appoggia anche a classifica_piattaforma.py
    per l'attesa di emissione fattura della piattaforma.
  - Il passaggio 1 esegue sempre una GET (il body serve ai passaggi 2-4)
    e segue al massimo 3 redirezioni, come dichiarato in
    docs/materiale/protocollo-verifica-acquistabilita.md; oltre la terza redirezione
    la sequenza è considerata sospetta e l'esito è negativo.

Uso:
    python verifica_link.py \\
        --url "https://www.norauto.it/p/audison-voce-avk3" \\
        --destinazione "Italia" \\
        --output verifica_mat-001.json

Self-test offline (nessuna rete richiesta):
    python verifica_link.py --selftest
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime
from urllib.parse import urlparse

# Pattern testuali per il riconoscimento euristico di spedizione, fattura, garanzia.
PATTERN_SPEDIZIONE_IT = [
    r"spedizione.{0,40}(italia|nazionale|domestica)",
    r"consegna.{0,40}(italia|nazionale)",
    r"ship(ping)?.{0,30}italy",
    r"deliver(y|ies).{0,30}italy",
]
PATTERN_FATTURA_ELETTRONICA = [
    r"fattura elettronica",
    r"fattura\s+(disponibile|su\s+richiesta)",
    r"e-?invoic(e|ing)",
    r"sistema\s+di\s+interscambio|sdi",
    r"codice\s+destinatario",
]
PATTERN_FATTURA_GENERICA = [
    r"\bfattura\b",
    r"\binvoice\b",
    r"\brechnung\b",         # tedesco
    r"\bfacture\b",          # francese
    r"\bfactura\b",          # spagnolo
]
PATTERN_GARANZIA = [
    r"garanzia\s+(legale|commerciale|conformità)",
    r"warranty\s+(\d+\s*(year|month|mese|anno))",
    r"\b(\d+)\s*(anni|mesi|years?|months?)\s+di?\s+garanzia",
    r"diritto\s+di\s+recesso",
    r"return\s+policy",
    r"reso\s+entro",
]
# Marcatori di protezione anti-bot: la pagina esiste ma la verifica automatica
# non e' possibile (challenge, captcha, rate limit, muro JavaScript).
PATTERN_BOT_BLOCK = [
    r"cloudflare",
    r"just a moment",
    r"attendere.{0,20}(prego|un momento)",
    r"captcha",
    r"recaptcha|hcaptcha|px-captcha",
    r"are you (a )?human|sei un robot|verifica di sicurezza",
    r"access denied|accesso negato|request blocked|richiesta bloccata",
    r"unusual traffic|traffico insolito",
    r"akamai|incapsula|imperva|perimeterx|datadome",
    r"enable javascript|abilita javascript|javascript is required",
    r"bot detection|anti-?bot",
]
# Stati HTTP tipici del blocco automatico (la risorsa non e' dichiarata assente).
STATI_BLOCCO = {401, 403, 406, 409, 429, 503}
# Stati HTTP che dichiarano la risorsa inesistente o rimossa.
STATI_ASSENTE = {400, 404, 410, 451}
# Sotto questa soglia il corpo di una risposta 200 non contiene testo utile
# all'euristica (tipica shell JavaScript): verifica automatica impedita.
SOGLIA_BODY_UTILE = 1500


class _RedirectLimitato(urllib.request.HTTPRedirectHandler):
    """Handler di redirezione con limite a 3 passaggi (protocollo skill).

    Oltre la terza redirezione urllib solleva HTTPError: la sequenza è
    considerata sospetta e l'esito del passaggio 1 diventa negativo.
    """
    max_redirections = 3


def http_get(url, timeout=15):
    """Esegue una GET con limite di 3 redirezioni.

    Restituisce (status, content_type, body). Il body (primi 500 KB) è
    sempre scaricato perché necessario ai passaggi 2-3-4: una sola HEAD
    non basta (era il bug corretto nella 1.0.1 della skill gemella: con HEAD riuscita restituiva
    body vuoto facendo fallire i passaggi euristici su qualunque store).

    Il corpo viene conservato anche per le risposte di errore (4xx/5xx):
    contiene la diagnosi (pagina di challenge anti-bot contro pagina 404
    reale) e serve a distinguere «scartato» da «da verificare manualmente».
    """
    # Dal 1.1.0: solo http(s); urllib aprirebbe anche file:// e ftp://.
    if not isinstance(url, str) or not url.lower().startswith(("https://", "http://")):
        return 0, "", b"indirizzo non ammesso (solo http/https)"
    opener = urllib.request.build_opener(_RedirectLimitato)
    req = urllib.request.Request(url,
                                 headers={"User-Agent":
                                          "Mozilla/5.0 (verifica_link skill)"})
    try:
        with opener.open(req, timeout=timeout) as resp:
            ct = resp.headers.get("Content-Type", "")
            body = resp.read(500_000)  # primi 500 KB
            return resp.status, ct, body
    except urllib.error.HTTPError as e:
        ct = ""
        body = b""
        try:
            ct = e.headers.get("Content-Type", "") if e.headers else ""
            body = e.read(500_000)          # il corpo dell'errore è diagnostico
        except Exception:                    # corpo già consumato o non leggibile
            body = b""
        return e.code, ct, body
    except (urllib.error.URLError, TimeoutError):
        return 0, "", b""


def _testo(body_bytes):
    """Decodifica difensiva del corpo in testo minuscolo (mai eccezione)."""
    if not body_bytes:
        return ""
    try:
        return body_bytes.decode("utf-8", errors="ignore")
    except Exception:
        return ""


def rileva_bot_block(status, body_bytes):
    """Riconosce «pagina raggiungibile ma verifica automatica impedita».

    Restituisce il motivo (stringa) oppure None:
      - 'bot_block'                marcatore anti-bot nel corpo, oppure stato
                                   di blocco (403, 429, 503…) non accompagnato
                                   da una dichiarazione di risorsa assente;
      - 'contenuto_non_analizzabile'  HTTP 200 con corpo troppo breve per
                                   contenere testo utile (shell JavaScript).
    Gli stati di risorsa assente (404, 410…) e i fallimenti di rete
    restituiscono sempre None: quelli restano «scartato».
    """
    if status in STATI_ASSENTE or not status:
        return None
    if cerca_pattern(_testo(body_bytes), PATTERN_BOT_BLOCK):
        return "bot_block"
    if status in STATI_BLOCCO:
        return "bot_block"
    if status == 200 and len(body_bytes or b"") < SOGLIA_BODY_UTILE:
        return "contenuto_non_analizzabile"
    return None


def _estratto(body_bytes, limite=300):
    """Estratto testuale del corpo, senza tag, per la diagnosi nel report."""
    testo = re.sub(r"<[^>]+>", " ", _testo(body_bytes))
    testo = re.sub(r"\s+", " ", testo).strip()
    return testo[:limite]


def passaggio_1_pagina(url, destinazione):
    """Verifica presenza pagina prodotto (GET, body riusato dai passaggi 2-4).

    Il corpo viene conservato e riportato in sintesi anche quando lo stato
    non è 200: è l'informazione che distingue un blocco anti-bot da una
    pagina realmente inesistente.
    """
    status, content_type, body = http_get(url)
    n = len(body or b"")
    if status == 200:
        return {"esito": True, "status": 200,
                "dettaglio": f"HTTP 200, content-type={content_type}, corpo {n} byte",
                "_body": body}
    dettaglio = (f"HTTP {status}, content-type={content_type}, corpo {n} byte"
                 if status else "nessuna risposta (timeout, DNS o rete)")
    p1 = {"esito": False, "status": status, "dettaglio": dettaglio, "_body": body}
    if n:
        p1["estratto_corpo"] = _estratto(body)
    return p1


def cerca_pattern(testo, pattern_lista):
    """Cerca uno qualsiasi dei pattern. Restituisce primo match o None."""
    if not testo:
        return None
    testo_lc = testo.lower()
    for pat in pattern_lista:
        m = re.search(pat, testo_lc)
        if m:
            return m.group(0)
    return None


def passaggio_2_spedizione(body_bytes, destinazione):
    """Spedizione verso destinazione (default Italia)."""
    if not body_bytes:
        return {"esito": False, "dettaglio": "Pagina vuota o non scaricata."}
    try:
        testo = body_bytes.decode("utf-8", errors="ignore")
    except Exception:
        testo = ""
    if destinazione.lower().startswith("italia"):
        match = cerca_pattern(testo, PATTERN_SPEDIZIONE_IT)
        if match:
            return {"esito": True, "dettaglio": f"Pattern spedizione IT trovato: '{match}'"}
        return {"esito": False,
                "dettaglio": "Nessun pattern spedizione IT trovato in pagina. Verifica manuale richiesta."}
    return {"esito": False,
            "dettaglio": f"Destinazione '{destinazione}' non supportata da euristica. Verifica manuale."}


def passaggio_3_fattura(body_bytes, tier_piattaforma):
    """Fattura emessa secondo tier piattaforma."""
    if not body_bytes:
        return {"esito": False, "tipo": "nessuna",
                "dettaglio": "Pagina vuota o non scaricata."}
    try:
        testo = body_bytes.decode("utf-8", errors="ignore")
    except Exception:
        testo = ""
    if cerca_pattern(testo, PATTERN_FATTURA_ELETTRONICA):
        return {"esito": True, "tipo": "elettronica_it",
                "dettaglio": "Pattern fattura elettronica IT trovato in pagina."}
    if cerca_pattern(testo, PATTERN_FATTURA_GENERICA):
        # se tier italia ma trova solo fattura generica: probabile elettronica IT non dichiarata
        if tier_piattaforma == "italia":
            return {"esito": True, "tipo": "elettronica_it",
                    "dettaglio": "Pattern fattura generica trovato; tier italia presume fattura elettronica IT."}
        return {"esito": True, "tipo": "altra_fattura",
                "dettaglio": "Pattern fattura generica trovato."}
    return {"esito": False, "tipo": "nessuna",
            "dettaglio": "Nessun pattern fattura trovato in pagina. Verifica manuale richiesta."}


def passaggio_4_garanzia(body_bytes):
    """Garanzia e reso documentati."""
    if not body_bytes:
        return {"esito": False, "dettaglio": "Pagina vuota o non scaricata."}
    try:
        testo = body_bytes.decode("utf-8", errors="ignore")
    except Exception:
        testo = ""
    match = cerca_pattern(testo, PATTERN_GARANZIA)
    if match:
        return {"esito": True, "dettaglio": f"Pattern garanzia/reso trovato: '{match}'"}
    return {"esito": False,
            "dettaglio": "Nessun pattern garanzia/reso trovato in pagina. Verifica manuale richiesta."}


def selftest():
    """Self-test offline: simula i due percorsi (body presente / body assente)
    con dati finti, senza alcun accesso di rete.

    Il percorso "body assente" riproduce la condizione del bug storico (HEAD
    riuscita senza body) e verifica che i passaggi 2-4 la segnalino come
    negativa; il percorso "body presente" verifica che con una pagina che
    contiene i pattern attesi i passaggi 2-4 diano esito positivo.
    """
    body_ok = ("Spedizione in Italia in 24/48h. Fattura elettronica tramite "
               "Sistema di Interscambio (SdI), codice destinatario richiesto "
               "al checkout. 2 anni di garanzia legale; diritto di recesso "
               "entro 14 giorni; reso entro 30 giorni.").encode("utf-8")
    body_vuoto = b""
    casi = []

    p2 = passaggio_2_spedizione(body_ok, "Italia")
    casi.append(("passaggio 2, body presente -> positivo", p2["esito"] is True))
    p3 = passaggio_3_fattura(body_ok, "italia")
    casi.append(("passaggio 3, body presente -> elettronica_it",
                 p3["esito"] is True and p3["tipo"] == "elettronica_it"))
    p4 = passaggio_4_garanzia(body_ok)
    casi.append(("passaggio 4, body presente -> positivo", p4["esito"] is True))
    punti_ok = 1 + int(p2["esito"]) + int(p3["esito"]) + int(p4["esito"])
    casi.append(("punteggio percorso body presente = 4/4", punti_ok == 4))

    q2 = passaggio_2_spedizione(body_vuoto, "Italia")
    q3 = passaggio_3_fattura(body_vuoto, "italia")
    q4 = passaggio_4_garanzia(body_vuoto)
    casi.append(("passaggio 2, body assente -> negativo", q2["esito"] is False))
    casi.append(("passaggio 3, body assente -> negativo e tipo nessuna",
                 q3["esito"] is False and q3["tipo"] == "nessuna"))
    casi.append(("passaggio 4, body assente -> negativo", q4["esito"] is False))
    casi.append(("limite redirezioni dichiarato = 3",
                 _RedirectLimitato.max_redirections == 3))

    # --- stato intermedio: pagina raggiungibile, verifica automatica impedita ---
    body_challenge = (b"<html><head><title>Just a moment...</title></head><body>"
                      b"<h1>Attendere prego</h1><p>Checking your browser before "
                      b"accessing the store. DDoS protection by Cloudflare. "
                      b"Please enable JavaScript and cookies to continue.</p>"
                      + b"<p>filler</p>" * 200 + b"</body></html>")
    body_404 = (b"<html><body><h1>404 - Pagina non trovata</h1><p>Il prodotto "
                b"cercato non esiste piu' nel catalogo.</p>"
                + b"<p>suggerimenti</p>" * 200 + b"</body></html>")
    casi.append(("403 con challenge anti-bot -> bot_block",
                 rileva_bot_block(403, body_challenge) == "bot_block"))
    casi.append(("403 senza corpo -> bot_block (stato di blocco)",
                 rileva_bot_block(403, b"") == "bot_block"))
    casi.append(("429 rate limit -> bot_block",
                 rileva_bot_block(429, b"") == "bot_block"))
    casi.append(("404 con corpo di pagina inesistente -> nessun blocco (scartato)",
                 rileva_bot_block(404, body_404) is None))
    casi.append(("timeout/DNS (status 0) -> nessun blocco (scartato)",
                 rileva_bot_block(0, b"") is None))
    casi.append(("200 con challenge in pagina -> bot_block",
                 rileva_bot_block(200, body_challenge) == "bot_block"))
    casi.append(("200 con corpo troppo breve -> contenuto_non_analizzabile",
                 rileva_bot_block(200, b"<html><body><div id=app></div></body></html>")
                 == "contenuto_non_analizzabile"))
    casi.append(("200 con pagina piena e leggibile -> nessun blocco",
                 rileva_bot_block(200, body_ok + b" x" * 1500) is None))
    casi.append(("corpo degli errori conservato: estratto diagnostico non vuoto",
                 "Just a moment" in _estratto(body_challenge)))
    casi.append(("stati di risorsa assente e di blocco sono insiemi disgiunti",
                 not (STATI_ASSENTE & STATI_BLOCCO)))

    falliti = [nome for nome, ok in casi if not ok]
    for nome, ok in casi:
        print(f"[{'OK' if ok else 'FAIL'}] {nome}")
    print(f"Self-test: {'SUPERATO' if not falliti else 'FALLITO'} "
          f"({len(casi) - len(falliti)}/{len(casi)})")
    return 0 if not falliti else 1


def main():
    ap = argparse.ArgumentParser(description="Verifica acquistabilità link in 4 passaggi.")
    ap.add_argument("--url", help="URL della pagina prodotto")
    ap.add_argument("--selftest", action="store_true",
                    help="Esegue il self-test offline (senza rete) ed esce")
    ap.add_argument("--destinazione", default="Italia", help="Destinazione di spedizione")
    ap.add_argument("--tier-piattaforma", default="italia",
                    choices=["italia", "europa", "mondo", "sconosciuto"],
                    help="Tier della piattaforma (vedi classifica_piattaforma.py)")
    ap.add_argument("--output", help="Path file output JSON")
    args = ap.parse_args()

    if args.selftest:
        return selftest()
    if not args.url:
        ap.error("--url è obbligatorio (salvo --selftest)")

    rapporto = {
        "url": args.url,
        "destinazione": args.destinazione,
        "tier_piattaforma": args.tier_piattaforma,
        "data_verifica": datetime.now().isoformat(timespec="seconds"),
        "skill_versione": "1.0.0",
    }

    p1 = passaggio_1_pagina(args.url, args.destinazione)
    body = p1.pop("_body", b"")
    rapporto["passaggio_1_pagina"] = p1
    rapporto["motivo_esito"] = None
    rapporto["flag_verifica_manuale"] = False
    if not p1["esito"]:
        rapporto["punteggio_totale"] = 0
        motivo = rileva_bot_block(p1["status"], body)
        if motivo:
            # Pagina raggiungibile ma verifica automatica impedita: non è un
            # rifiuto, è una voce da verificare a mano.
            rapporto["esito_finale"] = "da_verificare_manualmente"
            rapporto["motivo_esito"] = motivo
            rapporto["flag_verifica_manuale"] = True
            rapporto["note"] = (
                "Passaggio 1 non superato per protezione anti-bot dello store "
                "(la pagina risponde ma la verifica automatica è impedita): "
                "verificare a mano prima di scartare la voce.")
        else:
            rapporto["esito_finale"] = "scartato"
            rapporto["note"] = "Passaggio 1 fallito: pagina non raggiungibile o non valida."
    else:
        rapporto["passaggio_2_spedizione"] = passaggio_2_spedizione(body, args.destinazione)
        rapporto["passaggio_3_fattura"] = passaggio_3_fattura(body, args.tier_piattaforma)
        rapporto["passaggio_4_garanzia"] = passaggio_4_garanzia(body)
        punti = sum([
            int(rapporto["passaggio_1_pagina"]["esito"]),
            int(rapporto["passaggio_2_spedizione"]["esito"]),
            int(rapporto["passaggio_3_fattura"]["esito"]),
            int(rapporto["passaggio_4_garanzia"]["esito"]),
        ])
        rapporto["punteggio_totale"] = punti
        if punti == 4:
            rapporto["esito_finale"] = "accettato"
            rapporto["note"] = "Tutti e quattro i passaggi superati."
        elif punti == 3:
            rapporto["esito_finale"] = "accettato_con_riserva"
            rapporto["note"] = "Tre passaggi su quattro superati; annotare l'esito ambiguo."
        else:
            motivo = rileva_bot_block(200, body)
            if motivo:
                # 200 di facciata: challenge anti-bot o pagina senza testo
                # utile. Lo store può essere idoneo: non si scarta, si segnala.
                rapporto["esito_finale"] = "da_verificare_manualmente"
                rapporto["motivo_esito"] = motivo
                rapporto["flag_verifica_manuale"] = True
                rapporto["note"] = (
                    f"Solo {punti} passaggi su 4 superati, ma la verifica automatica "
                    f"è impedita ({motivo}): la pagina risponde 200 senza contenuto "
                    f"analizzabile. Verificare a mano prima di scartare la voce.")
            else:
                rapporto["esito_finale"] = "scartato"
                rapporto["note"] = f"Solo {punti} passaggi su 4 superati; ricerca alternative."

    rapporto["fattura_disponibile_inferita"] = rapporto.get("passaggio_3_fattura", {}).get("tipo", "verifica")

    output_json = json.dumps(rapporto, indent=2, ensure_ascii=False)
    print(output_json)
    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            f.write(output_json + "\n")
    if rapporto["esito_finale"].startswith("accettato"):
        return 0
    if rapporto["esito_finale"] == "da_verificare_manualmente":
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
