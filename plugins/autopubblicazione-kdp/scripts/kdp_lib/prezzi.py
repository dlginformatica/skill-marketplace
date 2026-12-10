"""Calcolatore di costi di stampa e royalty KDP (amazon.it per default, EUR).

Regole applicate (dati/kdp-parametri.yaml, verificati alla fonte):
  cartaceo  royalty = quota × prezzo IVA esclusa − costo di stampa; quota 50% fino a 9,98 €, 60% da 9,99 €;
            il prezzo si inserisce IVA esclusa e Amazon aggiunge l'IVA (4% in Italia per i libri).
  ebook     prezzo inserito IVA inclusa; 70% = 0,70 × (prezzo − IVA − consegna), 35% = 0,35 × (prezzo − IVA);
            il 70% richiede prezzo nella fascia e almeno il 20% in meno del cartaceo.
Il calcolo informa la decisione dell'autore: la scelta del prezzo resta sua.
"""
from __future__ import annotations

import math

from .config import ParametriKDP, Progetto
from .specifiche import chiave_carta, formato_pollici
from .util import Rapporto


def _arrotonda(x: float) -> float:
    return round(x + 1e-9, 2)


def _per_eccesso(x: float) -> float:
    """Arrotondamento al centesimo superiore, senza aggiungere un centesimo ai quozienti esatti."""
    return math.ceil(round(x * 100, 6)) / 100


def _pari(pagine: int) -> int:
    """KDP arrotonda il numero di pagine al pari prima di calcolare il costo."""
    return pagine + (pagine % 2)


def costo_stampa(par: ParametriKDP, tipo: str, formato: str, inchiostro: str, carta: str, pagine: int,
                 valuta: str = "EUR") -> float:
    w, h = formato_pollici(formato)
    grande = w > float(par["cartaceo"]["formato_grande"]["larghezza_oltre"]) or h > float(par["cartaceo"]["formato_grande"]["altezza_oltre"])
    classe = "grande" if grande else "normale"
    chiave = "bn_groundwood" if (inchiostro == "bn" and carta == "groundwood") else ("bn" if inchiostro == "bn" else inchiostro)
    fasce = par["costi_stampa"][tipo][valuta][classe][chiave]
    pagine = _pari(int(pagine))
    candidati = [fisso + pagine * per_pag for da, a, fisso, per_pag in fasce if da <= pagine <= a]
    if not candidati:
        raise ValueError(f"Nessuna fascia di costo per {pagine} pagine ({tipo}, {chiave})")
    return _arrotonda(max(candidati))   # sovrapposizioni di fascia: prudenzialmente il costo maggiore


def quota_cartaceo(par: ParametriKDP, prezzo_iva_esclusa: float, valuta: str = "EUR") -> float:
    r = par["royalty"]["cartaceo"]
    return float(r["quota_alta"] if prezzo_iva_esclusa >= float(r["soglie"][valuta]["da"]) else r["quota_bassa"])


def prezzo_minimo_cartaceo(par: ParametriKDP, costo: float, valuta: str = "EUR") -> float:
    """Prezzo minimo IVA esclusa secondo KDP: costo di stampa diviso per la quota applicabile."""
    r = par["royalty"]["cartaceo"]
    minimo_basso = _per_eccesso(costo / float(r["quota_bassa"]))
    if minimo_basso <= float(r["soglie"][valuta]["fino_a"]):
        return minimo_basso
    return max(float(r["soglie"][valuta]["da"]), _per_eccesso(costo / float(r["quota_alta"])))


def royalty_cartaceo(par: ParametriKDP, prezzo: float, costo: float, valuta: str = "EUR", espansa: bool = False) -> float:
    q = float(par["royalty"]["cartaceo"]["distribuzione_espansa"]) if espansa else quota_cartaceo(par, prezzo, valuta)
    return _arrotonda(q * prezzo - costo)


def royalty_ebook(par: ParametriKDP, prezzo_iva_inclusa: float, mb: float, piano: int, aliquota_iva: float,
                  marketplace: str = "amazon.it") -> dict:
    e = par["royalty"]["ebook"]
    netto = prezzo_iva_inclusa / (1 + aliquota_iva)
    if piano == 70:
        consegna = max(0.01, mb * float(e["costo_consegna_mb"][marketplace]))
        valore = 0.70 * (netto - consegna)
    else:
        consegna = 0.0
        valore = 0.35 * netto
    return {"netto_iva": _arrotonda(netto), "consegna": _arrotonda(consegna), "royalty": _arrotonda(valore)}


