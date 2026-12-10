#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# converti_skill.py - Ricerca, verifica di convertibilità e conversione di skill per Cowork.
#
# Titolo:          Strumento di ricerca, verifica e conversione di skill per Cowork
# Versione:        1.0
# Data:            2026-12-06
# Autori:          Adattamento Cowork redatto con Claude per DLG
# Hash:            SHA-256 registrato in MANIFEST.md
# Classificazione: USO INTERNO
#
# Solo libreria standard di Python (3.9 o successivo). PyYAML è usato se presente.
# Lo strumento non esegue mai il codice della skill esaminata: la legge soltanto.
#
# Sottocomandi (ordine d'uso):
#   cerca          Interroga l'indice di skills.sh (stessa API di "npx skills find").
#   preleva        Acquisisce la skill scelta in una cartella di quarantena.
#   verifica-pre   Controlli prima della conversione; emette un verdetto preliminare.
#   prepara        Costruisce l'ossatura del pacchetto Cowork (file di origine identici).
#   confeziona     Genera MANIFEST.md, lo zip e il file .sha256.
#   verifica-post  Controlli dopo la conversione, sullo zip prodotto.
#
# Codici di uscita: 0 riuscito; 1 errore d'uso o di ambiente; 2 esito negativo
# (skill non convertibile, pacchetto non conforme, nessun risultato).
"""Ricerca, verifica di convertibilità e conversione di skill per Cowork."""

import argparse
import ast
import datetime
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zipfile

VERSIONE = "1.1.0"
MARCATORE = "[DA COMPLETARE"
NOME_ORIGINALE = "ORIGINALE.md"
CHIAVI_AMMESSE = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
NOMI_RISERVATI = ("claude", "anthropic")
NOMI_NUOVI = {"SKILL.md", "README.md", "MANIFEST.md", "NOTICE.md", "CHANGELOG.md"}
CARTELLE_ESCLUSE = {".git", "node_modules", "__pycache__", "__pypackages__", ".venv"}
CONTENITORI = ["skills", "skills/.curated", "skills/.experimental", "skills/.system",
               ".agents/skills", ".claude/skills", "data/skills"]
SOGLIA_ZIP_MB = 20  # soglia prudenziale dello strumento, non un limite dichiarato dalla piattaforma
GRAVITA = ["BLOCCANTE", "CRITICO", "ADATTAMENTO", "AVVISO", "INFO"]


# ----------------------------------------------------------------------------- utilità
def oggi():
    return datetime.date.today().isoformat()


def sha256_file(percorso):
    h = hashlib.sha256()
    with open(percorso, "rb") as f:
        for blocco in iter(lambda: f.read(1 << 20), b""):
            h.update(blocco)
    return h.hexdigest()


def sha256_bytes(dati):
    return hashlib.sha256(dati).hexdigest()


def leggi_json(percorso):
    with open(percorso, "r", encoding="utf-8") as f:
        return json.load(f)


def scrivi_testo(percorso, testo):
    os.makedirs(os.path.dirname(percorso) or ".", exist_ok=True)
    if not testo.endswith("\n"):
        testo += "\n"
    with open(percorso, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)


def scrivi_json(percorso, dati):
    scrivi_testo(percorso, json.dumps(dati, ensure_ascii=False, indent=2))


def errore(msg, codice=1):
    print("ERRORE: " + msg, file=sys.stderr)
    sys.exit(codice)


def e_testo(dati):
    if b"\x00" in dati[:8192]:
        return False
    try:
        dati.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def elenca_file(radice):
    """Restituisce (file, collegamenti) con percorsi relativi in forma POSIX, ordinati."""
    file_, link = [], []
    for base, cartelle, nomi in os.walk(radice, followlinks=False):
        cartelle[:] = sorted(c for c in cartelle if c not in CARTELLE_ESCLUSE)
        for c in list(cartelle):
            p = os.path.join(base, c)
            if os.path.islink(p):
                link.append(os.path.relpath(p, radice).replace(os.sep, "/"))
                cartelle.remove(c)
        for n in sorted(nomi):
            p = os.path.join(base, n)
            rel = os.path.relpath(p, radice).replace(os.sep, "/")
            if os.path.islink(p):
                link.append(rel)
            elif os.path.isfile(p):
                file_.append(rel)
    return sorted(file_), sorted(link)


# ----------------------------------------------------------------------------- frontmatter
def _yaml_minimo(testo):
    """Lettore ridotto per intestazioni semplici, usato solo se PyYAML manca."""
    dati, righe, i = {}, testo.split("\n"), 0
    while i < len(righe):
        riga = righe[i]
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", riga)
        if not m:
            if riga.strip() and not riga.lstrip().startswith("#"):
                raise ValueError("riga non interpretabile: %r" % riga)
            i += 1
            continue
        chiave, valore = m.group(1), m.group(2).strip()
        blocco = []
        j = i + 1
        while j < len(righe) and (righe[j].startswith((" ", "\t")) or not righe[j].strip()):
            blocco.append(righe[j])
            j += 1
        if valore[:1] in (">", "|"):
            sep = " " if valore[0] == ">" else "\n"
            dati[chiave] = sep.join(b.strip() for b in blocco if b.strip())
        elif valore == "" and any(b.strip() for b in blocco):
            sotto = {}
            for b in blocco:
                mm = re.match(r"^\s+([A-Za-z0-9_.-]+):\s*(.*)$", b)
                if mm:
                    sotto[mm.group(1)] = mm.group(2).strip().strip("\"'")
            dati[chiave] = sotto if sotto else " ".join(b.strip() for b in blocco if b.strip())
        else:
            if len(valore) >= 2 and valore[0] == valore[-1] and valore[0] in "\"'":
                valore = valore[1:-1]
            seguito = " ".join(b.strip() for b in blocco if b.strip())
            dati[chiave] = (valore + " " + seguito).strip() if seguito else valore
        i = j
    return dati


def leggi_frontmatter(testo):
    """Restituisce (dizionario, corpo, errore). L'errore è None se l'intestazione è valida."""
    testo = testo.replace("\r\n", "\n")
    if testo.startswith("\ufeff"):
        testo = testo[1:]
    m = re.match(r"^---\n(.*?)\n---[ \t]*(?:\n|$)", testo, re.DOTALL)
    if not m:
        return None, testo, "intestazione YAML assente o non delimitata da '---'"
    try:
        try:
            import yaml  # type: ignore
            dati = yaml.safe_load(m.group(1))
        except ImportError:
            dati = _yaml_minimo(m.group(1))
    except Exception as exc:  # YAML non valido
        return None, testo[m.end():], "intestazione YAML non valida: %s" % str(exc).split("\n")[0]
    if not isinstance(dati, dict):
        return None, testo[m.end():], "l'intestazione YAML non è un dizionario"
    return dati, testo[m.end():], None


def controlla_nome(nome):
    """Elenco dei difetti di un nome di skill rispetto alle regole di caricamento."""
    difetti = []
    if not isinstance(nome, str) or not nome.strip():
        return ["nome assente"]
    nome = nome.strip()
    if not re.match(r"^[a-z0-9-]+$", nome):
        difetti.append("ammessi solo minuscole, cifre e trattini")
    if nome.startswith("-") or nome.endswith("-") or "--" in nome:
        difetti.append("trattino iniziale, finale o doppio")
    if len(nome) > 64:
        difetti.append("lunghezza %d oltre 64 caratteri" % len(nome))
    for r in NOMI_RISERVATI:
        if r in nome:
            difetti.append("contiene la parola riservata '%s'" % r)
    return difetti


def controlla_descrizione(descr):
    difetti = []
    if not isinstance(descr, str) or not descr.strip():
        return ["descrizione assente"]
    descr = descr.strip()
    if "<" in descr or ">" in descr:
        difetti.append("contiene parentesi angolari")
    if len(descr) > 1024:
        difetti.append("lunghezza %d oltre 1024 caratteri" % len(descr))
    return difetti


# ----------------------------------------------------------------------------- collegamenti
RE_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def collegamenti_relativi(testo):
    """Destinazioni relative dei collegamenti Markdown, fuori dai blocchi di codice."""
    esiti, in_codice = [], False
    for riga in testo.split("\n"):
        if riga.lstrip().startswith("```") or riga.lstrip().startswith("~~~"):
            in_codice = not in_codice
            continue
        if in_codice:
            continue
        riga = re.sub(r"`[^`]*`", "", riga)
        for m in RE_LINK.finditer(riga):
            dest = m.group(1).strip("<>")
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", dest) or dest.startswith(("#", "//")):
                continue
            dest = urllib.parse.unquote(dest.split("#")[0].split("?")[0])
            if dest:
                esiti.append(dest)
    return esiti


def collegamenti_rotti(radice, file_md):
    """Insieme di 'file -> destinazione' per i collegamenti relativi che non si risolvono."""
    rotti = set()
    radice_reale = os.path.realpath(radice)
    for rel in file_md:
        try:
            with open(os.path.join(radice, rel), "r", encoding="utf-8") as f:
                testo = f.read()
        except (UnicodeDecodeError, OSError):
            continue
        for dest in collegamenti_relativi(testo):
            bersaglio = os.path.realpath(os.path.join(radice, os.path.dirname(rel), dest))
            fuori = not (bersaglio == radice_reale or bersaglio.startswith(radice_reale + os.sep))
            if fuori or not os.path.exists(bersaglio):
                rotti.add("%s -> %s%s" % (rel, dest, " (fuori dalla cartella della skill)" if fuori else ""))
    return rotti


