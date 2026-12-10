"""Specifiche tecniche KDP calcolate dai parametri datati in dati/kdp-parametri.yaml.

Nessun valore numerico è scritto nel codice: margini, spessori, formati, limiti e prezzi
vengono tutti dal file dei parametri, che riporta fonte e data di verifica di ciascun blocco.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

from .config import ParametriKDP
from .util import ErroreKDP


def chiave_carta(inchiostro: str, carta: str) -> str:
    """Normalizza la combinazione inchiostro/carta nella chiave usata dai parametri."""
    if inchiostro == "bn":
        return {"crema": "bn_crema", "groundwood": "bn_groundwood"}.get(carta, "bn_bianca")
    if inchiostro in ("colore_standard", "colore_premium"):
        return inchiostro
    raise ErroreKDP(f"Inchiostro non valido: {inchiostro} (bn | colore_standard | colore_premium)")


def formato_pollici(formato: str) -> tuple[float, float]:
    try:
        w, h = formato.lower().replace(" ", "").split("x")
        return float(w), float(h)
    except Exception as exc:
        raise ErroreKDP(f"Formato non leggibile: «{formato}» (atteso es. 5.5x8.5)") from exc


def verifica_formato(par: ParametriKDP, tipo: str, formato: str, chiave: str) -> list[str]:
    """Restituisce i problemi di compatibilità fra formato, tipo di legatura e carta (lista vuota se valido)."""
    problemi = []
    supportati = par["cartaceo"][tipo]["formati"]
    voce = supportati.get(formato)
    if voce is None:
        problemi.append(f"Il formato {formato} non è fra quelli supportati per la copertina {tipo}: "
                        f"{', '.join(supportati)}")
        return problemi
    ammessi = voce.get("carte")
    if ammessi and chiave not in ammessi:
        problemi.append(f"Il formato {formato} ({tipo}) non è disponibile con {chiave}; ammessi: {', '.join(ammessi)}")
    return problemi


def limiti_pagine(par: ParametriKDP, tipo: str, formato: str, chiave: str) -> tuple[int, int]:
    voce = par["cartaceo"][tipo]["formati"].get(formato, {})
    pag = voce.get("pagine", {}).get(chiave) or par["cartaceo"][tipo]["pagine"][chiave]
    return int(pag[0]), int(pag[1])


def margine_interno_minimo(par: ParametriKDP, pagine: int) -> float:
    fasce = par["cartaceo"]["margine_interno_per_pagine"]
    if pagine < fasce[0][0]:
        return float(fasce[0][2])
    for minimo, massimo, valore in fasce:
        if minimo <= pagine <= massimo:
            return float(valore)
    return float(par["cartaceo"]["margine_interno_per_pagine"][-1][2])


@dataclass
class GeometriaInterno:
    rifilo_larghezza: float
    rifilo_altezza: float
    pagina_larghezza: float
    pagina_altezza: float
    margine_interno: float
    margine_esterno: float
    margine_alto: float
    margine_basso: float
    discesa_capitolo: float
    bleed: bool
    margine_interno_minimo: float
    margine_esterno_minimo: float

    def per_typst(self) -> dict:
        return asdict(self)


def geometria_interno(par: ParametriKDP, formato: str, pagine: int, bleed: bool) -> GeometriaInterno:
    """Margini di progetto = minimi KDP + respiro tipografico proporzionato al formato."""
    w, h = formato_pollici(formato)
    c = par["cartaceo"]
    ab = float(c["abbondanza"]) if bleed else 0.0
    gutter_min = margine_interno_minimo(par, pagine)
    esterno_min = float(c["margine_esterno_minimo"]["con_bleed" if bleed else "senza_bleed"])
    progetto = c["margini_progetto"]
    respiro = float(progetto["respiro_cucitura"])
    # i minimi KDP «con bleed» sono già misurati dal bordo della pagina con abbondanza; le quote
    # proporzionali sono riferite al rifilo e ricevono l'abbondanza
    esterno = max(esterno_min + float(progetto["respiro_esterno"]), w * float(progetto["esterno_quota_larghezza"]) + ab)
    alto = max(esterno_min + float(progetto["respiro_alto"]), h * float(progetto["alto_quota_altezza"]) + ab)
    basso = max(esterno_min + float(progetto["respiro_basso"]), h * float(progetto["basso_quota_altezza"]) + ab)
    return GeometriaInterno(
        rifilo_larghezza=w, rifilo_altezza=h,
        pagina_larghezza=round(w + ab, 4), pagina_altezza=round(h + 2 * ab, 4),
        margine_interno=round(gutter_min + respiro, 4),
        margine_esterno=round(esterno, 4),
        margine_alto=round(alto, 4),
        margine_basso=round(basso, 4),
        discesa_capitolo=round(h * float(progetto["discesa_capitolo_quota"]), 4),
        bleed=bleed, margine_interno_minimo=gutter_min, margine_esterno_minimo=esterno_min,
    )


def spessore_dorso(par: ParametriKDP, tipo: str, pagine: int, chiave: str) -> float:
    if tipo == "rigida":
        tabella = par["cartaceo"]["rigida"].get("dorso_tabella")
        if tabella:
            for minimo, massimo, valore in tabella:
                if minimo <= pagine <= massimo:
                    return float(valore)
    return round(pagine * float(par["cartaceo"]["spessore_pagina"][chiave]), 4)


def geometria_copertina(par: ParametriKDP, tipo: str, formato: str, pagine: int, chiave: str,
                        calcolatore: dict | None = None) -> dict:
    """Dimensioni della copertina avvolgente (pollici).

    Flessibile: formula KDP (abbondanza + retro + dorso + fronte + abbondanza).
    Rigida: KDP non pubblica la formula del dorso; valgono i valori del calcolatore ufficiale
    (`kdp.rigida.calcolatore`). In loro assenza la geometria è marcata come provvisoria:
    utile per approvare il progetto grafico, non per il caricamento.
    """
    w, h = formato_pollici(formato)
    c = par["cartaceo"]
    cop = c[tipo]["copertina"]
    esterno = float(cop["esterno"])
    bc = c["codice_a_barre"]
    provvisoria = False
    if tipo == "rigida":
        calc = calcolatore or {}
        if all(calc.get(k) for k in ("larghezza_totale", "altezza_totale", "dorso")):
            dorso = float(calc["dorso"])
            larghezza, altezza = float(calc["larghezza_totale"]), float(calc["altezza_totale"])
            pannello = (larghezza - dorso - 2 * esterno) / 2
            alt_pannello = altezza - 2 * esterno
        else:
            provvisoria = True
            dorso = round(pagine * float(c["spessore_pagina"][chiave]), 4)
            pannello, alt_pannello = w, h
            larghezza, altezza = 2 * esterno + 2 * w + dorso, 2 * esterno + h
        distanza_dorso = float(cop["zona_cerniera"]) + float(bc["distanza_dorso"])
        distanza_basso = float(cop["barcode_distanza_basso"])
    else:
        dorso = spessore_dorso(par, tipo, pagine, chiave)
        pannello, alt_pannello = w, h
        larghezza, altezza = 2 * esterno + 2 * w + dorso, 2 * esterno + h
        distanza_dorso, distanza_basso = float(bc["distanza_dorso"]), float(bc["distanza_basso"])
    sicurezza = float(cop["sicurezza"])
    bx = esterno + pannello - distanza_dorso - float(bc["larghezza"])
    by = esterno + alt_pannello - distanza_basso - float(bc["altezza"])
    return {
        "larghezza": round(larghezza, 4), "altezza": round(altezza, 4),
        "rifilo_larghezza": round(pannello, 4), "rifilo_altezza": round(alt_pannello, 4),
        "esterno": esterno, "cerniera": float(cop.get("cerniera", 0.0)),
        "zona_cerniera": float(cop.get("zona_cerniera", 0.0)),
        "dorso": round(dorso, 4), "sicurezza": sicurezza, "bordi": max(float(c["bordi_minimo"]), sicurezza),
        "dorso_margine_testo": float(c["dorso_margine_testo"]),
        "dorso_margine_verticale": round(esterno + max(sicurezza, 0.25), 4),
        "barcode": {"x": round(bx, 4), "y": round(by, 4), "w": float(bc["larghezza"]), "h": float(bc["altezza"])},
        "testo_dorso_ammesso": pagine >= int(c["testo_dorso_pagine_minime"]),
        "provvisoria": provvisoria,
        "pagine": pagine, "tipo": tipo, "formato": formato, "carta": chiave,
    }


def geometria_ebook(par: ParametriKDP) -> dict:
    e = par["ebook"]["copertina"]
    w_px, h_px = int(e["larghezza_px"]), int(e["altezza_px"])
    dpi = 300
    return {"larghezza": w_px / dpi, "altezza": h_px / dpi, "sicurezza": float(e.get("sicurezza_quota", 0.05)) * w_px / dpi,
            "px": (w_px, h_px), "dpi": dpi}