def calcola(progetto: Progetto, par: ParametriKDP, pagine: dict, mb_ebook: float | None) -> tuple[Rapporto, dict]:
    r = Rapporto("Prezzi e royalty (amazon.it, EUR)")
    iva = par["iva"]["amazon.it"]
    righe, dati = [], {}
    K = progetto.kdp
    prezzi_cartacei = {}
    for tipo in ("flessibile", "rigida"):
        if not progetto.formato_attivo(tipo) or not pagine.get(tipo):
            continue
        cfg = K[tipo]
        n = pagine[tipo]
        try:
            costo = costo_stampa(par, tipo, cfg["formato"], cfg.get("inchiostro", "bn"), cfg.get("carta", "crema"), n)
        except (KeyError, ValueError) as exc:
            r.errore("PRZ-COSTO", f"Costo di stampa non calcolabile per la {tipo}", str(exc))
            continue
        minimo = prezzo_minimo_cartaceo(par, costo)
        prezzo = cfg.get("prezzo_eur_iva_esclusa")
        voce = {"pagine": n, "costo_stampa": costo, "prezzo_minimo_iva_esclusa": minimo}
        r.info("PRZ-COSTO", f"{tipo.capitalize()}: {n} pagine, costo di stampa {costo:.2f} €; prezzo minimo {minimo:.2f} € IVA esclusa")
        if prezzo:
            prezzo = float(prezzo)
            roy = royalty_cartaceo(par, prezzo, costo)
            consumatore = _arrotonda(prezzo * (1 + float(iva["libro"])))
            prezzi_cartacei[tipo] = consumatore
            voce.update({"prezzo_iva_esclusa": prezzo, "prezzo_al_pubblico": consumatore,
                         "quota": quota_cartaceo(par, prezzo), "royalty": roy})
            massimo = float(par["royalty"]["cartaceo"]["prezzo_massimo"]["EUR"])
            if prezzo < minimo:
                r.errore("PRZ-MIN", f"{tipo}: prezzo {prezzo:.2f} € sotto il minimo di {minimo:.2f} €")
            elif prezzo > massimo:
                r.errore("PRZ-MAX", f"{tipo}: prezzo {prezzo:.2f} € oltre il massimo KDP di {massimo:.0f} €")
            elif float(par["royalty"]["cartaceo"]["soglie"]["EUR"]["fino_a"]) < prezzo < float(par["royalty"]["cartaceo"]["soglie"]["EUR"]["da"]):
                r.avviso("PRZ-SOGLIA", f"{tipo}: prezzo fra le due soglie di royalty")
            else:
                r.ok("PRZ-CART", f"{tipo}: {prezzo:.2f} € + IVA {float(iva['libro'])*100:g}% = {consumatore:.2f} € al pubblico; "
                                 f"royalty {roy:.2f} € a copia (quota {int(voce['quota']*100)}%)")
            if tipo == "flessibile" and cfg.get("distribuzione_espansa"):
                voce["royalty_distribuzione_espansa"] = royalty_cartaceo(par, prezzo, costo, espansa=True)
        for p in sorted({minimo, 9.99, 12.99, 14.99, 16.99}):
            if p >= minimo:
                righe.append((tipo, p, _arrotonda(p * (1 + float(iva["libro"]))), quota_cartaceo(par, p), royalty_cartaceo(par, p, costo)))
        dati[tipo] = voce
    if progetto.formato_attivo("ebook"):
        e = K["ebook"]
        if mb_ebook:
            mb = float(mb_ebook)
        else:
            mb = 0.5
            r.info("PRZ-EB-MB", "EPUB non ancora generato: costo di consegna stimato su 0,5 MB",
                   "Rieseguire `prezzi` dopo `ebook` per il valore esatto.")
        con_isbn = bool(str((K.get("isbn") or {}).get("ebook") or "").strip())
        aliquota = float(iva["ebook_con_isbn"] if con_isbn else iva["ebook_senza_isbn"])
        fascia = par["royalty"]["ebook"]["fascia_70"]["EUR"]
        voce = {"mb": mb, "aliquota_iva": aliquota, "fascia_70": fascia}
        r.info("PRZ-EB-IVA", f"IVA ebook su amazon.it applicata nel calcolo: {int(aliquota*100)}% ({'con' if con_isbn else 'senza'} ISBN proprio dell'ebook)",
               "Con ISBN l'aliquota ridotta è probabile ma non automatica (l'ISBN è necessario, non sufficiente: "
               "Ag. Entrate, Ris. 120/E/2017); confermare nel riepilogo prezzi di KDP." if con_isbn else
               "Con un ISBN proprio dell'ebook l'aliquota potrebbe scendere al 4%: vedi references/conformita.md §6.")
        prezzo = e.get("prezzo_eur_iva_inclusa")
        if prezzo:
            prezzo = float(prezzo)
            piano = int(e.get("piano_royalty", 70))
            if piano == 70 and not (fascia[0] <= prezzo <= fascia[1]):
                r.errore("PRZ-EB-FASCIA", f"Prezzo ebook {prezzo:.2f} € fuori dalla fascia 70% ({fascia[0]}–{fascia[1]} €)")
            if piano == 35:
                minimi = par["royalty"]["ebook"]["minimo_35"]["EUR"]
                soglia_min = minimi[0] if mb < 3 else (minimi[1] if mb <= 10 else minimi[2])
                if prezzo < soglia_min:
                    r.errore("PRZ-EB-MIN35", f"Prezzo ebook {prezzo:.2f} € sotto il minimo di {soglia_min} € per {mb:.1f} MB")
                if prezzo > float(par["royalty"]["ebook"]["massimo_35"]["EUR"]):
                    r.errore("PRZ-EB-MAX35", f"Prezzo ebook {prezzo:.2f} € oltre il massimo KDP")
            if piano == 70 and progetto.cfg["diritti"].get("dominio_pubblico"):
                r.errore("PRZ-EB-PD", "Opera di pubblico dominio: KDP applica solo il 35%")
            soglia = float(par["royalty"]["ebook"]["sconto_minimo_su_cartaceo_70"])
            for tipo, pubblico in prezzi_cartacei.items():
                if piano == 70 and prezzo > pubblico * (1 - soglia):
                    r.errore("PRZ-EB-CART", f"Per il 70% l'ebook deve costare almeno il {int(soglia*100)}% meno della {tipo} "
                                            f"({pubblico:.2f} €): massimo {pubblico*(1-soglia):.2f} €")
            calc = royalty_ebook(par, prezzo, mb, piano, aliquota)
            voce.update({"prezzo_iva_inclusa": prezzo, "piano": piano, **calc})
            r.ok("PRZ-EB", f"Ebook {prezzo:.2f} € IVA inclusa, piano {piano}%: royalty {calc['royalty']:.2f} € a copia",
                 f"netto IVA {calc['netto_iva']:.2f} €, consegna {calc['consegna']:.2f} €")
        for p in (2.99, 3.99, 4.99, 6.99, 9.99):
            for piano in (35, 70):
                if piano == 70 and not (fascia[0] <= p <= fascia[1]):
                    continue
                righe.append(("ebook", p, p, piano / 100, royalty_ebook(par, p, mb, piano, aliquota)["royalty"]))
        dati["ebook"] = voce
    tab = ["| Formato | Prezzo inserito in KDP | Prezzo al pubblico | Quota | Royalty a copia |", "|---|---|---|---|---|"]
    for f, p, pub, q, roy in righe:
        tab.append(f"| {f} | {p:.2f} € | {pub:.2f} € | {int(q*100)}% | {roy:.2f} € |")
    nota = (f"Parametri KDP verificati il {par.data_verifica}. Cartaceo: prezzo inserito IVA esclusa, Amazon aggiunge "
            "l'IVA al 4%. Ebook: prezzo inserito IVA inclusa. Il prezzo al pubblico dei libri cartacei è soggetto alla "
            "L. 128/2011 (sconti massimi): vedi references/conformita.md §6.")
    dati["markdown"] = nota + "\n\n" + "\n".join(tab)
    return r, dati