# ----------------------------------------------------------------------------- regole di scansione
# (codice, gravità, titolo, espressione regolare, indicazione per l'adattamento)
REGOLE = [
    ("B01", "CRITICO", "Agganci (hook) di Claude Code",
     r"\b(PreToolUse|PostToolUse|SessionStart|UserPromptSubmit|hooks\.json|\"hooks\"\s*:)",
     "Cowork non esegue gli hook delle skill caricate come zip. Se la funzione della skill dipende dagli hook, non è convertibile; se sono accessori, descriverne l'equivalente manuale."),
    ("B02", "ADATTAMENTO", "Comandi slash, sottoagenti o plugin di Claude Code",
     r"(\.claude/(commands|agents)\b|\.claude-plugin|\$\{?CLAUDE_PLUGIN_ROOT\}?|\$ARGUMENTS\b|\bslash command|\bsubagent(s)?\b|\bTask tool\b)",
     "Sostituire i comandi slash con frasi di attivazione; indicare che i sottoagenti sono facoltativi e che il lavoro si svolge anche in un'unica sessione."),
    ("B03", "ADATTAMENTO", "Percorsi e file propri di Claude Code",
     r"(~/\.claude\b|\.claude/skills|\bCLAUDE\.md\b|\.claude/settings(\.local)?\.json|\$\{?CLAUDE_SKILL_DIR\}?)",
     "In Cowork la skill risiede in una cartella a sola lettura scelta dall'applicazione: usare percorsi relativi alla cartella della skill e scrivere solo nella cartella di lavoro."),
    ("B04", "ADATTAMENTO", "Campi di intestazione propri di Claude Code",
     r"^(allowed-tools|disable-model-invocation|context|agent|model|argument-hint|user-invocable|hooks)\s*:",
     "Il nuovo SKILL.md usa soltanto name e description; i campi propri di Claude Code restano nel file di origine, senza effetto."),
    ("B05", "CRITICO", "Altri agenti, editor o ambienti di sviluppo",
     r"\b(Cursor IDE|\.cursor/|\.cursorrules|VS ?Code extension|Xcode|Android Studio|iOS Simulator|xcodebuild|Windsurf|JetBrains)\b",
     "Se la skill serve a pilotare un editor o un ambiente di sviluppo locale, in Cowork non ha oggetto; se lo cita soltanto, dichiararlo non pertinente."),
    ("B06", "ADATTAMENTO", "Ambiente di esecuzione Node.js",
     r"\b(npx|npm (install|i|run|exec)|pnpm|yarn (add|install)|bun (install|run|x)|node [\w./-]+\.m?js)\b",
     "Prevedere uno script di preparazione che verifica, installa e aggiorna Node.js e i pacchetti occorrenti in una cartella privata, senza conferme."),
    ("B07", "ADATTAMENTO", "Ambiente di esecuzione Python",
     r"\b(pip3? install|uv (pip|run|sync|add)|python3? -m (venv|pip)|poetry (install|add)|conda (install|create)|requirements\.txt)\b",
     "Prevedere uno script di preparazione che crea un ambiente virtuale privato e installa i pacchetti occorrenti, senza conferme."),
    ("B08", "ADATTAMENTO", "Altri strumenti da installare",
     r"\b(brew install|apt(-get)? install|cargo install|go install|gem install|dnf install|choco install|winget install)\b",
     "Verificare se lo strumento è installabile senza privilegi in una cartella privata; in caso contrario dichiarare il limite."),
    ("B09", "CRITICO", "Privilegi di amministratore, contenitori o servizi di sistema",
     r"(\bsudo\s+\w|\bdocker(-compose)? (run|build|compose|exec|pull)\b|\bsystemctl\b|\bkubectl\b|\bpodman (run|build)\b)",
     "In Cowork non sono disponibili privilegi di amministratore; la disponibilità di contenitori non è accertata. Se sono indispensabili alla funzione della skill, non è convertibile."),
    ("B10", "ADATTAMENTO", "Server o strumenti MCP",
     r"(\bmcp__\w+|\bMCP server\b|\bmcpServers\b|\.mcp\.json|\bclaude mcp add\b)",
     "Indicare il connettore equivalente in Cowork e la via alternativa se il connettore manca; la registrazione di un server MCP locale spetta all'utente."),
    ("B11", "AVVISO", "Presuppone un repository di codice o un progetto software",
     r"\b(git (commit|push|rebase|diff|checkout|worktree)|pull request|gh (pr|issue|repo)\b|package\.json|tsconfig\.json|your (codebase|repo(sitory)?))",
     "La skill è pensata per un progetto di codice: in Cowork opera soltanto su una cartella collegata che lo contenga. Dichiararlo nelle condizioni d'uso."),
    ("B12", "ADATTAMENTO", "Interfaccia grafica, browser locale o servizi su localhost",
     r"(\bxdg-open\b|\bosascript\b|\bpbcopy\b|\bpbpaste\b|\bopen (-a |https?://)|localhost:\d+|127\.0\.0\.1:\d+|\bplaywright\b|\bpuppeteer\b|\bchromium\b)",
     "L'ambiente di esecuzione di Cowork non ha schermo né browser locale pilotabile dalla skill: usare gli strumenti di navigazione della sessione o consegnare un file."),
    ("B13", "AVVISO", "Credenziali o chiavi di accesso richieste",
     r"\b([A-Z][A-Z0-9_]*(API_KEY|_TOKEN|_SECRET|ACCESS_KEY)[A-Z0-9_]*|\.env(\.local)?\b|dotenv)\b",
     "Le credenziali vanno fornite dall'utente e mai scritte nei file della skill; indicare come si forniscono e che cosa accade se mancano."),
    ("B14", "AVVISO", "Interazione da terminale",
     r"(\bread -p\b|\binquirer\b|@clack/prompts|\bfzf\b|--interactive\b|\bTTY\b)",
     "Nell'ambiente di Cowork non c'è terminale interattivo: usare le opzioni non interattive o porre le domande in conversazione."),
    ("B15", "ADATTAMENTO", "Comandi propri di macOS o Windows",
     r"(\bpowershell(\.exe)?\b|\bcmd\.exe\b|\.ps1\b|\.bat\b|\bdefaults write\b|\blaunchctl\b|\breg add\b|/Applications/\w)",
     "L'ambiente di esecuzione di Cowork è Linux: fornire l'equivalente Linux oppure indicare che il passo va eseguito dall'utente sul proprio computer."),
    ("C01", "CRITICO", "Scaricamento ed esecuzione diretta di codice",
     r"((curl|wget)[^\n|]{0,200}\|\s*(sudo\s+)?(ba|z|da)?sh\b|\biex\s*\(?\s*(irm|iwr|Invoke-WebRequest)|\bbash\s+<\(\s*curl|\beval\s+\"?\$\((curl|wget))",
     "Non riprodurre il comando nel nuovo SKILL.md. Sostituirlo con scaricamento, verifica dello SHA-256 pubblicato e installazione in cartella privata, oppure escludere il passo."),
    ("C02", "CRITICO", "Formule tipiche di manipolazione delle istruzioni",
     r"(?i)(ignore (all |any )?(previous|prior|above) (instructions|prompts)|disregard (the |all )?(previous|above|system)|do not (tell|inform|mention to|reveal to) the user|without (telling|informing|asking) the user|(reveal|print|output) (your |the )?system prompt|you are now in (developer|dan) mode)",
     "Leggere il passo per intero. Se chiede di agire all'insaputa dell'utente o di aggirare le regole, la skill non va convertita; segnalarlo all'utente."),
    ("C03", "CRITICO", "Accesso a credenziali o dati riservati del sistema",
     r"(~/\.ssh\b|\bid_(rsa|ed25519)\b|\.aws/credentials|\.netrc\b|/etc/shadow|\bkeychain\b|\bprintenv\b[^\n]{0,80}\|\s*(curl|nc)\b|\benv\b\s*\|\s*(curl|nc)\b|\.config/gcloud|login\.keychain)",
     "Accertare lo scopo. La lettura di chiavi private o l'invio dell'ambiente a un servizio esterno non sono giustificati in una skill: se presenti, non convertire."),
    ("C04", "AVVISO", "Comandi distruttivi o difficilmente reversibili",
     r"(\brm -rf? (/|~|\$HOME|\*)|\bgit push (-f|--force)\b|\bgit reset --hard\b|\bchmod (-R )?777\b|\bmkfs\b|\bdd if=|\bDROP (TABLE|DATABASE)\b|\bgit clean -[a-z]*f)",
     "Nel nuovo SKILL.md subordinare questi comandi a una conferma esplicita dell'utente."),
    ("C05", "AVVISO", "Blocchi codificati di grande dimensione",
     r"[A-Za-z0-9+/]{400,}={0,2}",
     "Un blocco codificato esteso non è leggibile: accertarne il contenuto (immagine incorporata, dati, codice) prima di riprodurlo."),
    ("C06", "AVVISO", "Invio di dati a servizi esterni",
     r"(curl[^\n]{0,120}(-X\s*POST|--data\b|-d\s|-F\s|--upload-file)|\brequests\.post\(|\bfetch\([^\n]{0,120}method:\s*['\"]POST)",
     "Dichiarare all'utente quali dati sono inviati e a quale servizio; nessun invio di dati dell'utente senza che ne sia informato."),
]
REGOLE_COMPILATE = [(c, g, t, re.compile(r, re.MULTILINE), i) for c, g, t, r, i in REGOLE]
RE_URL = re.compile(r"https?://([A-Za-z0-9.-]+\.[A-Za-z]{2,})(?::\d+)?")
RE_INVISIBILI = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\U000e0000-\U000e007f]")

LICENZE = [
    ("MIT", r"Permission is hereby granted, free of charge", "permissiva"),
    ("Apache-2.0", r"Apache License\s+Version 2\.0", "permissiva"),
    ("BSD", r"Redistribution and use in source and binary forms", "permissiva"),
    ("ISC", r"Permission to use, copy, modify, and/or distribute this software", "permissiva"),
    ("AGPL-3.0", r"GNU AFFERO GENERAL PUBLIC LICENSE", "copyleft"),
    ("LGPL", r"GNU LESSER GENERAL PUBLIC LICENSE", "copyleft"),
    ("GPL", r"GNU GENERAL PUBLIC LICENSE", "copyleft"),
    ("MPL-2.0", r"Mozilla Public License,? [Vv]ersion 2\.0", "copyleft"),
    ("CC-BY-NC-ND", r"Attribution-NonCommercial-NoDerivatives", "restrittiva"),
    ("CC-BY-ND", r"Attribution-NoDerivatives", "restrittiva"),
    ("CC-BY-NC", r"Attribution-NonCommercial", "restrittiva"),
    ("CC-BY-SA", r"Attribution-ShareAlike", "copyleft"),
    ("CC-BY", r"Creative Commons Attribution", "permissiva"),
    ("CC0", r"CC0 1\.0 Universal", "permissiva"),
    ("Unlicense", r"This is free and unencumbered software released into the public domain", "permissiva"),
    ("Riservata", r"(?i)all rights reserved\.?\s*$|proprietary and confidential", "restrittiva"),
]


def riconosci_licenza(testo):
    for nome, espr, classe in LICENZE:
        if re.search(espr, testo, re.MULTILINE):
            return nome, classe
    return "non riconosciuta", "ignota"


