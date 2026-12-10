"""Metadati KDP: validazione contro i limiti verificati e scheda di caricamento campo per campo.

Produce in uscita/metadati/:
  scheda-kdp.md     scheda leggibile, nell'ordine delle pagine KDP (forma canonica)
  scheda-kdp.json   stessi dati in forma strutturata (precompilazione assistita nel browser)
  descrizione.html  descrizione con i soli tag ammessi da KDP
"""
from __future__ import annotations

import html
import re
from html.parser import HTMLParser

from .config import ParametriKDP, Progetto
from .util import Rapporto, salva_json, scrivi_testo

STATO_OK, STATO_MANCA, STATO_AUTORE = "pronto", "DA COMPLETARE", "decisione dell'autore"


class _Tag(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tag = []

    def handle_starttag(self, tag, attrs):
        self.tag.append(tag.lower())


def pulisci_descrizione(testo: str, ammessi: list[str]) -> tuple[str, list[str]]:
    """Converte testo semplice in paragrafi HTML; rimuove i tag non ammessi segnalandoli."""
    testo = (testo or "").strip()
    if not testo:
        return "", []
    if "<" not in testo:
        paragrafi = [p.strip() for p in re.split(r"\n\s*\n", testo) if p.strip()]
        return "".join(f"<p>{html.escape(p, quote=False)}</p>" for p in paragrafi), []
    p = _Tag()
    p.feed(testo)
    vietati = sorted(set(t for t in p.tag if t not in ammessi))
    for t in vietati:
        testo = re.sub(rf"</?{t}\b[^>]*>", "", testo, flags=re.I)
    return testo, vietati


def lunghezza_visibile(html_testo: str) -> int:
    return len(html.unescape(re.sub(r"<[^>]+>", "", html_testo)))


def valida(progetto: Progetto, par: ParametriKDP) -> tuple[Rapporto, dict]:
    r = Rapporto("Metadati KDP")
    lim = par["metadati"]
    L, K = progetto.libro, progetto.kdp
    titolo, sotto = progetto.titolo, progetto.sottotitolo
    if not titolo:
        r.errore("MET-TIT", "Titolo mancante")
    lung = len(titolo) + len(sotto)
    if lung > int(lim["titolo_sottotitolo_max"]):
        r.errore("MET-TIT-LUNG", f"Titolo + sottotitolo: {lung} caratteri (limite {lim['titolo_sottotitolo_max']})")
    elif titolo:
        r.ok("MET-TIT-LUNG", f"Titolo + sottotitolo: {lung} caratteri")
    for parola in lim.get("termini_vietati_titolo", []):
        if re.search(rf"\b{re.escape(parola)}\b", f"{titolo} {sotto}", re.I):
            r.errore("MET-TIT-TERM", f"Termine non ammesso nel titolo o sottotitolo: «{parola}»")
    if not progetto.autore:
        r.errore("MET-AUT", "Nome dell'autore mancante")
    descr, vietati = pulisci_descrizione(L.get("descrizione", ""), lim["descrizione_tag_ammessi"])
    if not descr:
        r.errore("MET-DESC", "Descrizione mancante", "Redigerla con l'autore (vedi references/metadati.md).")
    else:
        n = lunghezza_visibile(descr)
        n_tot = len(descr)
        if n_tot > int(lim["descrizione_max"]):
            r.errore("MET-DESC-LUNG", f"Descrizione di {n_tot} caratteri HTML inclusi (limite {lim['descrizione_max']})")
        else:
            r.ok("MET-DESC-LUNG", f"Descrizione: {n} caratteri visibili, {n_tot} con i tag")
        if vietati:
            r.avviso("MET-DESC-TAG", f"Tag HTML rimossi perché non ammessi: {', '.join(vietati)}")
    chiavi = [str(k).strip() for k in K.get("parole_chiave") or [] if str(k).strip()]
    if not chiavi:
        r.errore("MET-KW", "Parole chiave assenti", f"Fino a {lim['parole_chiave_max']} voci.")
    if len(chiavi) > int(lim["parole_chiave_max"]):
        r.errore("MET-KW-NUM", f"{len(chiavi)} parole chiave (massimo {lim['parole_chiave_max']})")
    for k in chiavi:
        if len(k) > int(lim["parola_chiave_caratteri_max"]):
            r.errore("MET-KW-LUNG", f"Voce troppo lunga ({len(k)} car.): «{k}»")
        for v in lim.get("termini_vietati_parole_chiave", []):
            if re.search(rf"(?<!\w){re.escape(v)}(?!\w)", k, re.I):
                r.errore("MET-KW-VIET", f"Termine non ammesso nelle parole chiave: «{v}» in «{k}»")
        for car in lim.get("caratteri_vietati_parole_chiave", []):
            if car in k:
                r.errore("MET-KW-CAR", f"Carattere non ammesso nelle parole chiave (virgolette o HTML): «{car}» in «{k}»")
        if titolo and k.lower() in titolo.lower():
            r.info("MET-KW-TIT", f"La voce «{k}» ripete parole del titolo: spazio poco sfruttato")
    cat = [c for c in K.get("categorie") or [] if str(c).strip()]
    if not cat:
        r.errore("MET-CAT", "Categorie non indicate")
    elif len(cat) > int(lim["categorie_max"]):
        r.errore("MET-CAT-NUM", f"{len(cat)} categorie (massimo {lim['categorie_max']})")
    else:
        r.ok("MET-CAT", f"{len(cat)} categorie indicate", "La scelta definitiva avviene nel selettore KDP.")
    ai = progetto.cfg["contenuti_ai"]
    if any(ai.get(x) == "generato" for x in ("testo", "immagini", "traduzione")):
        r.info("MET-AI", "Contenuti generati con AI da dichiarare in KDP",
               ", ".join(f"{k}: {v}" for k, v in ai.items() if k != "strumenti"))
    if progetto.cfg["diritti"].get("dominio_pubblico"):
        r.avviso("MET-PD", "Opera in pubblico dominio: si applicano requisiti KDP specifici di differenziazione",
                 "Vedi references/conformita.md; senza un contributo originale KDP può rifiutare il titolo.")
    return r, {"descrizione_html": descr, "parole_chiave": chiavi, "categorie": cat}


def _campo(etichetta: str, valore, nota: str = "", obbligatorio: bool = True, autore: bool = False) -> dict:
    vuoto = valore in (None, "", [], {})
    stato = STATO_AUTORE if autore else (STATO_MANCA if (vuoto and obbligatorio) else STATO_OK)
    return {"campo": etichetta, "valore": valore, "stato": stato, "nota": nota}


def scheda(progetto: Progetto, par: ParametriKDP, dati: dict, file_prodotti: dict, prezzi: dict | None = None) -> dict:
    L, K = progetto.libro, progetto.kdp
    serie = L.get("serie") or {}
    ai = progetto.cfg["contenuti_ai"]
    comuni = [
        _campo("Lingua", "Italiano" if progetto.lingua == "it" else progetto.lingua),
        _campo("Titolo del libro", progetto.titolo),
        _campo("Sottotitolo", progetto.sottotitolo, obbligatorio=False),
        _campo("Serie", (f"{serie.get('nome')} — n. {serie.get('numero')}" if serie.get("nome") else ""), obbligatorio=False),
        _campo("Numero di edizione", L.get("edizione"), obbligatorio=False),
        _campo("Autore", progetto.autore),
        _campo("Collaboratori", [f"{c.get('ruolo')}: {c.get('nome','')} {c.get('cognome','')}".strip() for c in L.get("collaboratori") or []], obbligatorio=False),
        _campo("Descrizione (HTML)", dati["descrizione_html"], "Incollare nell'editor della descrizione KDP."),
        _campo("Diritti di pubblicazione", "Sono il titolare del copyright" if not progetto.cfg["diritti"].get("dominio_pubblico") else "Opera di pubblico dominio",
               "Selezione da confermare da parte dell'autore.", autore=True),
        _campo("Contenuti per adulti", "Sì" if progetto.cfg["pubblico"].get("contenuti_per_adulti") else "No",
               "Dichiarazione dell'autore.", autore=True),
        _campo("Fascia d'età (solo ragazzi)", (f"{progetto.cfg['pubblico'].get('eta_min')}–{progetto.cfg['pubblico'].get('eta_max')}" if progetto.cfg["pubblico"].get("eta_min") else ""), obbligatorio=False),
        _campo("Marketplace principale", K.get("marketplace_principale")),
        _campo("Categorie", dati["categorie"], "Da selezionare nel selettore di categorie KDP; la denominazione può differire."),
        _campo("Parole chiave (7 caselle)", dati["parole_chiave"]),
        _campo("Contenuti generati con AI", {k: v for k, v in ai.items()}, "Dichiarazione resa dall'autore: KDP la richiede in fase di pubblicazione.", autore=True),
    ]
    formati = {}
    if progetto.formato_attivo("ebook"):
        e = K["ebook"]
        formati["ebook"] = {
            "dettagli": comuni + [_campo("Data di uscita / preordine", K.get("data_uscita"), obbligatorio=False)],
            "contenuto": [
                _campo("Gestione dei diritti digitali (DRM)", "Sì" if e.get("drm") else "No", "Scelta non modificabile dopo la pubblicazione.", autore=True),
                _campo("Manoscritto", file_prodotti.get("epub")),
                _campo("Copertina", file_prodotti.get("copertina_ebook")),
                _campo("ISBN ebook", (K.get("isbn") or {}).get("ebook", ""), "Facoltativo (KDP assegna un ASIN); in Italia l'ebook senza ISBN sconta IVA al 22% anziché al 4%. Non riusare l'ISBN del cartaceo.", obbligatorio=False),
            ],
            "prezzi": [
                _campo("KDP Select (esclusiva digitale)", e.get("kdp_select"), "Iscrizione con esclusiva: decisione dell'autore.", autore=True),
                _campo("Territori", "Tutti i territori (diritti mondiali)" if K.get("territori") == "mondiali" else K.get("territori"),
                       "Scelta dell'autore sui diritti posseduti.", autore=True),
                _campo("Piano royalty", f"{e.get('piano_royalty')}%"),
                _campo("Prezzo di listino amazon.it (IVA inclusa)", e.get("prezzo_eur_iva_inclusa")),
            ],
        }
    for f in ("flessibile", "rigida"):
        if not progetto.formato_attivo(f):
            continue
        k = K[f]
        isbn = (K.get("isbn") or {}).get(f, "")
        formati[f] = {
            "dettagli": comuni,
            "contenuto": [
                _campo("ISBN", isbn or "ISBN gratuito KDP (da richiedere in questa pagina)",
                       "Se si usa l'ISBN gratuito, riportarlo poi in libro.yaml e rigenerare il colophon.", autore=not isbn),
                _campo("Data di pubblicazione", "", "Solo per ristampe di opere già pubblicate.", obbligatorio=False),
                _campo("Inchiostro e carta", f"{k.get('inchiostro')} / {k.get('carta')}"),
                _campo("Formato (rifilo)", f"{k.get('formato')} pollici"),
                _campo("Abbondanza (bleed)", "Sì" if k.get("bleed") else "No"),
                _campo("Finitura della copertina", k.get("finitura")),
                _campo("Interno (PDF)", file_prodotti.get(f"interno_{f}")),
                _campo("Copertina (PDF)", None if "PROVVISORIA" in str(file_prodotti.get(f"copertina_{f}", "")) else file_prodotti.get(f"copertina_{f}"),
                       "Scegliere «Carica una copertina già pronta»." + (" La copertina generata è PROVVISORIA: servono i valori del calcolatore KDP."
                       if "PROVVISORIA" in str(file_prodotti.get(f"copertina_{f}", "")) else "")),
                _campo("Sicurezza dei prodotti (GPSR, UE)", "Nessun dato richiesto all'autore secondo fonti di settore",
                       "Punto controverso (chi sia il «fabbricante»): vedi references/conformita.md §8. Verificare se KDP chiede dati.",
                       autore=True),
                _campo("Anteprima del libro", "", "Controllare nel previewer KDP ogni pagina prima di approvare.", autore=True),
            ],
            "prezzi": [
                _campo("Territori", "Tutti i territori (diritti mondiali)" if K.get("territori") == "mondiali" else K.get("territori"),
                       "Scelta dell'autore sui diritti posseduti.", autore=True),
                _campo("Marketplace principale", K.get("marketplace_principale")),
                _campo("Prezzo di listino amazon.it (IVA esclusa: Amazon aggiunge l'IVA)", k.get("prezzo_eur_iva_esclusa")),
                _campo("Distribuzione espansa", "Sì" if k.get("distribuzione_espansa") else "No", obbligatorio=False) if f == "flessibile" else _campo("Distribuzione espansa", "non disponibile per la rigida", obbligatorio=False),
                _campo("Copia di prova", "", "Ordinabile dopo il salvataggio della bozza: acquisto a cura dell'autore.", obbligatorio=False, autore=True),
            ],
        }
    riservate = par["procedura"]["azioni_riservate_autore"]
    return {"libro": progetto.titolo, "autore": progetto.autore, "parametri_verificati_il": str(par.data_verifica),
            "formati": formati, "azioni_riservate_autore": riservate, "prezzi": prezzi or {}}


_NOMI = {"ebook": "Ebook Kindle", "flessibile": "Copertina flessibile", "rigida": "Copertina rigida"}
_PAGINE = {"dettagli": "1. Dettagli", "contenuto": "2. Contenuto", "prezzi": "3. Diritti e prezzi"}


def _fmt(v) -> str:
    if v is None or v == "":
        return "—"
    if isinstance(v, list):
        return "<br>".join(f"{i+1}. {x}" for i, x in enumerate(v)) if v else "—"
    if isinstance(v, dict):
        return "; ".join(f"{k}: {x}" for k, x in v.items() if x not in ("", None))
    if isinstance(v, bool):
        return "Sì" if v else "No"
    s = str(v)
    return s if len(s) < 600 else s[:600] + "… (testo completo in descrizione.html)"


def scheda_markdown(sk: dict) -> str:
    righe = [f"# Scheda di caricamento KDP — {sk['libro']}", "",
             f"Autore: {sk['autore']}. Parametri KDP verificati il {sk['parametri_verificati_il']}. "
             "Ordine dei campi: quello delle tre pagine di configurazione di KDP. "
             "Stato «DA COMPLETARE» indica un dato mancante; «decisione dell'autore» indica una scelta "
             "o dichiarazione che la skill non può compiere al posto dell'autore.", ""]
    for f, pagine in sk["formati"].items():
        righe += [f"## {_NOMI.get(f, f)}", ""]
        for chiave, campi in pagine.items():
            righe += [f"### {_PAGINE[chiave]}", "", "| Campo | Valore | Stato | Nota |", "|---|---|---|---|"]
            for c in campi:
                val = _fmt(c["valore"]).replace("|", "\\|").replace("\n", " ")
                righe.append(f"| {c['campo']} | {val} | {c['stato']} | {c['nota']} |")
            righe.append("")
    if sk.get("prezzi"):
        righe += ["## Royalty stimate", "", sk["prezzi"].get("markdown", ""), ""]
    righe += ["## Azioni riservate all'autore", ""] + [f"- {a}" for a in sk["azioni_riservate_autore"]] + [""]
    return "\n".join(righe)


def genera(progetto: Progetto, par: ParametriKDP, file_prodotti: dict, prezzi: dict | None = None) -> Rapporto:
    r, dati = valida(progetto, par)
    out = progetto.cartella_uscita("metadati")
    if dati["descrizione_html"]:
        scrivi_testo(out / "descrizione.html", dati["descrizione_html"] + "\n")
    sk = scheda(progetto, par, dati, file_prodotti, prezzi)
    salva_json(out / "scheda-kdp.json", sk)
    scrivi_testo(out / "scheda-kdp.md", scheda_markdown(sk))
    mancanti = sum(1 for f in sk["formati"].values() for p in f.values() for c in p if c["stato"] == STATO_MANCA)
    if mancanti:
        r.avviso("MET-SCHEDA", f"Scheda generata con {mancanti} campi da completare", "uscita/metadati/scheda-kdp.md")
    else:
        r.ok("MET-SCHEDA", "Scheda di caricamento completa", "uscita/metadati/scheda-kdp.md")
    return r
