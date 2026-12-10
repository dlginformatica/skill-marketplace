#!/usr/bin/env python3
"""controlla_upstream.py — Fase F2 (interrogazione e confronto) di `sorveglianza-upstream`.

Dato il file di stato `UPSTREAM-STATE.json`, per ogni upstream sorvegliato:

  1. recupera il manifesto (raw) e ne legge il campo versione;
  2. ricostruisce la struttura delle skill a monte con una cascata:
     albero Git API -> sonde raw sui path noti -> nessuna struttura;
  3. verifica lo stato di ogni patch locale con una sonda (regex su un file raw);
  4. emette UN verdetto fra quattro (Fase F3), mai per default:

     ALLINEATO             versione uguale, struttura uguale
     AGGIORNAMENTO         versione a monte diversa da quella di derivazione
     STRUTTURA_CAMBIATA    skill aggiunte o rimosse a monte (decisione umana)
     NON_VERIFICABILE      rete o manifesto non leggibili: NON e' "allineato"

Codici di uscita (verdetto piu' severo fra gli upstream esaminati):

     0   ALLINEATO
    30   NON_VERIFICABILE
    10   AGGIORNAMENTO
    20   STRUTTURA_CAMBIATA
     2   errore d'uso (registro assente, illeggibile, filtro senza riscontro)

La severita' cresce nell'ordine ALLINEATO < NON_VERIFICABILE < AGGIORNAMENTO <
STRUTTURA_CAMBIATA: un upstream non verificabile non maschera un aggiornamento
gia' accertato altrove, ma compare sempre nel dettaglio per upstream.

Solo libreria standard. Nessuna scrittura su disco: il file di stato non viene
mai modificato da questo script — lo aggiorna la Fase F5, e solo dopo conferma
umana. Questo script non installa e non consegna nulla: legge e riferisce.

Uso:
    python3 controlla_upstream.py --registro /percorso/UPSTREAM-STATE.json
    python3 controlla_upstream.py --registro ... --upstream beccaria --json
    python3 controlla_upstream.py --selftest        # offline, nessuna rete

Progetto skill GG — v1.1 (2026-12-07): metodi pypi, npm e git-head.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

VERDETTI = ("ALLINEATO", "NON_VERIFICABILE", "AGGIORNAMENTO", "STRUTTURA_CAMBIATA")
SEVERITA = {"ALLINEATO": 0, "NON_VERIFICABILE": 1, "AGGIORNAMENTO": 2, "STRUTTURA_CAMBIATA": 3}
USCITA = {"ALLINEATO": 0, "NON_VERIFICABILE": 30, "AGGIORNAMENTO": 10, "STRUTTURA_CAMBIATA": 20}
ETICHETTA = {
    "ALLINEATO": "ALLINEATO",
    "AGGIORNAMENTO": "AGGIORNAMENTO DISPONIBILE",
    "STRUTTURA_CAMBIATA": "STRUTTURA CAMBIATA",
    "NON_VERIFICABILE": "NON VERIFICABILE",
}
UA = "sorveglianza-upstream/1.1 (skill locale; solo lettura)"


# --------------------------------------------------------------------------
# Rete — punto di iniezione unico, cosi' il selftest gira senza toccare la rete
# --------------------------------------------------------------------------

def scarica(url: str, timeout: int = 30) -> tuple[int, str | None, str | None]:
    """Ritorna (codice_http, testo, errore). Non solleva mai per errori di rete.

    Il selftest sostituisce questa funzione con una tabella di risposte finte:
    e' l'unico punto in cui lo script tocca la rete, di proposito.
    """
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.getcode(), r.read().decode("utf-8", errors="replace"), None
    except urllib.error.HTTPError as e:
        corpo = ""
        try:
            corpo = e.read().decode("utf-8", errors="replace")[:400]
        except Exception:
            pass
        return e.code, corpo or None, f"HTTP {e.code} su {url}"
    except Exception as e:  # URLError, socket.timeout, SSL, DNS...
        return 0, None, f"{type(e).__name__}: {e} ({url})"


def ls_remote(repo_url: str, ramo: str, timeout: int = 30) -> tuple[str | None, str | None]:
    """Ritorna (sha_del_ramo, errore) con `git ls-remote`, senza clonare.

    Secondo punto di iniezione del selftest. Gli argomenti passano come lista
    (nessuna shell); sono ammessi solo indirizzi https.
    """
    if not str(repo_url).startswith("https://"):
        return None, f"repo_url non https: {repo_url}"
    git = shutil.which("git")
    if not git:
        return None, "git non disponibile"
    try:
        r = subprocess.run([git, "ls-remote", "--", repo_url, f"refs/heads/{ramo}"],
                           capture_output=True, text=True, timeout=timeout)
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"
    if r.returncode != 0 or not r.stdout.strip():
        return None, (r.stderr.strip().splitlines() or [f"git ls-remote codice {r.returncode}"])[-1]
    return r.stdout.split()[0], None


def versione_da_metodo(up: dict, timeout: int) -> tuple[str | None, str | None]:
    """Metodi senza manifesto JSON nel repository (dal 1.1.0).

    metodo = "pypi"     -> campo `pacchetto`; versione = info.version su pypi.org
    metodo = "npm"      -> campo `pacchetto`; versione = dist-tags.latest su npm
    metodo = "git-head" -> campi `repo_url`, `branch`; versione = commit del ramo
    Ritorna (versione, errore).
    """
    metodo = up.get("metodo")
    if metodo in ("pypi", "npm"):
        pac = up.get("pacchetto")
        if not pac:
            return None, f"metodo {metodo} senza campo 'pacchetto'"
        q = urllib.parse.quote(str(pac), safe="@")
        url = (f"https://pypi.org/pypi/{q}/json" if metodo == "pypi"
               else f"https://registry.npmjs.org/{q.replace('@', '%40', 1) if q.startswith('@') else q}")
        codice, testo, errore = scarica(url, timeout)
        if codice != 200 or not testo:
            return None, f"registro {metodo} non raggiungibile: {errore or 'HTTP ' + str(codice)}"
        try:
            dati = json.loads(testo)
            v = dati["info"]["version"] if metodo == "pypi" else dati["dist-tags"]["latest"]
        except Exception as e:
            return None, f"risposta {metodo} non interpretabile: {e}"
        return (str(v).strip() or None), None
    if metodo == "git-head":
        sha, errore = ls_remote(up.get("repo_url", ""), up.get("branch", "main"), timeout)
        return sha, errore
    return None, f"metodo sconosciuto: {metodo}"


# --------------------------------------------------------------------------
# Lettura del registro
# --------------------------------------------------------------------------

def carica_registro(percorso: str) -> dict:
    with open(percorso, "r", encoding="utf-8") as fh:
        dati = json.load(fh)
    if not isinstance(dati, dict) or not isinstance(dati.get("upstream"), list):
        raise ValueError("registro senza array 'upstream' al primo livello")
    return dati


def valore_annidato(dati: dict, percorso_campo: str):
    """Legge 'version' oppure 'metadata.upstream_version' da un dict JSON."""
    cur = dati
    for pezzo in percorso_campo.split("."):
        if not isinstance(cur, dict) or pezzo not in cur:
            return None
        cur = cur[pezzo]
    return cur


# --------------------------------------------------------------------------
# Struttura a monte: cascata albero -> sonde raw
# --------------------------------------------------------------------------

def skill_da_albero(testo: str, prefisso: str) -> list[str] | None:
    """Estrae i nomi delle skill dai path dell'albero Git API.

    Riconosce le voci `<prefisso><nome>/SKILL.md`. Ritorna None se la risposta
    non e' un albero valido o e' troncata (una lista troncata non e' una prova
    di struttura: meglio dichiararlo che dedurre una rimozione inesistente).
    """
    try:
        dati = json.loads(testo)
    except Exception:
        return None
    voci = dati.get("tree")
    if not isinstance(voci, list):
        return None
    if dati.get("truncated") is True:
        return None
    trovate = set()
    for v in voci:
        p = v.get("path", "") if isinstance(v, dict) else ""
        if p.startswith(prefisso) and p.endswith("/SKILL.md"):
            resto = p[len(prefisso):-len("/SKILL.md")]
            if resto and "/" not in resto:
                trovate.add(resto)
    return sorted(trovate)


def rileva_struttura(up: dict, timeout: int, avvertenze: list[str]) -> dict:
    """Cascata: albero API -> sonde raw sui path noti -> nessuna struttura."""
    attese = list(up.get("skill_attese") or [])
    prefisso = up.get("prefisso_skill_upstream", "")
    esito = {"fonte": None, "copertura": "nessuna", "trovate": None,
             "mancanti": [], "aggiunte": []}

    url_albero = up.get("albero_api_url")
    if url_albero:
        codice, testo, errore = scarica(url_albero, timeout)
        if codice == 200 and testo:
            trovate = skill_da_albero(testo, prefisso)
            if trovate is not None:
                esito.update(fonte="albero", copertura="completa", trovate=trovate,
                             mancanti=[s for s in attese if s not in trovate],
                             aggiunte=[s for s in trovate if s not in attese])
                return esito
            avvertenze.append("albero ricevuto ma non interpretabile o troncato: "
                              "passo alle sonde raw")
        else:
            avvertenze.append(f"albero non disponibile ({errore or 'HTTP ' + str(codice)}): "
                              "passo alle sonde raw")

    modello = up.get("url_skill_raw")
    if modello and attese:
        trovate, incerte = [], []
        for nome in attese:
            codice, _testo, _err = scarica(modello.replace("{skill}", nome), timeout)
            if codice == 200:
                trovate.append(nome)
            elif codice == 404:
                pass  # assente a monte: rimozione accertata
            else:
                incerte.append(nome)
        if incerte:
            avvertenze.append("sonde raw inconcludenti per: " + ", ".join(incerte))
            return esito  # struttura non accertabile: resta "nessuna"
        esito.update(fonte="sonde-raw", copertura="parziale", trovate=sorted(trovate),
                     mancanti=[s for s in attese if s not in trovate], aggiunte=[])
        avvertenze.append("struttura verificata solo per sonde sui path noti: le "
                          "skill EVENTUALMENTE AGGIUNTE a monte non sono rilevabili "
                          "per questa via")
        return esito

    avvertenze.append("nessuna via disponibile per verificare la struttura")
    return esito


# --------------------------------------------------------------------------
# Patch locali
# --------------------------------------------------------------------------

def controlla_patch(up: dict, timeout: int) -> list[dict]:
    """Per ogni patch locale con sonda, dice se il marcatore e' ancora a monte.

    `presente_significa: da_riapplicare` (il caso normale): se la regex compare
    ancora nel file a monte, il difetto non e' stato corretto e la patch va
    riapplicata; se non compare piu', la patch e' stata assorbita a monte e va
    ritirata dalla ricetta. Il giudizio finale resta umano: qui si misura.
    """
    esiti = []
    cache: dict[str, tuple[int, str | None]] = {}
    for patch in up.get("patch_locali") or []:
        voce = {"id": patch.get("id"), "descrizione": patch.get("descrizione"),
                "stato_dichiarato": patch.get("stato"), "esito": "NON_VERIFICABILE",
                "nota": ""}
        sonda = patch.get("sonda")
        if not isinstance(sonda, dict) or not sonda.get("url"):
            voce["nota"] = "nessuna sonda automatica: verifica manuale in Fase 3"
            esiti.append(voce)
            continue
        url = sonda["url"]
        if url not in cache:
            codice, testo, _err = scarica(url, timeout)
            cache[url] = (codice, testo)
        codice, testo = cache[url]
        if codice != 200 or testo is None:
            voce["nota"] = f"file sonda non recuperato (HTTP {codice})"
            esiti.append(voce)
            continue
        try:
            presente = re.search(sonda.get("regex", ""), testo) is not None
        except re.error as e:
            voce["nota"] = f"regex della sonda non valida: {e}"
            esiti.append(voce)
            continue
        significato = sonda.get("presente_significa", "da_riapplicare")
        if significato == "da_riapplicare":
            voce["esito"] = "DA_RIAPPLICARE" if presente else "ASSORBITA_A_MONTE"
        else:
            voce["esito"] = "ASSORBITA_A_MONTE" if presente else "DA_RIAPPLICARE"
        voce["nota"] = ("marcatore ancora presente a monte" if presente
                        else "marcatore non piu' presente a monte")
        voce["occorrenze"] = len(re.findall(sonda.get("regex", ""), testo)) if presente else 0
        esiti.append(voce)
    return esiti


# --------------------------------------------------------------------------
# Verdetto
# --------------------------------------------------------------------------

def esamina(up: dict, timeout: int) -> dict:
    avvertenze: list[str] = []
    ris = {
        "id": up.get("id"),
        "verdetto": "NON_VERIFICABILE",
        "versione_upstream": None,
        "versione_di_derivazione": up.get("versione_upstream_di_derivazione"),
        "versione_derivata_installata": up.get("versione_derivata_installata"),
        "ultimo_controllo_registrato": up.get("ultimo_controllo"),
        "struttura": None,
        "patch_locali": [],
        "avvertenze": avvertenze,
        "motivo": None,
    }

    if up.get("metodo") in ("pypi", "npm", "git-head"):
        versione, errore = versione_da_metodo(up, timeout)
        if not versione:
            ris["motivo"] = errore or "versione non ricavata"
            return ris
        ris["versione_upstream"] = versione
        derivazione = ris["versione_di_derivazione"]
        if not derivazione:
            ris["motivo"] = "il registro non dichiara la versione di derivazione: confronto impossibile"
            return ris
        if up["metodo"] == "git-head":
            uguale = versione.startswith(str(derivazione)) or str(derivazione).startswith(versione)
        else:
            uguale = versione == derivazione
        ris["verdetto"] = "ALLINEATO" if uguale else "AGGIORNAMENTO"
        ris["motivo"] = (f"{up['metodo']}: upstream {versione} "
                         f"{'=' if uguale else '!='} versione di derivazione {derivazione}")
        avvertenze.append(f"metodo {up['metodo']}: struttura e patch locali non controllate")
        return ris

    url_manifesto = up.get("manifesto_url")
    if not url_manifesto:
        ris["motivo"] = "registro senza manifesto_url"
        return ris

    codice, testo, errore = scarica(url_manifesto, timeout)
    if codice != 200 or not testo:
        ris["motivo"] = f"manifesto non recuperato: {errore or 'HTTP ' + str(codice)}"
        return ris
    try:
        manifesto = json.loads(testo)
    except Exception as e:
        ris["motivo"] = f"manifesto non e' JSON valido: {e}"
        return ris
    campo = up.get("manifesto_campo_versione", "version")
    versione = valore_annidato(manifesto, campo)
    if not isinstance(versione, str) or not versione.strip():
        ris["motivo"] = f"campo versione '{campo}' assente o non testuale nel manifesto"
        return ris
    ris["versione_upstream"] = versione.strip()

    ris["struttura"] = rileva_struttura(up, timeout, avvertenze)
    ris["patch_locali"] = controlla_patch(up, timeout)

    st = ris["struttura"]
    if st["mancanti"] or st["aggiunte"]:
        ris["verdetto"] = "STRUTTURA_CAMBIATA"
        pezzi = []
        if st["aggiunte"]:
            pezzi.append("aggiunte a monte: " + ", ".join(st["aggiunte"]))
        if st["mancanti"]:
            pezzi.append("non piu' presenti a monte: " + ", ".join(st["mancanti"]))
        ris["motivo"] = "; ".join(pezzi) + " — serve una decisione umana: la ricetta di conversione va estesa"
        return ris

    derivazione = ris["versione_di_derivazione"]
    if not derivazione:
        ris["verdetto"] = "NON_VERIFICABILE"
        ris["motivo"] = ("il registro non dichiara da quale versione upstream deriva "
                         "l'installato: confronto impossibile")
        return ris
    if ris["versione_upstream"] == derivazione:
        ris["verdetto"] = "ALLINEATO"
        ris["motivo"] = f"upstream {versione} = versione di derivazione {derivazione}"
    else:
        ris["verdetto"] = "AGGIORNAMENTO"
        ris["motivo"] = f"upstream {versione} != versione di derivazione {derivazione}"
    return ris


def sorvegliati(registro: dict, filtro: str | None) -> list[dict]:
    fuori = {"candidato", "sospeso", "archiviato"}
    voci = []
    for up in registro["upstream"]:
        if filtro:
            if up.get("id") == filtro:
                voci.append(up)
        elif str(up.get("stato_sorveglianza", "sorvegliato")).lower() not in fuori:
            voci.append(up)
    return voci


# --------------------------------------------------------------------------
# Resa testuale
# --------------------------------------------------------------------------

def stampa_testo(rapporto: dict) -> str:
    r = []
    r.append(f"== Controllo upstream — {rapporto['data_controllo'] or 'data non dichiarata'}")
    for e in rapporto["esiti"]:
        r.append("")
        r.append(f"-- {e['id']}: {ETICHETTA[e['verdetto']]}")
        r.append(f"   versione a monte ......... {e['versione_upstream'] or 'n/d'}")
        r.append(f"   derivato da .............. {e['versione_di_derivazione'] or 'n/d'}")
        r.append(f"   installato (dichiarato) .. {e['versione_derivata_installata'] or 'n/d'}")
        r.append(f"   ultimo controllo ......... {e['ultimo_controllo_registrato'] or 'mai'}")
        if e["motivo"]:
            r.append(f"   motivo ................... {e['motivo']}")
        st = e.get("struttura")
        if st:
            r.append(f"   struttura ................ fonte={st['fonte'] or 'nessuna'} "
                     f"copertura={st['copertura']} "
                     f"skill viste={len(st['trovate'] or [])}")
        for p in e.get("patch_locali") or []:
            occ = p.get("occorrenze")
            coda = f" ({occ} occorrenze)" if occ else ""
            r.append(f"   patch {p['id']}: {p['esito']}{coda} — {p['nota']}")
        for a in e.get("avvertenze") or []:
            r.append(f"   ! {a}")
    r.append("")
    r.append(f"== Verdetto complessivo: {ETICHETTA[rapporto['verdetto_complessivo']]} "
             f"(uscita {rapporto['codice_uscita']})")
    r.append("Questo script non installa e non modifica nulla: legge, confronta e "
             "riferisce. Rapporto di differenza e ricostruzione sono le Fasi F4 e F5.")
    return "\n".join(r)


def costruisci_rapporto(registro: dict, voci: list[dict], timeout: int) -> dict:
    esiti = [esamina(up, timeout) for up in voci]
    peggiore = max((e["verdetto"] for e in esiti), key=lambda v: SEVERITA[v]) if esiti else "NON_VERIFICABILE"
    return {
        "schema": "controllo-upstream/1",
        "data_controllo": registro.get("aggiornato"),
        "esiti": esiti,
        "verdetto_complessivo": peggiore,
        "codice_uscita": USCITA[peggiore],
    }


# --------------------------------------------------------------------------
# Selftest offline
# --------------------------------------------------------------------------

MANIFESTO_421 = json.dumps({"name": "beccaria", "version": "4.2.1"})
MANIFESTO_430 = json.dumps({"name": "beccaria", "version": "4.3.0"})
MANIFESTO_SENZA_VERSIONE = json.dumps({"name": "beccaria"})


def _albero(nomi, troncato=False):
    return json.dumps({
        "truncated": troncato,
        "tree": [{"path": "beccaria/.claude-plugin/plugin.json"}] +
                [{"path": f"beccaria/skills/{n}/SKILL.md"} for n in nomi],
    })


def _registro_finto(patch_sonda=True):
    return {
        "aggiornato": "2026-08-06",
        "upstream": [{
            "id": "beccaria",
            "stato_sorveglianza": "sorvegliato",
            "manifesto_url": "M",
            "manifesto_campo_versione": "version",
            "albero_api_url": "T",
            "prefisso_skill_upstream": "beccaria/skills/",
            "url_skill_raw": "R/{skill}/SKILL.md",
            "skill_attese": ["catalogo", "verifica-fonti"],
            "versione_upstream_di_derivazione": "4.2.1",
            "versione_derivata_installata": "4.2.1-dlg.1",
            "ultimo_controllo": "2026-08-06",
            "patch_locali": ([{
                "id": "chrome-tool-names", "descrizione": "nomi tool Chrome MCP",
                "stato": "attiva",
                "sonda": {"url": "R/verifica-fonti/SKILL.md",
                          "regex": r"mcp__Claude_in_Chrome__",
                          "presente_significa": "da_riapplicare"},
            }] if patch_sonda else []),
        }],
    }


def selftest() -> int:
    globale = globals()
    originale = globale["scarica"]
    esiti = []

    def prova(nome, tabella, registro, atteso_verdetto, controllo=None):
        def finta(url, timeout=30):
            if url in tabella:
                v = tabella[url]
                return v if isinstance(v, tuple) else (200, v, None)
            return (404, None, f"finto 404 su {url}")
        globale["scarica"] = finta
        try:
            rap = costruisci_rapporto(registro, sorvegliati(registro, None), 1)
        finally:
            globale["scarica"] = originale
        e = rap["esiti"][0]
        ok = e["verdetto"] == atteso_verdetto
        dettaglio = f"verdetto={e['verdetto']} atteso={atteso_verdetto}"
        if ok and controllo:
            ok2, msg = controllo(e, rap)
            ok = ok and ok2
            dettaglio += f" | {msg}"
        esiti.append((nome, ok, dettaglio))

    due = ["catalogo", "verifica-fonti"]
    raw_ok = {"R/catalogo/SKILL.md": "x", "R/verifica-fonti/SKILL.md": "mcp__Claude_in_Chrome__navigate"}

    prova("1 allineato", {"M": MANIFESTO_421, "T": _albero(due), **raw_ok},
          _registro_finto(), "ALLINEATO")

    prova("2 aggiornamento 4.2.1 -> 4.3.0", {"M": MANIFESTO_430, "T": _albero(due), **raw_ok},
          _registro_finto(), "AGGIORNAMENTO",
          lambda e, r: (e["versione_upstream"] == "4.3.0" and r["codice_uscita"] == 10,
                        f"uscita={r['codice_uscita']}"))

    prova("3 struttura: skill aggiunta a monte",
          {"M": MANIFESTO_430, "T": _albero(due + ["nuova-skill"]), **raw_ok},
          _registro_finto(), "STRUTTURA_CAMBIATA",
          lambda e, r: (e["struttura"]["aggiunte"] == ["nuova-skill"] and r["codice_uscita"] == 20,
                        f"aggiunte={e['struttura']['aggiunte']}"))

    prova("4 struttura: skill rimossa, vista dalle sonde raw",
          {"M": MANIFESTO_421, "T": (403, None, "finto 403"),
           "R/verifica-fonti/SKILL.md": "mcp__Claude_in_Chrome__navigate"},
          _registro_finto(), "STRUTTURA_CAMBIATA",
          lambda e, r: (e["struttura"]["mancanti"] == ["catalogo"]
                        and e["struttura"]["fonte"] == "sonde-raw",
                        f"mancanti={e['struttura']['mancanti']}"))

    prova("5 manifesto irraggiungibile -> NON VERIFICABILE",
          {"T": _albero(due), **raw_ok}, _registro_finto(), "NON_VERIFICABILE",
          lambda e, r: (r["codice_uscita"] == 30 and e["versione_upstream"] is None,
                        f"uscita={r['codice_uscita']}"))

    prova("6 manifesto senza campo versione -> NON VERIFICABILE",
          {"M": MANIFESTO_SENZA_VERSIONE, "T": _albero(due), **raw_ok},
          _registro_finto(), "NON_VERIFICABILE",
          lambda e, r: ("campo versione" in (e["motivo"] or ""), "motivo dichiarato"))

    prova("7 patch ancora da riapplicare",
          {"M": MANIFESTO_430, "T": _albero(due), **raw_ok},
          _registro_finto(), "AGGIORNAMENTO",
          lambda e, r: (e["patch_locali"][0]["esito"] == "DA_RIAPPLICARE"
                        and e["patch_locali"][0]["occorrenze"] == 1,
                        f"patch={e['patch_locali'][0]['esito']}"))

    prova("8 patch assorbita a monte",
          {"M": MANIFESTO_430, "T": _albero(due),
           "R/catalogo/SKILL.md": "x",
           "R/verifica-fonti/SKILL.md": "mcp__claude-in-chrome__navigate"},
          _registro_finto(), "AGGIORNAMENTO",
          lambda e, r: (e["patch_locali"][0]["esito"] == "ASSORBITA_A_MONTE",
                        f"patch={e['patch_locali'][0]['esito']}"))

    prova("9 albero 403 -> sonde raw, copertura parziale dichiarata",
          {"M": MANIFESTO_430, "T": (403, None, "finto 403"), **raw_ok},
          _registro_finto(), "AGGIORNAMENTO",
          lambda e, r: (e["struttura"]["fonte"] == "sonde-raw"
                        and e["struttura"]["copertura"] == "parziale"
                        and any("AGGIUNTE" in a for a in e["avvertenze"]),
                        "avvertenza sulle aggiunte presente"))

    prova("10 albero troncato -> non lo si prende per buono",
          {"M": MANIFESTO_421, "T": _albero(due, troncato=True), **raw_ok},
          _registro_finto(), "ALLINEATO",
          lambda e, r: (e["struttura"]["fonte"] == "sonde-raw", "ricaduta su sonde raw"))

    prova("11 registro senza versione di derivazione -> NON VERIFICABILE",
          {"M": MANIFESTO_430, "T": _albero(due), **raw_ok},
          {"aggiornato": "x", "upstream": [dict(_registro_finto()["upstream"][0],
                                                versione_upstream_di_derivazione=None)]},
          "NON_VERIFICABILE")

    prova("12 nessuna sonda -> patch da verificare a mano",
          {"M": MANIFESTO_421, "T": _albero(due), **raw_ok},
          {"aggiornato": "x", "upstream": [dict(_registro_finto(patch_sonda=False)["upstream"][0],
                                                patch_locali=[{"id": "p1", "stato": "attiva"}])]},
          "ALLINEATO",
          lambda e, r: (e["patch_locali"][0]["esito"] == "NON_VERIFICABILE",
                        "patch senza sonda dichiarata non verificabile"))

    # 13 — la resa testuale e JSON non deve sollevare su nessun esito
    globale["scarica"] = lambda url, timeout=30: (200, MANIFESTO_430, None) if url == "M" else (404, None, "x")
    try:
        reg = _registro_finto()
        rap = costruisci_rapporto(reg, sorvegliati(reg, None), 1)
        testo = stampa_testo(rap)
        json.dumps(rap, ensure_ascii=False)
        ok = "Verdetto complessivo" in testo and rap["verdetto_complessivo"] in VERDETTI
    finally:
        globale["scarica"] = originale
    esiti.append(("13 resa testo/JSON senza eccezioni", ok, f"verdetto={rap['verdetto_complessivo']}"))

    # 14 — la severita' aggregata non maschera lo struttura-cambiata
    peggiore = max(["ALLINEATO", "NON_VERIFICABILE", "AGGIORNAMENTO", "STRUTTURA_CAMBIATA"],
                   key=lambda v: SEVERITA[v])
    esiti.append(("14 aggregazione severita'", peggiore == "STRUTTURA_CAMBIATA"
                  and USCITA[peggiore] == 20, f"peggiore={peggiore}"))

    # 15-18 — metodi pypi, npm, git-head (dal 1.1.0)
    def prova_metodo(nome, voce, tabella, sha, atteso):
        def finta(url, timeout=30):
            return (200, tabella[url], None) if url in tabella else (404, None, "finto 404")
        globale["scarica"] = finta
        orig_ls = globale["ls_remote"]
        globale["ls_remote"] = lambda u, r, timeout=30: (sha, None if sha else "finto errore")
        try:
            e = esamina(voce, 1)
        finally:
            globale["scarica"] = originale
            globale["ls_remote"] = orig_ls
        esiti.append((nome, e["verdetto"] == atteso, f"verdetto={e['verdetto']} atteso={atteso} | {e['motivo']}"))

    prova_metodo("15 pypi allineato", {"id": "p", "metodo": "pypi", "pacchetto": "pkg", "versione_upstream_di_derivazione": "1.2.3"},
                 {"https://pypi.org/pypi/pkg/json": '{"info": {"version": "1.2.3"}}'}, None, "ALLINEATO")
    prova_metodo("16 npm aggiornamento", {"id": "n", "metodo": "npm", "pacchetto": "pkg", "versione_upstream_di_derivazione": "7.0.0"},
                 {"https://registry.npmjs.org/pkg": '{"dist-tags": {"latest": "7.1.0"}}'}, None, "AGGIORNAMENTO")
    prova_metodo("17 git-head prefisso uguale", {"id": "g", "metodo": "git-head", "repo_url": "https://x", "versione_upstream_di_derivazione": "49b3a72"},
                 {}, "49b3a72469b1e7287d66387004ccfcca90e5968a", "ALLINEATO")
    prova_metodo("18 git-head non raggiungibile", {"id": "g", "metodo": "git-head", "repo_url": "https://x", "versione_upstream_di_derivazione": "49b3a72"},
                 {}, None, "NON_VERIFICABILE")
    esiti.append(("19 ls_remote rifiuta indirizzi non https", ls_remote("file:///etc", "main")[0] is None
                  and "https" in ls_remote("-u x", "main")[1], "ok"))

    print("== selftest offline (nessuna rete)")
    falliti = 0
    for nome, ok, det in esiti:
        print(f"   [{'OK ' if ok else 'KO '}] {nome} — {det}")
        if not ok:
            falliti += 1
    print(f"== {len(esiti) - falliti}/{len(esiti)} superati")
    return 0 if falliti == 0 else 1


# --------------------------------------------------------------------------

def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(
        description="Controlla gli upstream sorvegliati e stampa un verdetto strutturato.")
    ap.add_argument("--registro", help="percorso di UPSTREAM-STATE.json")
    ap.add_argument("--upstream", help="controlla solo l'upstream con questo id")
    ap.add_argument("--json", action="store_true", help="rapporto in JSON invece che in testo")
    ap.add_argument("--timeout", type=int, default=30, help="timeout per richiesta (s)")
    ap.add_argument("--selftest", action="store_true",
                    help="prove offline con risposte finte, nessuna rete")
    a = ap.parse_args(argv)

    if a.selftest:
        return selftest()
    if not a.registro:
        print("errore d'uso: serve --registro PATH (oppure --selftest)", file=sys.stderr)
        return 2
    try:
        registro = carica_registro(a.registro)
    except FileNotFoundError:
        print(f"errore d'uso: registro non trovato: {a.registro}", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"errore d'uso: registro illeggibile ({e})", file=sys.stderr)
        return 2

    voci = sorvegliati(registro, a.upstream)
    if not voci:
        quale = f" con id '{a.upstream}'" if a.upstream else ""
        print(f"errore d'uso: nessun upstream sorvegliato{quale} nel registro", file=sys.stderr)
        return 2

    rapporto = costruisci_rapporto(registro, voci, a.timeout)
    if a.json:
        print(json.dumps(rapporto, ensure_ascii=False, indent=2))
    else:
        print(stampa_testo(rapporto))
    return rapporto["codice_uscita"]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