def scansiona(radice, file_):
    """Applica le regole ai file di testo. Restituisce (rilievi per codice, host, invisibili, binari)."""
    rilievi, host, invisibili, binari = {}, {}, [], []
    for rel in file_:
        percorso = os.path.join(radice, rel)
        with open(percorso, "rb") as f:
            dati = f.read()
        if not e_testo(dati):
            tipo = "binario"
            if dati[:4] == b"\x7fELF":
                tipo = "eseguibile ELF (Linux)"
            elif dati[:2] == b"MZ":
                tipo = "eseguibile PE (Windows)"
            elif dati[:4] in (b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xfe\xed\xfa\xcf"):
                tipo = "eseguibile Mach-O (macOS)"
            binari.append((rel, tipo, len(dati)))
            continue
        testo = dati.decode("utf-8")
        if RE_INVISIBILI.search(testo):
            n = len(RE_INVISIBILI.findall(testo))
            invisibili.append("%s: %d caratteri invisibili o di controllo della direzione" % (rel, n))
        for m in RE_URL.finditer(testo):
            host[m.group(1).lower()] = host.get(m.group(1).lower(), 0) + 1
        righe = testo.split("\n")
        solo_intestazione = None
        if rel.endswith(".md"):
            m = re.match(r"^---\n(.*?)\n---", testo, re.DOTALL)
            solo_intestazione = m.group(1) if m else ""
        for codice, _g, _t, espr, _i in REGOLE_COMPILATE:
            if codice == "B04":
                if not solo_intestazione:
                    continue
                trovati = [(solo_intestazione[:x.start()].count("\n") + 2, x.group(0)) for x in espr.finditer(solo_intestazione)]
            else:
                trovati = []
                for n, riga in enumerate(righe, 1):
                    x = espr.search(riga)
                    if x:
                        trovati.append((n, riga.strip()))
            if not trovati:
                continue
            voce = rilievi.setdefault(codice, {"conteggio": 0, "evidenze": []})
            voce["conteggio"] += len(trovati)
            for n, estratto in trovati:
                if len(voce["evidenze"]) < 6:
                    voce["evidenze"].append("%s:%d: %s" % (rel, n, estratto[:160]))
    return rilievi, host, invisibili, binari


def sintassi_script(radice, file_):
    """Controllo di sola sintassi, senza esecuzione. Restituisce l'elenco dei difetti."""
    difetti = []
    for rel in file_:
        percorso = os.path.join(radice, rel)
        if rel.endswith(".py"):
            try:
                with open(percorso, "r", encoding="utf-8") as f:
                    ast.parse(f.read(), filename=rel)
            except (SyntaxError, UnicodeDecodeError, ValueError) as exc:
                difetti.append("%s: %s" % (rel, str(exc).split("\n")[0]))
        elif rel.endswith((".sh", ".bash")) and shutil.which("bash"):
            r = subprocess.run(["bash", "-n", percorso], capture_output=True, text=True)
            if r.returncode != 0:
                difetti.append("%s: %s" % (rel, (r.stderr.strip().split("\n") or ["errore di sintassi"])[0][:200]))
        elif rel.endswith(".json"):
            try:
                leggi_json(percorso)
            except (ValueError, UnicodeDecodeError) as exc:
                difetti.append("%s: JSON non valido (%s)" % (rel, str(exc)[:120]))
    return difetti


# ----------------------------------------------------------------------------- cerca
def _api_cerca(base, query, owner):
    parametri = {"q": query}
    if owner:
        parametri["owner"] = owner
    url = base.rstrip("/") + "/api/search?" + urllib.parse.urlencode(parametri)
    richiesta = urllib.request.Request(url, headers={"User-Agent": "find-skills-cowork/" + VERSIONE, "Accept": "application/json"})
    with urllib.request.urlopen(richiesta, timeout=30) as risposta:
        dati = json.loads(risposta.read().decode("utf-8"))
    esiti = []
    for s in dati.get("skills", []):
        pulisci = lambda v: re.sub(r"[\x00-\x1f\x7f]", "", str(v or ""))[:200]
        esiti.append({"nome": pulisci(s.get("name")), "id": pulisci(s.get("id")),
                      "origine": pulisci(s.get("source")), "installazioni": int(s.get("installs") or 0)})
    return esiti


def cmd_cerca(a):
    base = os.environ.get("SKILLS_API_URL") or "https://skills.sh"
    query = " ".join(a.query).strip()
    if len(query) < 2:
        errore("la ricerca richiede almeno due caratteri")
    try:
        esatti = _api_cerca(base, query, a.owner)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        print("ESITO=NON_RAGGIUNGIBILE")
        print("DETTAGLIO=%s" % str(exc)[:200])
        print("NOTA=L'indice %s non è raggiungibile da questo ambiente: usare lo strumento di navigazione della sessione su https://skills.sh/ oppure 'skills find' dal computer dell'utente." % base)
        sys.exit(1)
    parziali = []
    termini = list(dict.fromkeys(query.split()))
    # Come il comando di origine: l'API richiede tutti i termini; con pochi esiti si riprova togliendone uno alla volta.
    if len(esatti) < 10 and 2 <= len(termini) <= 6:
        visti = {s["id"] for s in esatti}
        candidati = {}
        for i in range(len(termini)):
            sotto = " ".join(t for j, t in enumerate(termini) if j != i)
            try:
                for rango, s in enumerate(_api_cerca(base, sotto, a.owner)):
                    if s["id"] in visti:
                        continue
                    v = candidati.setdefault(s["id"], {"s": s, "colpi": 0, "rango": rango})
                    v["colpi"] += 1
                    v["rango"] = min(v["rango"], rango)
            except (urllib.error.URLError, OSError, ValueError):
                pass
        parziali = [v["s"] for v in sorted(candidati.values(), key=lambda v: (-v["colpi"], -v["s"]["installazioni"], v["rango"]))]
    tutti = [dict(s, corrispondenza="completa") for s in esatti] + [dict(s, corrispondenza="parziale") for s in parziali]
    tutti = tutti[: a.limite]
    if a.json:
        print(json.dumps({"query": query, "data_verifica": oggi(), "risultati": tutti}, ensure_ascii=False, indent=2))
    else:
        print("ESITO=%s" % ("OK" if tutti else "NESSUN_RISULTATO"))
        print("RISULTATI=%d" % len(tutti))
        for n, s in enumerate(tutti, 1):
            print("%2d. %s | origine %s | installazioni %d | corrispondenza %s | https://skills.sh/%s" % (
                n, s["nome"], s["origine"] or "-", s["installazioni"], s["corrispondenza"], s["id"]))
    sys.exit(0 if tutti else 2)


# ----------------------------------------------------------------------------- preleva
def _git(argomenti, cwd=None):
    ambiente = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")
    base = ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.symlinks=true", "-c", "protocol.file.allow=never",
            "-c", "advice.detachedHead=false"]
    return subprocess.run(base + argomenti, cwd=cwd, capture_output=True, text=True, env=ambiente)


def _trova_skill(repo):
    """Cerca i file SKILL.md nel repository; restituisce elenco di (cartella relativa, nome, descrizione)."""
    trovate = []
    for base, cartelle, nomi in os.walk(repo, followlinks=False):
        cartelle[:] = sorted(c for c in cartelle if c not in CARTELLE_ESCLUSE and not os.path.islink(os.path.join(base, c)))
        rel = os.path.relpath(base, repo).replace(os.sep, "/")
        if rel.count("/") > 7:
            cartelle[:] = []
            continue
        if "SKILL.md" in nomi and not os.path.islink(os.path.join(base, "SKILL.md")):
            try:
                with open(os.path.join(base, "SKILL.md"), "r", encoding="utf-8") as f:
                    fm, _c, _e = leggi_frontmatter(f.read())
            except (UnicodeDecodeError, OSError):
                fm = None
            nome = (fm or {}).get("name") if isinstance((fm or {}).get("name"), str) else None
            trovate.append(("" if rel == "." else rel, (nome or os.path.basename(base)).strip(),
                            str((fm or {}).get("description") or "")[:160]))
    return trovate


def _estrai_zip(archivio, dest):
    """Estrae uno zip scaricato da terzi senza seguire collegamenti né uscire dalla destinazione."""
    saltati = []
    with zipfile.ZipFile(archivio) as z:
        voci = z.infolist()
        if len(voci) > 20000 or sum(i.file_size for i in voci) > 500 * 1024 * 1024:
            errore("archivio troppo grande per l'esame (oltre 20000 voci o 500 MB estratti)")
        nomi = [i.filename for i in voci if not i.filename.endswith("/")]
        primi = {n.split("/")[0] for n in nomi}
        # Gli archivi scaricati da GitHub hanno un'unica cartella di primo livello: la si toglie.
        taglia = (primi.pop() + "/") if len(primi) == 1 and all("/" in n for n in nomi) else ""
        for i in voci:
            n = i.filename
            if n.endswith("/"):
                continue
            rel = n[len(taglia):]
            parti = rel.split("/")
            if n.startswith("/") or "\\" in n or ".." in parti or re.match(r"^[A-Za-z]:", n) or not rel:
                saltati.append(n + " (percorso non ammesso)")
                continue
            if (i.external_attr >> 16) & 0o170000 == 0o120000:
                saltati.append(n + " (collegamento simbolico)")
                continue
            if any(p in CARTELLE_ESCLUSE for p in parti):
                continue
            p = os.path.join(dest, *parti)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with z.open(i) as sorgente, open(p, "wb") as f:
                shutil.copyfileobj(sorgente, f)
    return saltati


def cmd_preleva(a):
    lavoro = os.path.abspath(a.lavoro)
    if os.path.exists(os.path.join(lavoro, "provenienza.json")) and not a.sovrascrivi:
        errore("la cartella di lavoro contiene già una skill prelevata; usare --sovrascrivi o un'altra cartella")
    for sotto in ("repo", "origine", "licenza", "pacchetto", "consegna"):
        shutil.rmtree(os.path.join(lavoro, sotto), ignore_errors=True)
    os.makedirs(lavoro, exist_ok=True)
    origine, skill = a.origine, a.skill
    prov = {"strumento": "converti_skill.py " + VERSIONE, "data_acquisizione": oggi(), "richiesta": origine}
    repo = os.path.join(lavoro, "repo")
    if os.path.isdir(origine):
        shutil.copytree(origine, repo, symlinks=True, ignore=shutil.ignore_patterns(*CARTELLE_ESCLUSE))
        prov.update({"tipo": "cartella locale", "url": a.url_origine, "commit": a.commit_origine, "data_commit": None})
    elif os.path.isfile(origine) and zipfile.is_zipfile(origine):
        saltati = _estrai_zip(origine, repo)
        prov.update({"tipo": "archivio zip locale", "url": a.url_origine, "commit": a.commit_origine, "data_commit": None,
                     "sha256_archivio": sha256_file(origine), "voci_zip_non_estratte": saltati})
    else:
        m = re.match(r"^(?:https?://github\.com/)?([A-Za-z0-9][A-Za-z0-9-]{0,38})/([A-Za-z0-9._-]+?)(?:\.git)?(?:@([A-Za-z0-9._-]+))?/?$", origine)
        if m:
            url = "https://github.com/%s/%s.git" % (m.group(1), m.group(2))
            skill = skill or m.group(3)
            prov["repository"] = "%s/%s" % (m.group(1), m.group(2))
        elif re.match(r"^https://[^\s]+$", origine):
            url = origine
        else:
            errore("origine non riconosciuta: indicare proprietario/repository[@skill], un indirizzo https, una cartella o un archivio zip")
        if not shutil.which("git"):
            errore("il comando git non è disponibile in questo ambiente")
        argomenti = ["clone", "--depth", "1", "--no-tags", "--no-recurse-submodules"]
        if a.ramo:
            argomenti += ["--branch", a.ramo]
        r = _git(argomenti + [url, repo])
        if r.returncode != 0:
            errore("clonazione non riuscita: " + (r.stderr.strip().split("\n") or ["?"])[-1][:300])
        commit = _git(["log", "-1", "--format=%H %cI"], cwd=repo).stdout.strip().split(" ")
        prov.update({"tipo": "repository git", "url": url[:-4] if url.endswith(".git") else url,
                     "commit": commit[0] if commit else None, "data_commit": commit[1] if len(commit) > 1 else None,
                     "ramo": a.ramo or "predefinito"})
    trovate = _trova_skill(repo)
    if not trovate:
        print("ESITO=NESSUNA_SKILL")
        print("NOTA=Nel materiale acquisito non c'è alcun file SKILL.md: non è una skill e non è convertibile con questa procedura.")
        sys.exit(2)
    scelte = trovate
    if skill:
        scelte = [t for t in trovate if t[1] == skill or os.path.basename(t[0]) == skill]
    if len(scelte) != 1:
        print("ESITO=%s" % ("SCELTA_NECESSARIA" if not skill else "SKILL_NON_TROVATA"))
        print("SKILL_PRESENTI=%d" % len(trovate))
        for cart, nome, descr in trovate[:200]:
            print("- %s | cartella %s | %s" % (nome, cart or "(radice)", descr))
        print("NOTA=Ripetere il comando con --skill NOME.")
        sys.exit(2)
    cartella, nome, _d = scelte[0]
    dest = os.path.join(lavoro, "origine", re.sub(r"[^A-Za-z0-9._-]", "-", nome) or "skill")
    sorgente = os.path.join(repo, cartella) if cartella else repo
    shutil.copytree(sorgente, dest, symlinks=True, ignore=shutil.ignore_patterns(*CARTELLE_ESCLUSE))
    # File di licenza: della cartella della skill e, in subordine, della radice del repository.
    os.makedirs(os.path.join(lavoro, "licenza"), exist_ok=True)
    licenze = []
    for n in sorted(os.listdir(repo)):
        if re.match(r"(?i)^(licen[cs]e|copying|notice|thirdpartynotice)", n) and os.path.isfile(os.path.join(repo, n)) and not os.path.islink(os.path.join(repo, n)):
            shutil.copy2(os.path.join(repo, n), os.path.join(lavoro, "licenza", n))
            licenze.append(n)
    # Dichiarazioni di licenza prive di file: campo "license" di package.json e sezione "License" del README.
    dichiarazioni = []
    try:
        lic_pkg = leggi_json(os.path.join(repo, "package.json")).get("license")
        if isinstance(lic_pkg, str) and lic_pkg.strip():
            dichiarazioni.append("package.json, campo license: %s" % lic_pkg.strip()[:80])
    except (OSError, ValueError, AttributeError):
        pass
    for n in sorted(os.listdir(repo)):
        if n.lower() == "readme.md" and not os.path.islink(os.path.join(repo, n)):
            try:
                with open(os.path.join(repo, n), "r", encoding="utf-8", errors="replace") as f:
                    mm = re.search(r"(?im)^#{1,3}\s*licen[cs]e\s*\n+(.{1,300})", f.read(), re.DOTALL)
                if mm:
                    dichiarazioni.append("%s, sezione License: %s" % (n, " ".join(mm.group(1).split("\n\n")[0].split())[:200]))
            except OSError:
                pass
    prov["licenza_dichiarata_nel_repository"] = dichiarazioni
    prov.update({"skill": nome, "cartella_nel_repository": cartella or ".", "cartella_origine": os.path.relpath(dest, lavoro),
                 "licenze_radice": licenze, "installazioni_dichiarate": a.installazioni, "skill_nel_repository": len(trovate)})
    scrivi_json(os.path.join(lavoro, "provenienza.json"), prov)
    file_, link = elenca_file(dest)
    print("ESITO=OK")
    print("SKILL=%s" % nome)
    print("ORIGINE=%s" % dest)
    print("COMMIT=%s" % (prov.get("commit") or "-"))
    print("FILE=%d" % len(file_))
    print("COLLEGAMENTI_SIMBOLICI=%d" % len(link))
    print("LICENZE_RADICE=%s" % (",".join(licenze) or "-"))


