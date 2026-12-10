#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""classifica_piattaforma.py — Skill ricerca-internet v1.0.0, modalità materiale.

Classifica una piattaforma e-commerce in uno dei tre tier geografici
(italia, europa, mondo) sulla base della whitelist verificata e
documentata in docs/materiale/whitelist-piattaforme-{it,eu,mondo}.md.

Restituisce anche l'attesa di fattura emessa secondo la tipologia di
piattaforma.

Uso:
    python classifica_piattaforma.py --piattaforma "norauto.it"
    python classifica_piattaforma.py --piattaforma "conrad.de"
    python classifica_piattaforma.py --piattaforma "aliexpress.com"

Output: JSON su stdout con i campi
    {
      "piattaforma_input": "...",
      "trovata_in_whitelist": true/false,
      "tier": "italia|europa|mondo|sconosciuto",
      "nome_piattaforma": "...",
      "ranking_affidabilita": int 1-5,
      "fattura_attesa": "elettronica_it|altra_fattura|nessuna|verifica",
      "note": "..."
    }
"""
import argparse
import json
import sys
from urllib.parse import urlparse

# Whitelist tier 1 (Italia) — 17 piattaforme (revisione 2026-08-06)
WHITELIST_IT = {
    "amazon.it": {"nome": "Amazon.it", "ranking": 5, "fattura": "elettronica_it",
                  "note": "Per articoli venduti e spediti da Amazon"},
    "ebay.it": {"nome": "eBay.it", "ranking": 3, "fattura": "verifica",
                "note": "Fattura dipende dal singolo venditore"},
    "mediaworld.it": {"nome": "Mediaworld.it", "ranking": 4, "fattura": "elettronica_it",
                      "note": "Fattura su richiesta esplicita"},
    "unieuro.it": {"nome": "Unieuro.it", "ranking": 4, "fattura": "elettronica_it",
                   "note": "Fattura su richiesta esplicita"},
    "norauto.it": {"nome": "Norauto.it", "ranking": 5, "fattura": "elettronica_it",
                   "note": "Catena specializzata automotive"},
    "ricambi24.it": {"nome": "Ricambi24.it", "ranking": 4, "fattura": "elettronica_it",
                     "note": "Ricambi automotive"},
    "autodoc.it": {"nome": "Autodoc.it", "ranking": 3, "fattura": "elettronica_it",
                   "note": "Verificare emissione fattura caso per caso"},
    "phonocar.it": {"nome": "Phonocar.it", "ranking": 5, "fattura": "elettronica_it",
                    "note": "Distributore specializzato car audio"},
    "elettromedia.eu": {"nome": "Elettromedia.eu", "ranking": 5, "fattura": "elettronica_it",
                        "note": "Sito ufficiale gruppo Audison/Hertz"},
    # elettromedia.it rimosso il 2026-08-06: produttore (redirect a elettromedia.com),
    # nessun e-commerce diretto al pubblico. Non e' uno store.
    "rs-online.com": {"nome": "RS Online (IT)", "ranking": 5, "fattura": "elettronica_it",
                      "note": "Filiale italiana di RS Group plc (ex Electrocomponents plc)"},
    "conrad.it": {"nome": "Conrad.it", "ranking": 5, "fattura": "elettronica_it",
                  "note": "Filiale italiana"},
    # distrelec.it sostituito il 2026-08-06 da it.rs-online.com: RS Group plc ha
    # assorbito Distrelec nel 2023; distrelec.it reindirizza a it.rs-online.com.
    "it.rs-online.com": {"nome": "RS (RS Group plc)", "ranking": 5, "fattura": "elettronica_it",
                         "note": "RS (RS Group plc), che ha assorbito Distrelec nel 2023; "
                                 "distrelec.it reindirizza qui"},
    "farnell.com": {"nome": "Farnell (IT)", "ranking": 4, "fattura": "elettronica_it",
                    "note": "Filiale italiana"},
    "leroymerlin.it": {"nome": "Leroymerlin.it", "ranking": 4, "fattura": "elettronica_it",
                       "note": "Fai-da-te edile"},
    "brico.io": {"nome": "Brico (IT)", "ranking": 4, "fattura": "elettronica_it",
                 "note": "Tecnomat, ex Bricoman, gruppo ADEO; Brico OK e' insegna estranea"},
    "ollo.it": {"nome": "Ollo.it", "ranking": 4, "fattura": "elettronica_it",
                "note": "Informatica B2B/B2C; attivo, gestore Embaldo S.r.l., "
                        "verificato 2026-08-06"},
    "buffetti.it": {"nome": "Buffetti.it", "ranking": 4, "fattura": "elettronica_it",
                    "note": "Cancelleria, ufficio"},
}

# Whitelist tier 2 (Europa) — 18 piattaforme (revisione 2026-08-06)
WHITELIST_EU = {
    "amazon.de": {"nome": "Amazon.de", "ranking": 4, "fattura": "altra_fattura",
                  "note": "Reverse charge gestito per partita IVA UE"},
    "amazon.fr": {"nome": "Amazon.fr", "ranking": 4, "fattura": "altra_fattura",
                  "note": "Reverse charge gestito per partita IVA UE"},
    "amazon.es": {"nome": "Amazon.es", "ranking": 4, "fattura": "altra_fattura",
                  "note": "Reverse charge gestito per partita IVA UE"},
    "cdiscount.com": {"nome": "Cdiscount.com", "ranking": 3, "fattura": "altra_fattura",
                      "note": "Marketplace francese"},
    "otto.de": {"nome": "Otto.de", "ranking": 3, "fattura": "altra_fattura",
                "note": "Catena retail tedesca"},
    "conrad.de": {"nome": "Conrad.de", "ranking": 5, "fattura": "altra_fattura",
                  "note": "Conrad Electronic SE (DE)"},
    "reichelt.com": {"nome": "Reichelt.com", "ranking": 5, "fattura": "altra_fattura",
                     "note": "Distributore tedesco elettronica"},
    "tme.eu": {"nome": "TME.eu", "ranking": 4, "fattura": "altra_fattura",
               "note": "Polonia, reverse charge per VIES"},
    # mouser.com e digikey.com spostati nel tier mondo il 2026-08-06 (sedi USA);
    # gli ordini europei restano evasi dai magazzini tedeschi.
    "element14.com": {"nome": "Element14.com", "ranking": 4, "fattura": "altra_fattura",
                      "note": "Versione europea Premier Farnell"},
    "autodoc.de": {"nome": "Autodoc.de", "ranking": 3, "fattura": "altra_fattura",
                   "note": "Cautela su fattura e resi"},
    "atu.de": {"nome": "ATU.de", "ranking": 4, "fattura": "altra_fattura",
               "note": "Catena tedesca automotive"},
    "norauto.fr": {"nome": "Norauto.fr", "ranking": 3, "fattura": "altra_fattura",
                   "note": "Spedizione verso IT limitata"},
    # carparts-cat.com rimosso il 2026-08-06: piattaforma B2B multi-tenant ad
    # accesso con login, non store al pubblico.
    "manomano.fr": {"nome": "Manomano.fr", "ranking": 3, "fattura": "verifica",
                    "note": "Marketplace, fattura dal singolo venditore"},
    "bauhaus.info": {"nome": "Bauhaus.info", "ranking": 3, "fattura": "altra_fattura",
                     "note": "Catena DE, spedizione IT limitata"},
    "hornbach.de": {"nome": "Hornbach.de", "ranking": 3, "fattura": "altra_fattura",
                    "note": "Catena DE edile/giardino"},
    "thomann.de": {"nome": "Thomann.de", "ranking": 5, "fattura": "altra_fattura",
                   "note": "Eccellente reputazione audio professionale"},
    "bax-shop.nl": {"nome": "Bax-shop.nl", "ranking": 4, "fattura": "altra_fattura",
                    "note": "Audio professionale (NL)"},
    "notebooksbilliger.de": {"nome": "Notebooksbilliger.de", "ranking": 4, "fattura": "altra_fattura",
                             "note": "Distributore tedesco IT"},
    # misco.eu rimosso il 2026-08-06: dominio in vendita; Misco Italy in
    # concordato liquidatorio. Store morto.
}

# Whitelist tier 3 (Mondo) — 12 piattaforme (revisione 2026-08-06)
WHITELIST_MONDO = {
    "amazon.com": {"nome": "Amazon.com (USA)", "ranking": 3, "fattura": "altra_fattura",
                   "note": "Spedizione tramite Amazon Global, dazi e IVA in dogana"},
    "ebay.com": {"nome": "eBay.com (USA)", "ranking": 2, "fattura": "verifica",
                 "note": "Fattura dipende dal singolo venditore"},
    "aliexpress.com": {"nome": "AliExpress.com", "ranking": 2, "fattura": "verifica",
                       "note": "Warehouse EU per molti prodotti riduce tempi e dazi"},
    "banggood.com": {"nome": "Banggood.com", "ranking": 2, "fattura": "altra_fattura",
                     "note": "Magazzino EU per molti prodotti"},
    # gearbest.com rimosso il 2026-08-06: operatore originario fallito nel 2021;
    # la vetrina attuale ha proprieta' non verificabile. Non affidabile.
    "adafruit.com": {"nome": "Adafruit.com", "ranking": 4, "fattura": "altra_fattura",
                     "note": "Qualità eccellente ma dazi e tempi USA"},
    "mouser.com": {"nome": "Mouser.com (USA)", "ranking": 5, "fattura": "altra_fattura",
                   "note": "Sede USA (TX); ordini EU evasi dal magazzino tedesco"},
    "digikey.com": {"nome": "Digikey.com (USA)", "ranking": 5, "fattura": "altra_fattura",
                    "note": "Sede USA (MN); ordini EU evasi dal magazzino tedesco"},
    "sparkfun.com": {"nome": "Sparkfun.com", "ranking": 4, "fattura": "altra_fattura",
                     "note": "Qualità eccellente ma dazi e tempi USA"},
    "crutchfield.com": {"nome": "Crutchfield.com", "ranking": 4, "fattura": "altra_fattura",
                        "note": "Catena USA car audio, spedizione IT limitata"},
    "sonicelectronix.com": {"nome": "Sonicelectronix.com", "ranking": 3, "fattura": "altra_fattura",
                            "note": "Catena USA car audio"},
    "komplett.no": {"nome": "Komplett.no", "ranking": 3, "fattura": "altra_fattura",
                    "note": "Norvegia (SEE non UE)"},
    "newegg.com": {"nome": "Newegg.com (USA)", "ranking": 3, "fattura": "altra_fattura",
                   "note": "Spedizione internazionale limitata"},
}


def estrai_dominio(piattaforma):
    """Estrae il dominio da una stringa libera o da URL."""
    p = piattaforma.strip().lower()
    if p.startswith(("http://", "https://")):
        netloc = urlparse(p).netloc
        if netloc.startswith("www."):
            netloc = netloc[4:]
        return netloc
    if p.startswith("www."):
        p = p[4:]
    return p


def classifica(piattaforma):
    dominio = estrai_dominio(piattaforma)
    for tier, whitelist in [("italia", WHITELIST_IT),
                              ("europa", WHITELIST_EU),
                              ("mondo", WHITELIST_MONDO)]:
        if dominio in whitelist:
            entry = whitelist[dominio]
            return {
                "piattaforma_input": piattaforma,
                "dominio_normalizzato": dominio,
                "trovata_in_whitelist": True,
                "tier": tier,
                "nome_piattaforma": entry["nome"],
                "ranking_affidabilita": entry["ranking"],
                "fattura_attesa": entry["fattura"],
                "note": entry["note"],
            }
    return {
        "piattaforma_input": piattaforma,
        "dominio_normalizzato": dominio,
        "trovata_in_whitelist": False,
        "tier": "sconosciuto",
        "nome_piattaforma": dominio,
        "ranking_affidabilita": None,
        "fattura_attesa": "verifica",
        "note": "Piattaforma non in whitelist. Richiede motivazione esplicita per ingresso a registro.",
    }


def main():
    ap = argparse.ArgumentParser(description="Classifica una piattaforma in uno dei tre tier.")
    ap.add_argument("--piattaforma", required=True,
                    help="Nome dominio (es. norauto.it) o URL completo")
    ap.add_argument("--output", help="Path opzionale per salvare il risultato JSON")
    args = ap.parse_args()
    risultato = classifica(args.piattaforma)
    output_json = json.dumps(risultato, indent=2, ensure_ascii=False)
    print(output_json)
    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            f.write(output_json + "\n")
    return 0 if risultato["trovata_in_whitelist"] else 1


if __name__ == "__main__":
    sys.exit(main())