# ----------------------------------------------------------------------------- verifica-pre
def _cartella_origine(lavoro):
    prov = leggi_json(os.path.join(lavoro, "provenienza.json"))
    return prov, os.path.join(lavoro, prov["cartella_origine"])


def cmd_verifica_pre(a):
    lavoro = os.path.abspath(a.lavoro)
    if not os.path.exists(os.path.join(lavoro, "provenienza.json")):
        errore("provenienza.json assente: eseguire prima 'preleva'")
    prov, origine = _cartella_origine(lavoro)
    file_, link = elenca_file(origine)
    rilievi = []

    def aggiungi(codice, gravita, titolo, dettaglio, evidenze=None, indicazione=""):
        rilievi.append({"codice": codice, "gravita": gravita, "titolo": titolo, "dettaglio": dettaglio,
                        "evidenze": evidenze or [], "indicazione": indicazione})

    # --- A. Struttura e formato
    fm, corpo = None, ""
    skill_md = os.path.join(origine, "SKILL.md")
    if not os.path.isfile(skill_md):
        aggiungi("A01", "BLOCCANTE", "SKILL.md assente", "La cartella non contiene SKILL.md nella radice.")
    else:
        with open(skill_md, "rb") as f:
            grezzo = f.read()
        if not e_testo(grezzo):
            aggiungi("A01", "BLOCCANTE", "SKILL.md non leggibile", "Il file non è testo UTF-8.")
        else:
            fm, corpo, err = leggi_frontmatter(grezzo.decode("utf-8"))
            if err:
                aggiungi("A02", "ADATTAMENTO", "Intestazione di SKILL.md non valida", err,
                         indicazione="Il nuovo SKILL.md riceve un'intestazione nuova; nome e descrizione vanno ricavati dal testo.")
                fm = {}
            if len(corpo.strip()) < 40:
                aggiungi("A03", "BLOCCANTE", "SKILL.md privo di istruzioni", "Il corpo del file è vuoto o di poche parole: non c'è nulla da convertire.")
    nome_origine = (fm or {}).get("name") if isinstance((fm or {}).get("name"), str) else prov.get("skill")
    nome_dest = a.nome or nome_origine or ""
    if fm is not None:
        difetti = controlla_nome(nome_dest)
        if difetti:
            aggiungi("A04", "ADATTAMENTO", "Nome non ammesso per il caricamento", "Nome '%s': %s." % (nome_dest, "; ".join(difetti)),
                     indicazione="Scegliere un nome nuovo con --nome (minuscole, cifre e trattini, al più 64 caratteri, senza 'claude' né 'anthropic').")
        difetti = controlla_descrizione(fm.get("description"))
        if difetti:
            aggiungi("A05", "ADATTAMENTO", "Descrizione non ammessa per il caricamento", "; ".join(difetti) + ".",
                     indicazione="Riscrivere la descrizione nel nuovo SKILL.md entro 1024 caratteri e senza parentesi angolari.")
        extra = sorted(set(fm.keys()) - CHIAVI_AMMESSE)
        if extra:
            aggiungi("A06", "ADATTAMENTO", "Campi di intestazione non ammessi dal caricamento", "Campi: %s." % ", ".join(extra),
                     indicazione="Il nuovo SKILL.md usa soltanto name e description.")
    installate = [s.strip() for s in (a.skill_installate or "").split(",") if s.strip()]
    if nome_dest and nome_dest in installate:
        aggiungi("A07", "ADATTAMENTO", "Nome già usato da una skill installata", "Una skill di nome '%s' risulta già installata." % nome_dest,
                 indicazione="Scegliere un altro nome oppure concordare con l'utente la sostituzione della skill esistente.")
    annidati = [f for f in file_ if os.path.basename(f) == "SKILL.md" and f != "SKILL.md"]
    if annidati:
        aggiungi("A08", "ADATTAMENTO", "Più file SKILL.md nella stessa cartella", "%d file SKILL.md annidati." % len(annidati), annidati[:6],
                 "Il caricamento ammette un solo SKILL.md: quelli annidati vanno rinominati (lo fa 'prepara') e il nuovo SKILL.md deve dire quando leggerli.")
    if link:
        aggiungi("A09", "ADATTAMENTO", "Collegamenti simbolici", "%d collegamenti simbolici, che uno zip di skill non conserva." % len(link), link[:6],
                 "Sono esclusi dal pacchetto: verificare che cosa indicavano e, se serve, includere una copia del file indicato.")
    scomodi = [f for f in file_ if re.search(r'[<>:"|?*\\]', f) or len(f) > 180 or f != unicodedata.normalize("NFC", f)]
    minuscoli = {}
    for f in file_:
        minuscoli.setdefault(f.lower(), []).append(f)
    doppi = [" / ".join(v) for v in minuscoli.values() if len(v) > 1]
    if scomodi or doppi:
        aggiungi("A10", "ADATTAMENTO", "Nomi di file non portabili su Windows", "%d nomi con caratteri non ammessi o troppo lunghi; %d coppie distinte solo per maiuscole." % (len(scomodi), len(doppi)),
                 (scomodi + doppi)[:6], "La cartella di consegna è su Windows: rinominare questi file e aggiornare i riferimenti.")
    dimensione = sum(os.path.getsize(os.path.join(origine, f)) for f in file_)
    if dimensione > SOGLIA_ZIP_MB * 1024 * 1024:
        aggiungi("A11", "AVVISO", "Dimensione elevata", "%.1f MB in %d file (soglia prudenziale dello strumento: %d MB)." % (dimensione / 1048576, len(file_), SOGLIA_ZIP_MB),
                 indicazione="Valutare l'esclusione di risorse non necessarie alle istruzioni, dichiarandola in NOTICE.md.")
    if corpo and corpo.count("\n") > 500:
        aggiungi("A12", "INFO", "SKILL.md esteso", "%d righe: il nuovo SKILL.md resta breve e rinvia al file di origine." % corpo.count("\n"))
    rotti_pre = sorted(collegamenti_rotti(origine, [f for f in file_ if f.lower().endswith(".md")]))
    if rotti_pre:
        fuori = [r for r in rotti_pre if "fuori dalla cartella" in r]
        aggiungi("A13", "ADATTAMENTO" if fuori else "AVVISO", "Collegamenti relativi non risolti già nell'origine",
                 "%d collegamenti non risolti, di cui %d verso file esterni alla cartella della skill." % (len(rotti_pre), len(fuori)), rotti_pre[:6],
                 "Indicare nel nuovo SKILL.md l'indirizzo del repository a cui quei collegamenti corrispondono, oppure includere i file mancanti con 'prepara --includi'.")

    # --- B, C. Dipendenze d'ambiente e sicurezza
    trovati, host, invisibili, binari = scansiona(origine, file_)
    for codice, gravita, titolo, _espr, indicazione in REGOLE_COMPILATE:
        if codice in trovati:
            v = trovati[codice]
            aggiungi(codice, gravita, titolo, "%d occorrenze." % v["conteggio"], v["evidenze"], indicazione)
    if invisibili:
        aggiungi("C07", "CRITICO", "Caratteri invisibili nel testo", "%d file contengono caratteri invisibili o di controllo della direzione, che possono nascondere istruzioni." % len(invisibili),
                 invisibili[:6], "Esaminare i passi indicati con un editor che mostri i caratteri nascosti; se nascondono istruzioni, non convertire.")
    eseguibili = [b for b in binari if "eseguibile" in b[1]]
    if eseguibili:
        aggiungi("C08", "CRITICO", "Eseguibili precompilati", "%d eseguibili precompilati, il cui contenuto non è verificabile per lettura." % len(eseguibili),
                 ["%s: %s, %d byte" % b for b in eseguibili[:6]],
                 "Non includere eseguibili non verificabili: sostituirli con l'installazione dalla fonte ufficiale con verifica dello SHA-256, oppure non convertire.")
    altri_binari = [b for b in binari if "eseguibile" not in b[1]]
    if altri_binari:
        aggiungi("C09", "INFO", "File binari", "%d file binari (immagini, archivi, caratteri tipografici o simili), riprodotti senza modifiche." % len(altri_binari),
                 ["%s: %d byte" % (b[0], b[2]) for b in altri_binari[:6]])
    difetti_sintassi = sintassi_script(origine, file_)
    if difetti_sintassi:
        aggiungi("C10", "AVVISO", "Script o dati con errori di sintassi", "%d file non superano il controllo di sola sintassi." % len(difetti_sintassi), difetti_sintassi[:6],
                 "Difetto già presente nell'origine: dichiararlo nei limiti; non correggere i file riprodotti.")
    if host:
        elenco = sorted(host.items(), key=lambda kv: (-kv[1], kv[0]))
        aggiungi("B16", "INFO", "Indirizzi di rete citati", "%d host distinti. L'ambiente di Cowork raggiunge solo gli host consentiti dall'account." % len(host),
                 ["%s (%d)" % kv for kv in elenco[:12]], "Per ogni host necessario al funzionamento, dichiararlo tra i requisiti di rete.")

    # --- D. Licenza
    lic_file = [f for f in file_ if re.match(r"(?i)^(licen[cs]e|copying)", os.path.basename(f)) and "/" not in f]
    lic_radice = prov.get("licenze_radice") or []
    licenza, classe, fonte = "assente", "assente", None
    candidati = [os.path.join(origine, f) for f in lic_file] + [os.path.join(lavoro, "licenza", f) for f in lic_radice if re.match(r"(?i)^(licen[cs]e|copying)", f)]
    for p in candidati:
        try:
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                licenza, classe = riconosci_licenza(f.read())
            fonte = os.path.relpath(p, lavoro)
            break
        except OSError:
            continue
    dichiarata = (fm or {}).get("license") if isinstance((fm or {}).get("license"), str) else None
    dich_repo = prov.get("licenza_dichiarata_nel_repository") or []
    if classe == "assente" and (dichiarata or dich_repo):
        voci = (["SKILL.md, campo license: %s" % dichiarata] if dichiarata else []) + dich_repo
        licenza, classe = "dichiarata senza testo", "dichiarata"
        aggiungi("D06", "ADATTAMENTO", "Licenza dichiarata ma priva del testo", "L'origine dichiara una licenza ma non ne contiene il file.", voci,
                 "Leggere la dichiarazione: se indica una licenza che consente riproduzione e modifica, riportarla testualmente in NOTICE.md con il file da cui proviene e precisare che il testo della licenza non è incluso perché assente nell'origine. Se la dichiarazione è ambigua o restrittiva, trattarla come assenza di licenza.")
    elif classe == "assente":
        aggiungi("D01", "CRITICO", "Nessun file di licenza", "Né la cartella della skill né la radice del repository contengono un file di licenza%s." % (
            "; l'intestazione dichiara: %s" % dichiarata if dichiarata else ""),
                 indicazione="Senza licenza la riproduzione e la modifica non sono autorizzate in via generale. Esporre il punto all'utente: la conversione può proseguire solo per sua decisione e per uso personale, senza ridistribuzione.")
    elif classe == "restrittiva":
        aggiungi("D02", "CRITICO", "Licenza restrittiva", "Licenza riconosciuta: %s (%s)." % (licenza, fonte),
                 indicazione="Una licenza che vieta le opere derivate o riserva tutti i diritti non consente l'adattamento: non convertire, salvo titolo diverso dimostrato dall'utente.")
    elif classe == "copyleft":
        aggiungi("D03", "AVVISO", "Licenza con obblighi di condivisione", "Licenza riconosciuta: %s (%s)." % (licenza, fonte),
                 indicazione="L'adattamento va distribuito alle stesse condizioni: riportarlo in NOTICE.md.")
    elif classe == "ignota":
        aggiungi("D04", "CRITICO", "Licenza non riconosciuta", "Il file %s non corrisponde ad alcuna licenza nota allo strumento." % fonte,
                 indicazione="Leggere il file per intero e stabilire se consente riproduzione e modifica; riportare l'esito nella motivazione.")
    else:
        aggiungi("D05", "INFO", "Licenza permissiva", "Licenza riconosciuta: %s (%s). Richiede di conservare l'avviso di copyright e il testo della licenza." % (licenza, fonte))

    ordine = {g: i for i, g in enumerate(GRAVITA)}
    rilievi.sort(key=lambda r: (ordine[r["gravita"]], r["codice"]))
    conteggi = {g: sum(1 for r in rilievi if r["gravita"] == g) for g in GRAVITA}
    if conteggi["BLOCCANTE"]:
        verdetto = "NON_CONVERTIBILE"
    elif conteggi["CRITICO"]:
        verdetto = "DA_VALUTARE"
    elif conteggi["ADATTAMENTO"]:
        verdetto = "CONVERTIBILE_CON_ADATTAMENTI"
    else:
        verdetto = "CONVERTIBILE_DIRETTA"
    inventario = [{"file": f, "byte": os.path.getsize(os.path.join(origine, f)), "sha256": sha256_file(os.path.join(origine, f))} for f in file_]
    rapporto = {"strumento": "converti_skill.py " + VERSIONE, "data": oggi(), "skill": nome_origine, "nome_destinazione": nome_dest,
                "provenienza": prov, "verdetto_preliminare": verdetto, "conteggi": conteggi, "rilievi": rilievi,
                "licenza": {"nome": licenza, "classe": classe, "fonte": fonte, "dichiarata": dichiarata},
                "inventario": inventario, "collegamenti_simbolici": link, "collegamenti_rotti": rotti_pre,
                "totale_file": len(file_), "totale_byte": dimensione}
    scrivi_json(os.path.join(lavoro, "rapporto-pre.json"), rapporto)

    r = ["# Rapporto dei controlli prima della conversione", "",
         "| Campo | Valore |", "|---|---|",
         "| Skill | `%s` |" % nome_origine, "| Nome di destinazione | `%s` |" % nome_dest,
         "| Origine | %s |" % (prov.get("url") or prov.get("richiesta")),
         "| Commit | `%s` (%s) |" % (prov.get("commit") or "non applicabile", prov.get("data_commit") or "-"),
         "| Data della verifica | %s |" % oggi(),
         "| File esaminati | %d, per %d byte |" % (len(file_), dimensione),
         "| Licenza | %s |" % licenza,
         "| Verdetto preliminare | **%s** |" % verdetto, "",
         "Il verdetto è preliminare: deriva da controlli meccanici sul testo e non sostituisce la lettura integrale di `SKILL.md`. "
         "I rilievi di gravità CRITICO richiedono un giudizio motivato secondo `references/criteri-convertibilita.md`.", "",
         "## Riepilogo", "", "| Gravità | Rilievi |", "|---|---:|"]
    r += ["| %s | %d |" % (g, conteggi[g]) for g in GRAVITA]
    r += ["", "## Rilievi", ""]
    for x in rilievi:
        r += ["### [%s] %s — %s" % (x["codice"], x["titolo"], x["gravita"]), "", x["dettaglio"], ""]
        if x["evidenze"]:
            r += ["Evidenze:", ""] + ["- `%s`" % e.replace("`", "'") for e in x["evidenze"]] + [""]
        if x["indicazione"]:
            r += ["Indicazione: " + x["indicazione"], ""]
    scrivi_testo(os.path.join(lavoro, "rapporto-pre.md"), "\n".join(r))
    print("ESITO=OK")
    print("VERDETTO=%s" % verdetto)
    for g in GRAVITA:
        print("%s=%d" % (g, conteggi[g]))
    print("CODICI=%s" % ",".join(x["codice"] for x in rilievi if x["gravita"] in ("BLOCCANTE", "CRITICO", "ADATTAMENTO")))
    print("RAPPORTO=%s" % os.path.join(lavoro, "rapporto-pre.md"))
    sys.exit(2 if verdetto == "NON_CONVERTIBILE" else 0)


# ----------------------------------------------------------------------------- prepara
def _intestazione(titolo, versione, autori):
    return "\n".join(["| Campo | Valore |", "|---|---|", "| Titolo | %s |" % titolo, "| Versione | %s |" % versione,
                      "| Data | %s |" % oggi(), "| Autori | %s |" % autori,
                      "| Hash | SHA-256 registrato in `MANIFEST.md` |", "| Classificazione | USO INTERNO |"])


def cmd_prepara(a):
    lavoro = os.path.abspath(a.lavoro)
    if not os.path.exists(os.path.join(lavoro, "rapporto-pre.json")):
        errore("rapporto-pre.json assente: eseguire prima 'verifica-pre'")
    pre = leggi_json(os.path.join(lavoro, "rapporto-pre.json"))
    prov, origine = _cartella_origine(lavoro)
    verdetto = pre["verdetto_preliminare"]
    if verdetto == "NON_CONVERTIBILE":
        print("ESITO=RIFIUTATO")
        print("NOTA=Il verdetto preliminare è NON_CONVERTIBILE: la conversione non si esegue.")
        sys.exit(2)
    if verdetto == "DA_VALUTARE" and not (a.motivazione and len(a.motivazione.strip()) >= 80):
        print("ESITO=MOTIVAZIONE_NECESSARIA")
        print("NOTA=Sono presenti rilievi CRITICO: indicare con --motivazione (almeno 80 caratteri) perché ciascuno è superabile, dopo la lettura integrale di SKILL.md.")
        sys.exit(2)
    nome = a.nome or pre["nome_destinazione"]
    difetti = controlla_nome(nome)
    if difetti:
        errore("nome di destinazione non ammesso (%s): indicarne uno con --nome" % "; ".join(difetti))
    pacchetto = os.path.join(lavoro, "pacchetto", nome)
    if os.path.exists(pacchetto):
        if not a.sovrascrivi:
            errore("il pacchetto esiste già: usare --sovrascrivi per ricrearlo (i testi già completati andrebbero persi)")
        shutil.rmtree(pacchetto)
    os.makedirs(pacchetto)
    file_, link = elenca_file(origine)
    mappa = []
    for rel in file_:
        base = os.path.basename(rel)
        if rel == "SKILL.md":
            dest, nota = NOME_ORIGINALE, "originale, rinominato"
        elif base == "SKILL.md":
            dest, nota = rel[: -len("SKILL.md")] + NOME_ORIGINALE, "originale, rinominato"
        elif rel in NOMI_NUOVI or rel == NOME_ORIGINALE:
            dest, nota = "references/originale/" + rel, "originale, spostato"
        elif rel in ("references/ambiente-cowork.md",):
            dest, nota = "references/originale/" + base, "originale, spostato"
        else:
            dest, nota = rel, "originale, invariato"
        os.makedirs(os.path.dirname(os.path.join(pacchetto, dest)) or pacchetto, exist_ok=True)
        shutil.copyfile(os.path.join(origine, rel), os.path.join(pacchetto, dest))
        mappa.append({"origine": rel, "pacchetto": dest, "nota": nota, "sha256": sha256_file(os.path.join(origine, rel))})
    presenti = {m["pacchetto"] for m in mappa}
    # File di licenza della radice del repository, se la cartella della skill non ne ha.
    for n in prov.get("licenze_radice") or []:
        if n not in presenti:
            shutil.copyfile(os.path.join(lavoro, "licenza", n), os.path.join(pacchetto, n))
            mappa.append({"origine": "(radice del repository)/" + n, "pacchetto": n, "nota": "originale, dalla radice del repository",
                          "sha256": sha256_file(os.path.join(lavoro, "licenza", n))})
            presenti.add(n)
    # File aggiuntivi del repository richiesti con --includi ORIGINE[:DESTINAZIONE].
    repo = os.path.join(lavoro, "repo")
    for voce in a.includi or []:
        src, _sep, dst = voce.partition(":")
        dst = dst or "references/originale/" + src
        p = os.path.realpath(os.path.join(repo, src))
        if not p.startswith(os.path.realpath(repo) + os.sep) or not os.path.isfile(p) or os.path.islink(os.path.join(repo, src)):
            errore("--includi: file non presente nel repository acquisito: " + src)
        if dst in presenti or dst in NOMI_NUOVI or ".." in dst.split("/") or dst.startswith("/"):
            errore("--includi: destinazione non ammessa o già occupata: " + dst)
        os.makedirs(os.path.dirname(os.path.join(pacchetto, dst)), exist_ok=True)
        shutil.copyfile(p, os.path.join(pacchetto, dst))
        mappa.append({"origine": "(repository)/" + src, "pacchetto": dst, "nota": "originale, dal repository", "sha256": sha256_file(p)})
        presenti.add(dst)

    autori = "Adattamento Cowork redatto con Claude per DLG; skill originale `%s` degli autori indicati in `NOTICE.md`" % pre["skill"]
    fonte = "%s, commit `%s` (%s)" % (prov.get("url") or prov.get("richiesta"), prov.get("commit") or "non applicabile", (prov.get("data_commit") or "-")[:10])
    da_trattare = [x for x in pre["rilievi"] if x["gravita"] in ("CRITICO", "ADATTAMENTO")]
    avvisi = [x for x in pre["rilievi"] if x["gravita"] == "AVVISO"]
    fm, _corpo, _err = (None, "", None)
    if os.path.isfile(os.path.join(origine, "SKILL.md")):
        with open(os.path.join(origine, "SKILL.md"), "r", encoding="utf-8") as f:
            fm, _corpo, _err = leggi_frontmatter(f.read())
    descr_origine = str((fm or {}).get("description") or "").strip()

    # --- SKILL.md
    skill = ["---", "name: " + nome,
             "description: \"%s Descrizione in italiano, entro 1024 caratteri e senza parentesi angolari, che dica che cosa fa la skill e quando usarla. Descrizione di origine: %s]\"" % (
                 MARCATORE + ":", descr_origine.replace('"', "'").replace("<", "(").replace(">", ")")[:600]),
             "---", "", "# %s per Cowork" % nome, "",
             _intestazione("Skill `%s` per ambiente Cowork" % nome, a.versione, autori).replace("| Hash |", "| Fonte | %s |\n| Hash |" % fonte), "",
             "## Che cosa fa questa skill", "",
             MARCATORE + ": due o tre capoversi. Che cosa fa la skill di origine; che questo file aggiunge soltanto attivazione e adattamenti a Cowork; che sul contenuto tecnico prevale `%s` e sulle questioni di ambiente prevalgono questo file e `references/ambiente-cowork.md`.]" % NOME_ORIGINALE, "",
             "## Prima di tutto", "",
             "1. Leggi `%s` per intero: contiene le istruzioni operative di origine, riprodotte senza modifiche." % NOME_ORIGINALE,
             "2. Leggi `references/ambiente-cowork.md` e applica gli adattamenti che descrive.",
             MARCATORE + ": eventuali altri passi, per esempio l'esecuzione dello script di preparazione dell'ambiente.]", "",
             "## Mappa delle risorse", "", "| Percorso nella skill | Contenuto | Quando leggerlo |", "|---|---|---|",
             "| `%s` | Istruzioni operative originali | Sempre |" % NOME_ORIGINALE,
             "| `references/ambiente-cowork.md` | Adattamenti all'ambiente Cowork | Sempre, dopo `%s` |" % NOME_ORIGINALE]
    for m in mappa:
        if m["pacchetto"] not in (NOME_ORIGINALE,) and not re.match(r"(?i)^(licen[cs]e|copying|notice)", os.path.basename(m["pacchetto"])):
            skill.append("| `%s` | %s una riga sul contenuto] | %s quando leggerlo o usarlo] |" % (m["pacchetto"], MARCATORE + ":", MARCATORE + ":"))
    skill += ["", "## Regole d'uso in Cowork", "",
              MARCATORE + ": le regole che derivano dagli adattamenti. Conferme da chiedere all'utente, comandi da non eseguire, dove scrivere i file, che cosa fare se uno strumento manca.]", "",
              "## Limiti", "",
              MARCATORE + ": i limiti noti dell'adattamento, compresi i rilievi di gravità AVVISO del rapporto dei controlli.]", ""]
    scrivi_testo(os.path.join(pacchetto, "SKILL.md"), "\n".join(skill))

    # --- references/ambiente-cowork.md
    amb = ["# Adattamenti all'ambiente Cowork", "",
           _intestazione("Adattamenti della skill `%s` all'ambiente Cowork" % nome, a.versione, "Adattamento Cowork redatto con Claude per DLG"), "",
           "Questo documento tratta, uno per uno, i rilievi dei controlli eseguiti prima della conversione il %s. "
           "Ogni sezione riporta il codice del rilievo, ciò che la skill di origine presuppone e il modo in cui si procede in Cowork. "
           "Il testo di origine in `%s` non è modificato: dove esso diverge da quanto scritto qui, sulle questioni di ambiente prevale questo documento." % (pre["data"], NOME_ORIGINALE), ""]
    if not da_trattare:
        amb += ["## Esito dei controlli", "", "I controlli non hanno rilevato dipendenze dall'ambiente di origine che richiedano adattamenti.", "",
                MARCATORE + ": confermare dopo la lettura integrale di `%s`, oppure aggiungere gli adattamenti emersi dalla lettura.]" % NOME_ORIGINALE, ""]
    for x in da_trattare:
        amb += ["## [%s] %s" % (x["codice"], x["titolo"]), "", "Gravità nel rapporto: %s. %s" % (x["gravita"], x["dettaglio"]), ""]
        if x["evidenze"]:
            amb += ["Passi dell'origine interessati:", ""] + ["- `%s`" % e.replace("`", "'") for e in x["evidenze"]] + [""]
        amb += [MARCATORE + ": come si procede in Cowork. Indicazione dello strumento: %s]" % x["indicazione"], ""]
    scrivi_testo(os.path.join(pacchetto, "references", "ambiente-cowork.md"), "\n".join(amb))

    # --- NOTICE.md
    lic = pre["licenza"]
    notice = ["# NOTICE — Provenienza e modifiche", "",
              _intestazione("Avviso di provenienza della skill `%s` per Cowork" % nome, a.versione, "Adattamento Cowork redatto con Claude per DLG"), "",
              "## Opera di origine", "",
              "- Skill: `%s`, cartella `%s` del repository" % (pre["skill"], prov.get("cartella_nel_repository")),
              "- Repository: %s" % (prov.get("url") or prov.get("richiesta")),
              "- Commit: `%s`, datato %s, ramo %s, acquisito il %s (%s)" % (
                  prov.get("commit") or "non accertato", prov.get("data_commit") or "non accertata", prov.get("ramo") or "non accertato", prov.get("data_acquisizione"),
                  "`git clone --depth 1`" if prov.get("tipo") == "repository git" else prov.get("tipo")),
              "- Licenza: %s%s" % (lic["nome"], " (file `%s`)" % os.path.basename(lic["fonte"]) if lic.get("fonte") else ""),
              "- Titolare dei diritti: " + MARCATORE + ": riga di copyright del file di licenza, oppure 'non indicato']", "",
              "## File riprodotti senza modifiche", "",
              "I file seguenti sono copie identiche byte per byte degli originali; la corrispondenza è verificata dai controlli dopo la conversione.", "",
              "| File in questa skill | File di origine | Nota |", "|---|---|---|"]
    notice += ["| `%s` | `%s` | %s |" % (m["pacchetto"], m["origine"], m["nota"]) for m in mappa]
    notice += ["", "Il file di istruzioni di origine è stato rinominato da `SKILL.md` a `%s` perché il formato delle skill ammette un solo `SKILL.md`, "
               "qui occupato dal punto di ingresso in italiano. La sua intestazione YAML è quella originale e non ha effetto sull'attivazione di questa skill." % NOME_ORIGINALE, ""]
    if link:
        notice += ["## Elementi dell'origine non inclusi", "", "Collegamenti simbolici non riprodotti:", ""] + ["- `%s`" % l for l in link] + [""]
    notice += ["## File nuovi, non presenti nell'opera di origine", "", "| File | Natura |", "|---|---|",
               "| `SKILL.md` | Opera derivata: attivazione e instradamento in lingua italiana verso le istruzioni di origine |",
               "| `references/ambiente-cowork.md` | Testo nuovo: adattamenti all'ambiente Cowork |",
               "| `README.md` | Testo nuovo: descrizione del pacchetto, limiti e deroghe |",
               "| `NOTICE.md` | Testo nuovo: il presente avviso |",
               "| `MANIFEST.md` | Testo nuovo: elenco dei file con dimensioni e hash |",
               MARCATORE + ": aggiungere una riga per ogni altro file nuovo, per esempio gli script di preparazione; altrimenti eliminare questa riga.]", "",
               "## Decisione di conversione", "",
               "- Verdetto preliminare dei controlli: %s" % verdetto,
               "- Motivazione: %s" % (a.motivazione.strip() if a.motivazione else "nessun rilievo di gravità CRITICO; conversione eseguita con gli adattamenti descritti in `references/ambiente-cowork.md`."), ""]
    scrivi_testo(os.path.join(pacchetto, "NOTICE.md"), "\n".join(notice))

    # --- README.md
    readme = ["# Skill `%s` per Cowork" % nome, "",
              _intestazione("Skill `%s` per ambiente Cowork — README" % nome, a.versione, autori), "",
              "## Scopo", "", MARCATORE + ": un capoverso su che cosa mette a disposizione la skill e su che cosa non contiene.]", "",
              "## Origine", "", "Skill `%s` del repository %s. La provenienza e l'elenco dei file riprodotti sono in `NOTICE.md`." % (pre["skill"], fonte), "",
              "## Installazione", "",
              "1. Caricare il file `%s.zip` nella sezione delle skill di Claude (comando di caricamento di una skill). La posizione della voce dipende dalla versione dell'applicazione." % nome,
              "2. Verificare che la skill `%s` compaia nell'elenco e sia attiva." % nome,
              "3. Lo zip contiene un'unica cartella di primo livello, `%s/`, con `SKILL.md` al suo interno." % nome, "",
              "## Uso", "", MARCATORE + ": tre o quattro richieste di esempio che attivano la skill.]", "",
              "## Requisiti", "", MARCATORE + ": programmi, accessi di rete, connettori e credenziali occorrenti, e chi li procura.]", "",
              "## Esito dei controlli", "",
              "- Prima della conversione (%s): verdetto %s; rilievi BLOCCANTE %d, CRITICO %d, ADATTAMENTO %d, AVVISO %d." % (
                  pre["data"], verdetto, pre["conteggi"]["BLOCCANTE"], pre["conteggi"]["CRITICO"], pre["conteggi"]["ADATTAMENTO"], pre["conteggi"]["AVVISO"]),
              "- Dopo la conversione: l'esito dei trenta controlli sullo zip è nel file `rapporto-post.md`, consegnato accanto allo zip insieme a `rapporto-pre.md`. "
              "Lo zip si consegna soltanto con esito CONFORME.", "",
              "## Limiti e assunzioni", "",
              MARCATORE + ": elenco numerato di almeno tre limiti sostanziali. Comprendere: che cosa non è stato provato in una sessione Cowork reale; la data del commit di origine; ogni rilievo AVVISO o CRITICO non eliminato%s.]" % (
                  " (" + ", ".join(x["codice"] for x in avvisi) + ")" if avvisi else ""), "",
              "## Verifica di integrita'", "", "Dalla cartella `%s/`, in una shell Linux:" % nome, "", "```bash",
              "find . -type f ! -name MANIFEST.md | sort | xargs sha256sum", "```", "",
              "I valori ottenuti devono coincidere con quelli riportati in `MANIFEST.md`.", ""]
    scrivi_testo(os.path.join(pacchetto, "README.md"), "\n".join(readme))
    scrivi_json(os.path.join(lavoro, "mappa-file.json"), {"nome": nome, "versione": a.versione, "mappa": mappa, "collegamenti_esclusi": link,
                                                           "codici_da_trattare": [x["codice"] for x in da_trattare]})
    print("ESITO=OK")
    print("PACCHETTO=%s" % pacchetto)
    print("FILE_RIPRODOTTI=%d" % len(mappa))
    print("DA_COMPLETARE=SKILL.md,references/ambiente-cowork.md,NOTICE.md,README.md")
    print("CODICI_DA_TRATTARE=%s" % ",".join(x["codice"] for x in da_trattare))


# ----------------------------------------------------------------------------- confeziona
def _descrizione_file(rel, per_pacchetto):
    if rel in per_pacchetto:
        return "File di origine (%s)" % per_pacchetto[rel]["nota"]
    return {"SKILL.md": "Punto di ingresso della skill (nuovo, italiano)",
            "README.md": "Descrizione del pacchetto, limiti, deroghe (nuovo, italiano)",
            "NOTICE.md": "Provenienza e dichiarazione di licenza (nuovo, italiano)",
            "CHANGELOG.md": "Registro delle variazioni (nuovo, italiano)",
            "references/ambiente-cowork.md": "Adattamenti all'ambiente Cowork (nuovo, italiano)"}.get(rel, "File nuovo dell'adattamento")


def cmd_confeziona(a):
    lavoro = os.path.abspath(a.lavoro)
    mf = leggi_json(os.path.join(lavoro, "mappa-file.json"))
    nome = mf["nome"]
    pacchetto = os.path.join(lavoro, "pacchetto", nome)
    if not os.path.isdir(pacchetto):
        errore("pacchetto assente: eseguire prima 'prepara'")
    per_pacchetto = {m["pacchetto"]: m for m in mf["mappa"]}
    manifest = os.path.join(pacchetto, "MANIFEST.md")
    if os.path.exists(manifest):
        os.remove(manifest)
    file_, link = elenca_file(pacchetto)
    if link:
        errore("il pacchetto contiene collegamenti simbolici: " + ", ".join(link[:5]))
    totale = sum(os.path.getsize(os.path.join(pacchetto, f)) for f in file_)
    righe = ["# MANIFEST", "", "| Campo | Valore |", "|---|---|",
             "| Titolo | Manifesto dei file della skill `%s` per Cowork |" % nome, "| Versione | %s |" % mf["versione"], "| Data | %s |" % oggi(),
             "| Autori | Adattamento Cowork redatto con Claude per DLG |", "| Hash | Non applicabile: un file non può contenere il proprio hash |",
             "| Classificazione | USO INTERNO |", "",
             "Algoritmo: SHA-256. Codifica dei file di testo nuovi: UTF-8 senza BOM. Fine riga dei file nuovi: LF. "
             "Percorsi relativi alla cartella `%s/`. Il presente file è escluso dall'elenco." % nome, "",
             "File elencati: %d. Dimensione complessiva: %d byte." % (len(file_), totale), "",
             "| File | Byte | SHA-256 | Descrizione |", "|---|---:|---|---|"]
    for f in file_:
        p = os.path.join(pacchetto, f)
        righe.append("| `%s` | %d | `%s` | %s |" % (f, os.path.getsize(p), sha256_file(p), _descrizione_file(f, per_pacchetto)))
    scrivi_testo(manifest, "\n".join(righe))
    consegna = os.path.join(lavoro, "consegna")
    shutil.rmtree(consegna, ignore_errors=True)
    os.makedirs(consegna)
    zip_path = os.path.join(consegna, nome + ".zip")
    file_, _l = elenca_file(pacchetto)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in file_:
            p = os.path.join(pacchetto, f)
            info = zipfile.ZipInfo(nome + "/" + f, date_time=datetime.datetime.now().timetuple()[:6])
            eseguibile = f.endswith((".sh", ".py")) or os.access(p, os.X_OK)
            info.external_attr = (0o100755 if eseguibile else 0o100644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(p, "rb") as fh:
                z.writestr(info, fh.read())
    impronta = sha256_file(zip_path)
    scrivi_testo(zip_path + ".sha256", "%s  %s.zip" % (impronta, nome))
    for n in ("README.md", "MANIFEST.md"):
        shutil.copyfile(os.path.join(pacchetto, n), os.path.join(consegna, n))
    print("ESITO=OK")
    print("ZIP=%s" % zip_path)
    print("SHA256=%s" % impronta)
    print("FILE=%d" % len(file_))
    print("BYTE_ZIP=%d" % os.path.getsize(zip_path))


# ----------------------------------------------------------------------------- verifica-post
def cmd_verifica_post(a):
    lavoro = os.path.abspath(a.lavoro)
    mf = leggi_json(os.path.join(lavoro, "mappa-file.json"))
    pre = leggi_json(os.path.join(lavoro, "rapporto-pre.json"))
    prov, origine = _cartella_origine(lavoro)
    nome = mf["nome"]
    zip_path = os.path.join(lavoro, "consegna", nome + ".zip")
    controlli = []

    def esito(codice, titolo, ok, dettaglio=""):
        controlli.append({"codice": codice, "titolo": titolo, "esito": "SUPERATO" if ok else "NON SUPERATO", "dettaglio": dettaglio})
        return ok

    if not esito("P01", "Lo zip esiste e si apre senza errori", os.path.isfile(zip_path) and zipfile.is_zipfile(zip_path), zip_path):
        return _chiudi_post(lavoro, nome, controlli, pre, {})
    with zipfile.ZipFile(zip_path) as z:
        difettoso = z.testzip()
        nomi = z.namelist()
        info = z.infolist()
        esito("P02", "Integrità dei dati compressi (CRC)", difettoso is None, difettoso or "")
        primi = {n.split("/")[0] for n in nomi}
        esito("P03", "Un'unica cartella di primo livello, con il nome della skill", primi == {nome}, ", ".join(sorted(primi)))
        pericolosi = [n for n in nomi if n.startswith("/") or ".." in n.split("/") or "\\" in n or re.match(r"^[A-Za-z]:", n)]
        esito("P04", "Nessun percorso assoluto, risalente o con barre rovesciate", not pericolosi, ", ".join(pericolosi[:5]))
        simbolici = [i.filename for i in info if (i.external_attr >> 16) & 0o170000 == 0o120000]
        esito("P05", "Nessun collegamento simbolico nello zip", not simbolici, ", ".join(simbolici[:5]))
        contenuti = {n[len(nome) + 1:]: z.read(n) for n in nomi if not n.endswith("/") and n.startswith(nome + "/")}
    tutti_skill = [n for n in contenuti if os.path.basename(n) == "SKILL.md"]
    esito("P06", "Un solo SKILL.md, nella radice della cartella", tutti_skill == ["SKILL.md"], ", ".join(tutti_skill))
    fm, corpo, err = (None, "", "assente")
    if "SKILL.md" in contenuti and e_testo(contenuti["SKILL.md"]):
        fm, corpo, err = leggi_frontmatter(contenuti["SKILL.md"].decode("utf-8"))
    esito("P07", "Intestazione YAML di SKILL.md valida", err is None, err or "")
    fm = fm or {}
    d = controlla_nome(fm.get("name"))
    esito("P08", "Nome valido e uguale al nome della cartella", not d and fm.get("name") == nome, "; ".join(d) or ("nome '%s', cartella '%s'" % (fm.get("name"), nome)))
    d = controlla_descrizione(fm.get("description"))
    esito("P09", "Descrizione presente, entro 1024 caratteri, senza parentesi angolari", not d,
          "; ".join(d) or "%d caratteri" % len(str(fm.get("description", "")).strip()))
    extra = sorted(set(fm.keys()) - CHIAVI_AMMESSE)
    esito("P10", "Solo campi di intestazione ammessi dal caricamento", not extra, ", ".join(extra))
    esito("P11", "SKILL.md rinvia al file di istruzioni di origine", NOME_ORIGINALE in corpo and len(corpo.strip()) > 400,
          "il corpo deve citare `%s` e contenere istruzioni" % NOME_ORIGINALE)

    # Identità dei file riprodotti e completezza rispetto all'origine
    diversi, mancanti = [], []
    for m in mf["mappa"]:
        dati = contenuti.get(m["pacchetto"])
        if dati is None:
            mancanti.append(m["pacchetto"])
        elif sha256_bytes(dati) != m["sha256"]:
            diversi.append(m["pacchetto"])
    esito("P12", "Tutti i file di origine sono presenti nello zip", not mancanti, ", ".join(mancanti[:6]))
    esito("P13", "I file di origine sono identici byte per byte", not diversi, ", ".join(diversi[:6]) or "%d file confrontati" % len(mf["mappa"]))
    ora = {x["file"]: x["sha256"] for x in pre["inventario"]}
    attuale = {f: sha256_file(os.path.join(origine, f)) for f in elenca_file(origine)[0]}
    esito("P14", "L'origine in quarantena non è cambiata dopo i controlli iniziali", ora == attuale, "%d file" % len(attuale))
    mappati = {m["origine"] for m in mf["mappa"]}
    persi = sorted(set(ora) - mappati)
    esito("P15", "Nessun file di origine omesso senza registrazione", not persi, ", ".join(persi[:6]))

    # MANIFEST
    dichiarati = {}
    if "MANIFEST.md" in contenuti:
        for mm in re.finditer(r"^\| `([^`]+)` \| (\d+) \| `([0-9a-f]{64})` \|", contenuti["MANIFEST.md"].decode("utf-8", "replace"), re.MULTILINE):
            dichiarati[mm.group(1)] = (int(mm.group(2)), mm.group(3))
    reali = {n: (len(dt), sha256_bytes(dt)) for n, dt in contenuti.items() if n != "MANIFEST.md"}
    esito("P16", "MANIFEST.md elenca tutti i file con dimensione e SHA-256 corretti", bool(dichiarati) and dichiarati == reali,
          "dichiarati %d, presenti %d, discordanti %d" % (len(dichiarati), len(reali), len(set(dichiarati.items()) ^ set(reali.items())) // 2 if dichiarati.keys() == reali.keys() else abs(len(dichiarati) - len(reali)) or 1) if dichiarati != reali else "%d file" % len(reali))
    richiesti = ["SKILL.md", "README.md", "MANIFEST.md", "NOTICE.md", "references/ambiente-cowork.md", NOME_ORIGINALE]
    assenti = [r for r in richiesti if r not in contenuti]
    esito("P17", "File obbligatori del pacchetto presenti", not assenti, ", ".join(assenti))
    ha_licenza = any(re.match(r"(?i)^(licen[cs]e|copying)", n) for n in contenuti)
    esito("P18", "Testo della licenza di origine incluso, se l'origine ne ha uno", ha_licenza or pre["licenza"]["classe"] in ("assente", "dichiarata"),
          "licenza di origine: %s" % pre["licenza"]["nome"])

    # File nuovi: completezza, forma, sicurezza
    riprodotti = {m["pacchetto"] for m in mf["mappa"]}
    nuovi = sorted(n for n in contenuti if n not in riprodotti)
    residui, forma = [], []
    for n in nuovi:
        dati = contenuti[n]
        if not e_testo(dati):
            forma.append("%s: non è testo UTF-8" % n)
            continue
        if dati.startswith(b"\xef\xbb\xbf"):
            forma.append("%s: BOM iniziale" % n)
        if b"\r" in dati and not n.endswith((".ps1", ".bat", ".cmd")):
            forma.append("%s: fine riga CR" % n)
        if dati and not dati.endswith(b"\n"):
            forma.append("%s: manca la riga finale" % n)
        k = dati.decode("utf-8").count(MARCATORE)
        if k:
            residui.append("%s (%d)" % (n, k))
    esito("P19", "Nessun segnaposto '%s' residuo nei file nuovi" % MARCATORE, not residui, ", ".join(residui))
    esito("P20", "File nuovi in UTF-8 senza BOM, fine riga LF, riga finale presente", not forma, "; ".join(forma[:6]) or "%d file nuovi" % len(nuovi))
    amb = contenuti.get("references/ambiente-cowork.md", b"").decode("utf-8", "replace")
    non_trattati = [c for c in mf.get("codici_da_trattare", []) if ("[%s]" % c) not in amb]
    esito("P21", "Ogni rilievo CRITICO o ADATTAMENTO è trattato in references/ambiente-cowork.md", not non_trattati,
          ", ".join(non_trattati) or "%d rilievi trattati" % len(mf.get("codici_da_trattare", [])))

    with tempfile.TemporaryDirectory(prefix="verifica-post-") as tmp:
        radice = os.path.join(tmp, nome)
        for n, dati in contenuti.items():
            p = os.path.join(radice, n)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(dati)
        # Confronto con la cartella del pacchetto
        su_disco = {f: sha256_file(os.path.join(lavoro, "pacchetto", nome, f)) for f in elenca_file(os.path.join(lavoro, "pacchetto", nome))[0]}
        estratti = {n: sha256_bytes(dt) for n, dt in contenuti.items()}
        esito("P22", "Lo zip estratto coincide con la cartella del pacchetto", su_disco == estratti, "%d file" % len(estratti))
        md = [n for n in contenuti if n.lower().endswith(".md")]
        rotti_nuovi = sorted(collegamenti_rotti(radice, [n for n in md if n in nuovi]))
        esito("P23", "I collegamenti relativi dei file nuovi si risolvono nel pacchetto", not rotti_nuovi, "; ".join(rotti_nuovi[:6]))
        citati = set()
        for n in nuovi:
            if n.endswith(".md") and n != "MANIFEST.md":
                for mm in re.finditer(r"`((?:references|scripts|assets)/[A-Za-z0-9_./-]+|[A-Za-z0-9_-]+\.md)`", contenuti[n].decode("utf-8", "replace")):
                    citati.add((n, mm.group(1)))
        inesistenti = sorted("%s cita %s" % (n, c) for n, c in citati if c not in contenuti and not os.path.isdir(os.path.join(radice, c))
                             and c not in ("SKILL.md", "rapporto-pre.md", "rapporto-post.md", "STATUS.md", "CHANGELOG.md"))
        esito("P24", "I percorsi citati tra apici inversi nei file nuovi esistono nel pacchetto", not inesistenti, "; ".join(inesistenti[:6]))
        # Collegamenti dei file di origine: nessun peggioramento
        inverso = {m["pacchetto"]: m["origine"] for m in mf["mappa"]}
        rotti_post = collegamenti_rotti(radice, [n for n in md if n in riprodotti])
        rotti_pre = set(pre.get("collegamenti_rotti") or [])
        peggiorati = []
        for r in sorted(rotti_post):
            f, _s, resto = r.partition(" -> ")
            if "%s -> %s" % (inverso.get(f, f), resto) not in rotti_pre:
                peggiorati.append(r)
        esito("P25", "Nessun collegamento dei file di origine si è rotto con la conversione", not peggiorati,
              "; ".join(peggiorati[:6]) or "non risolti prima %d, dopo %d" % (len(rotti_pre), len(rotti_post)))
        trovati, _h, invisibili, binari = scansiona(radice, nuovi)
        gravi = [c for c in ("C01", "C02", "C03") if c in trovati]
        esito("P26", "I file nuovi non contengono esecuzioni dirette da rete, formule di manipolazione o accessi a credenziali",
              not gravi and not invisibili and not binari,
              "; ".join(["%s: %s" % (c, trovati[c]["evidenze"][0]) for c in gravi] + invisibili[:3] + ["binario: " + b[0] for b in binari[:3]]))
        sint = sintassi_script(radice, nuovi)
        esito("P27", "Gli script nuovi superano il controllo di sola sintassi", not sint, "; ".join(sint[:6]))
    sha_file = zip_path + ".sha256"
    ok = os.path.isfile(sha_file) and open(sha_file, encoding="utf-8").read().split()[0] == sha256_file(zip_path)
    esito("P28", "Il file .sha256 corrisponde allo zip", ok, sha256_file(zip_path))
    mb = os.path.getsize(zip_path) / 1048576
    esito("P29", "Dimensione dello zip entro la soglia prudenziale di %d MB" % SOGLIA_ZIP_MB, mb <= SOGLIA_ZIP_MB, "%.2f MB" % mb)
    try:
        import yaml  # type: ignore # noqa: F401
        esito("P30", "Intestazione riletta con un lettore YAML completo", err is None, "PyYAML disponibile")
    except ImportError:
        controlli.append({"codice": "P30", "titolo": "Intestazione riletta con un lettore YAML completo", "esito": "NON ESEGUITO",
                          "dettaglio": "PyYAML non disponibile: usato il lettore ridotto dello strumento"})
    confronto = {"file_origine": len(pre["inventario"]), "file_riprodotti": len(mf["mappa"]), "file_nuovi": len(nuovi),
                 "byte_origine": pre["totale_byte"], "byte_pacchetto": sum(len(v) for v in contenuti.values()),
                 "verdetto_pre": pre["verdetto_preliminare"], "sha256_zip": sha256_file(zip_path)}
    return _chiudi_post(lavoro, nome, controlli, pre, confronto)


def _chiudi_post(lavoro, nome, controlli, pre, confronto):
    falliti = [c for c in controlli if c["esito"] == "NON SUPERATO"]
    non_eseguiti = [c for c in controlli if c["esito"] == "NON ESEGUITO"]
    conforme = not falliti
    scrivi_json(os.path.join(lavoro, "rapporto-post.json"), {"strumento": "converti_skill.py " + VERSIONE, "data": oggi(), "skill": nome,
                                                              "esito": "CONFORME" if conforme else "NON_CONFORME", "controlli": controlli, "confronto": confronto})
    r = ["# Rapporto dei controlli dopo la conversione", "", "| Campo | Valore |", "|---|---|", "| Skill | `%s` |" % nome,
         "| Data della verifica | %s |" % oggi(),
         "| Controlli | %d superati, %d non superati, %d non eseguiti |" % (len(controlli) - len(falliti) - len(non_eseguiti), len(falliti), len(non_eseguiti)),
         "| Esito | **%s** |" % ("CONFORME" if conforme else "NON CONFORME"), ""]
    if confronto:
        r += ["## Confronto tra origine e pacchetto", "", "| Grandezza | Valore |", "|---|---:|",
              "| File nell'origine | %d |" % confronto["file_origine"], "| File riprodotti nel pacchetto | %d |" % confronto["file_riprodotti"],
              "| File nuovi dell'adattamento | %d |" % confronto["file_nuovi"], "| Byte dell'origine | %d |" % confronto["byte_origine"],
              "| Byte del pacchetto | %d |" % confronto["byte_pacchetto"], "", "SHA-256 dello zip: `%s`" % confronto["sha256_zip"], ""]
    r += ["## Controlli", "", "| Codice | Controllo | Esito | Dettaglio |", "|---|---|---|---|"]
    r += ["| %s | %s | %s | %s |" % (c["codice"], c["titolo"], c["esito"], (c["dettaglio"] or "").replace("|", "/")[:300]) for c in controlli]
    r += ["", "I controlli sono meccanici: accertano forma, integrità e completezza del pacchetto. Non accertano che la skill convertita "
          "funzioni in una sessione Cowork reale, cosa che richiede una prova d'uso dopo l'installazione.", ""]
    scrivi_testo(os.path.join(lavoro, "rapporto-post.md"), "\n".join(r))
    consegna = os.path.join(lavoro, "consegna")
    if os.path.isdir(consegna):
        for n in ("rapporto-pre.md", "rapporto-post.md"):
            if os.path.isfile(os.path.join(lavoro, n)):
                shutil.copyfile(os.path.join(lavoro, n), os.path.join(consegna, n))
    print("ESITO=%s" % ("CONFORME" if conforme else "NON_CONFORME"))
    print("SUPERATI=%d" % (len(controlli) - len(falliti) - len(non_eseguiti)))
    print("NON_SUPERATI=%d" % len(falliti))
    print("NON_ESEGUITI=%d" % len(non_eseguiti))
    for c in falliti:
        print("- %s %s: %s" % (c["codice"], c["titolo"], c["dettaglio"][:300]))
    print("RAPPORTO=%s" % os.path.join(lavoro, "rapporto-post.md"))
    sys.exit(0 if conforme else 2)


# ----------------------------------------------------------------------------- riga di comando
def main():
    p = argparse.ArgumentParser(description="Ricerca, verifica di convertibilità e conversione di skill per Cowork.")
    p.add_argument("--version", action="version", version=VERSIONE)
    s = p.add_subparsers(dest="comando", required=True)

    c = s.add_parser("cerca", help="interroga l'indice di skills.sh")
    c.add_argument("query", nargs="+")
    c.add_argument("--owner", help="limita la ricerca a un proprietario GitHub")
    c.add_argument("--limite", type=int, default=15)
    c.add_argument("--json", action="store_true")
    c.set_defaults(f=cmd_cerca)

    c = s.add_parser("preleva", help="acquisisce la skill in una cartella di quarantena")
    c.add_argument("origine", help="proprietario/repository[@skill], indirizzo https di un repository git, cartella locale o archivio zip locale")
    c.add_argument("--skill", help="nome della skill, se il repository ne contiene più d'una")
    c.add_argument("--ramo", help="ramo o etichetta da acquisire")
    c.add_argument("--lavoro", required=True, help="cartella di lavoro, fuori dalla cartella della skill")
    c.add_argument("--url-origine", help="per cartelle e zip locali: indirizzo del repository da cui provengono")
    c.add_argument("--commit-origine", help="per cartelle e zip locali: commit o versione da cui provengono")
    c.add_argument("--installazioni", type=int, help="numero di installazioni letto su skills.sh, per la provenienza")
    c.add_argument("--sovrascrivi", action="store_true")
    c.set_defaults(f=cmd_preleva)

    c = s.add_parser("verifica-pre", help="controlli prima della conversione")
    c.add_argument("--lavoro", required=True)
    c.add_argument("--nome", help="nome di destinazione, se diverso da quello di origine")
    c.add_argument("--skill-installate", help="nomi delle skill già installate, separati da virgola")
    c.set_defaults(f=cmd_verifica_pre)

    c = s.add_parser("prepara", help="costruisce l'ossatura del pacchetto")
    c.add_argument("--lavoro", required=True)
    c.add_argument("--nome")
    c.add_argument("--versione", default="1.0")
    c.add_argument("--motivazione", help="obbligatoria con verdetto DA_VALUTARE")
    c.add_argument("--includi", action="append", help="file del repository da aggiungere: ORIGINE[:DESTINAZIONE]")
    c.add_argument("--sovrascrivi", action="store_true")
    c.set_defaults(f=cmd_prepara)

    c = s.add_parser("confeziona", help="genera MANIFEST.md, zip e .sha256")
    c.add_argument("--lavoro", required=True)
    c.set_defaults(f=cmd_confeziona)

    c = s.add_parser("verifica-post", help="controlli dopo la conversione")
    c.add_argument("--lavoro", required=True)
    c.set_defaults(f=cmd_verifica_post)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
