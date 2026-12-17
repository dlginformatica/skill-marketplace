"""Diagnosi: controlla in un colpo solo cio' che di solito impedisce a Claude Bridge di
funzionare e, per ogni problema, dice il rimedio.

Ogni controllo restituisce una voce {"area", "esito", "testo", "rimedio"} con esito
"ok", "attenzione", "errore" oppure "info". Nessun controllo modifica qualcosa.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import socket
import ssl
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from . import __version__
from .common import CBError, human_bytes
from .config import Config

Check = Dict[str, str]
OK, WARN, ERR, INFO = "ok", "attenzione", "errore", "info"
SKEW_WARN = 120.0          # secondi di differenza di orologio oltre cui avvisare
SKEW_ERR = 280.0           # le firme valgono 300 s: oltre questo valore i sync falliscono
DISK_WARN = 1024 ** 3      # 1 GiB liberi


def _c(area: str, esito: str, testo: str, rimedio: str = "") -> Check:
    return {"area": area, "esito": esito, "testo": testo, "rimedio": rimedio}


def _own_fingerprint(cfg: Config) -> str:
    from .tlsgen import fingerprint_of_pem
    p = Path(cfg.data["server"]["tls"]["cert"])
    return fingerprint_of_pem(p) if p.exists() else ""


def check_config(cfg: Config) -> List[Check]:
    out = [_c("configurazione", OK, f"questo PC: {cfg.machine}, Claude Bridge {__version__}, "
              f"Python {sys.version.split()[0]}, dati in {cfg.home}")]
    if not cfg.data.get("secret"):
        out.append(_c("configurazione", ERR, "segreto mancante",
                      "eseguire `cbridge init`"))
    return out


def check_tls(cfg: Config) -> List[Check]:
    tls = cfg.data["server"]["tls"]
    if not tls.get("enabled", True):
        return [_c("certificato", WARN, "TLS disattivato: i dati viaggiano in chiaro",
                   "riattivare TLS (server.tls.enabled = true) e rifare l'abbinamento")]
    cert, key = Path(tls["cert"]), Path(tls["key"])
    if not cert.exists() or not key.exists():
        return [_c("certificato", ERR, "certificato TLS assente",
                   "eseguire `cbridge init` (o `cbridge tls --regenerate`, poi rifare "
                   "l'abbinamento)")]
    return [_c("certificato", OK, f"impronta {_own_fingerprint(cfg)[:16]}…")]


def _probe_local(port: int, timeout: float = 2.0) -> Optional[str]:
    """Impronta del certificato presentato da chi ascolta su localhost:port ('' senza TLS).

    None se nessuno ascolta.
    """
    try:
        raw = socket.create_connection(("127.0.0.1", port), timeout=timeout)
    except OSError:
        return None
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        with ctx.wrap_socket(raw, server_hostname="localhost") as s:
            der = s.getpeercert(binary_form=True) or b""
            return hashlib.sha256(der).hexdigest()
    except (OSError, ssl.SSLError):
        raw.close()
        return ""


def check_server(cfg: Config) -> List[Check]:
    port = int(cfg.data["server"]["port"])
    fp = _probe_local(port)
    if fp is None:
        return [_c("server", WARN, f"nessun server in ascolto sulla porta {port}: l'altro PC "
                   "non puo' raggiungere questo",
                   "avviare Claude Bridge (pulsante «Avvia server», oppure `cbridge run`) o "
                   "attivare l'avvio automatico (`cbridge service install`)")]
    mine = _own_fingerprint(cfg)
    if mine and fp == mine:
        return [_c("server", OK, f"in ascolto sulla porta {port} con il certificato di "
                   "questo PC")]
    return [_c("server", ERR, f"la porta {port} e' occupata da un altro programma (o da "
               "un'altra installazione di Claude Bridge con un certificato diverso)",
               "chiudere l'altro programma, oppure cambiare porta in configurazione "
               "(server.port) e comunicare il nuovo indirizzo all'altro PC")]


def check_firewall(cfg: Config,
                   run: Callable[..., Any] = subprocess.run) -> List[Check]:
    if sys.platform != "win32":
        return [_c("firewall", INFO, "controllo del firewall disponibile solo su Windows")]
    port = int(cfg.data["server"]["port"])
    try:
        r = run(["netsh", "advfirewall", "firewall", "show", "rule", "name=all", "dir=in",
                 "verbose"],
                capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return [_c("firewall", INFO, "impossibile interrogare il firewall di Windows")]
    text = r.stdout or ""
    found = False
    for block in re.split(r"\r?\n\s*\r?\n", text):
        low = block.lower()
        if not ("claude" in low or "cbridge" in low or re.search(rf"\b{port}\b", low)):
            continue
        enabled = any(("enabled" in ln or "abilitat" in ln) and
                      ("yes" in ln or "s\u00ec" in ln or ": si" in ln)
                      for ln in low.splitlines())
        allow = "allow" in low or "consenti" in low
        if enabled and allow:
            found = True
            break
    if found:
        return [_c("firewall", OK, "trovata una regola in ingresso che consente Claude Bridge "
                   f"o la porta {port}")]
    rule = (f'netsh advfirewall firewall add rule name="Claude Bridge {port}" dir=in '
            f'action=allow protocol=TCP localport={port} profile=private')
    rule_udp = ('netsh advfirewall firewall add rule name="Claude Bridge ricerca" dir=in '
                f'action=allow protocol=UDP localport={port} profile=private')
    return [_c("firewall", WARN, "nessuna regola in ingresso trovata per Claude Bridge: "
               "Windows potrebbe bloccare le connessioni dall'altro PC",
               "consentire l'accesso quando Windows lo chiede, oppure in un prompt dei "
               f"comandi come amministratore: {rule} e {rule_udp}")]


def check_network(cfg: Config) -> List[Check]:
    from . import tailnet
    from .cli import _local_ips
    ips = _local_ips()
    out = [_c("rete", INFO if ips else WARN,
              "indirizzi di questo PC: " + (", ".join(ips) if ips else "nessuno trovato"),
              "" if ips else "verificare la connessione di rete")]
    ip, name = tailnet.info(refresh=True)
    if ip:
        out.append(_c("tailscale", OK, f"Tailscale attivo: {ip}" + (f" ({name})" if name else "")))
    else:
        out.append(_c("tailscale", INFO, "Tailscale non attivo: i PC si raggiungono solo "
                      "sulla stessa rete locale",
                      "per PC su reti diverse installare Tailscale su entrambi"))
    return out


def check_autostart(run: Callable[..., Any] = subprocess.run) -> List[Check]:
    from .service import TASK
    if sys.platform != "win32":
        return [_c("avvio automatico", INFO, "verificare con `crontab -l`")]
    try:
        r = run(["schtasks", "/Query", "/TN", TASK], capture_output=True, text=True,
                timeout=20)
    except (OSError, subprocess.SubprocessError):
        return [_c("avvio automatico", INFO, "impossibile interrogare l'Utilita' di "
                   "pianificazione")]
    if r.returncode == 0:
        return [_c("avvio automatico", OK, "attivo: Claude Bridge parte a ogni accesso")]
    return [_c("avvio automatico", WARN, "non attivo: dopo un riavvio l'altro PC non trova "
               "questo finche' Claude Bridge non viene aperto",
               "`cbridge service install` oppure la casella «Avvio automatico» nella finestra")]


def check_peers(cfg: Config, connect: Optional[Callable[..., Any]] = None) -> List[Check]:
    from .engine import connect as _connect, version_gap
    connect = connect or _connect
    out: List[Check] = []
    if not cfg.data["peers"]:
        return [_c("PC abbinati", WARN, "nessun PC abbinato",
                   "abbinare l'altro PC (scheda «Altro PC» o `cbridge connect IP`)")]
    for n in sorted(cfg.data["peers"]):
        p = cfg.data["peers"][n]
        if not p.get("url"):
            out.append(_c(f"PC {n}", INFO, "solo client: si collega lui a questo PC"))
            continue
        t0 = time.time()
        try:
            rp, info = connect(cfg, n)
            rp.close()
        except CBError as exc:
            from .errors import explain
            ex = explain(str(exc))
            cause, fix = ex if ex else (str(exc), "eseguire `cbridge peers --locate "
                                        f"{n}` oppure verificare che l'altro PC sia acceso")
            out.append(_c(f"PC {n}", ERR, f"non raggiungibile a {p.get('url')}: {cause}", fix))
            continue
        t1 = time.time()
        gap = version_gap(__version__, str(info.get("version", "")))
        out.append(_c(f"PC {n}", WARN if gap else OK,
                      f"in linea a {p.get('url')}, versione {info.get('version')}, "
                      f"risposta in {int((t1 - t0) * 1000)} ms" + (f"; {gap}" if gap else ""),
                      "aggiornare il PC con la versione piu' vecchia (`cbridge update`)"
                      if gap else ""))
        if "time" in info:
            skew = float(info["time"]) - (t0 + t1) / 2
            if abs(skew) >= SKEW_WARN:
                out.append(_c(f"PC {n}", ERR if abs(skew) >= SKEW_ERR else WARN,
                              f"orologio diverso di {int(abs(skew))} s",
                              "attivare «Imposta automaticamente l'ora» su entrambi i PC: "
                              "oltre 5 minuti di differenza le richieste vengono rifiutate"))
    return out


def _dir_size(p: Path) -> int:
    tot = 0
    if p.exists():
        for f in p.rglob("*"):
            try:
                if f.is_file():
                    tot += f.stat().st_size
            except OSError:
                pass
    return tot


def check_disk(cfg: Config) -> List[Check]:
    out: List[Check] = []
    seen = set()
    places = [cfg.home] + [Path(cfg.project(n)["path"]).expanduser()
                           for n in cfg.data["projects"]]
    for p in places:
        q = p
        while not q.exists() and q.parent != q:
            q = q.parent
        try:
            du = shutil.disk_usage(str(q))
        except OSError:
            continue
        dev = getattr(q.stat(), "st_dev", str(q.anchor))
        if dev in seen:
            continue
        seen.add(dev)
        out.append(_c("disco", WARN if du.free < DISK_WARN else OK,
                      f"{q.anchor or q}: liberi {human_bytes(du.free)} su {human_bytes(du.total)}",
                      "liberare spazio: i file in arrivo vengono prima scritti accanto a quelli "
                      "esistenti" if du.free < DISK_WARN else ""))
    part = _dir_size(cfg.home / "partial")
    if part:
        out.append(_c("disco", INFO, f"trasferimenti interrotti in attesa di ripresa: "
                      f"{human_bytes(part)} in {cfg.home / 'partial'}",
                      "si riprendono al prossimo sync; la cartella si puo' svuotare se il "
                      "file non serve piu'"))
    return out


def check_claude(cfg: Config) -> List[Check]:
    out: List[Check] = []
    cd, cj = cfg.claude_dir, cfg.claude_json
    out.append(_c("Claude Code", OK if cd.exists() else WARN,
                  f"cartella {cd} " + ("presente" if cd.exists() else "assente"),
                  "" if cd.exists() else "installare e avviare Claude Code almeno una volta, "
                  "oppure indicare la cartella in configurazione (claude.config_dir)"))
    out.append(_c("Claude Code", OK if cj.exists() else INFO,
                  f"file {cj} " + ("presente" if cj.exists() else "assente")))
    from .envcheck import format_warnings
    for w in format_warnings(cfg):
        out.append(_c("Claude Code", WARN, w,
                      "il confronto degli ambienti per questo file non e' affidabile: "
                      "aggiornare Claude Bridge"))
    if sys.platform == "win32":
        try:
            import winreg  # type: ignore[import-not-found]
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"SYSTEM\CurrentControlSet\Control\FileSystem") as k:
                lp_on = int(winreg.QueryValueEx(k, "LongPathsEnabled")[0]) == 1
        except OSError:
            lp_on = False
        out.append(_c("Windows", OK if lp_on else INFO,
                      "percorsi lunghi (oltre 260 caratteri) " +
                      ("attivi" if lp_on else "non attivi"),
                      "" if lp_on else "se un progetto ha percorsi molto lunghi: attivare "
                      "LongPathsEnabled (Criteri di gruppo o registro, serve amministratore)"))
    from .tools import claude_command
    exe = claude_command()
    out.append(_c("Claude Code", OK if exe else INFO,
                  f"comando `claude`: {exe}" if exe else "comando `claude` non trovato nel PATH",
                  "" if exe else "serve solo per il pulsante «Apri in Claude Code»"))
    return out


def check_projects(cfg: Config) -> List[Check]:
    from . import schedule
    out: List[Check] = []
    if not cfg.data["projects"]:
        out.append(_c("progetti", INFO, "nessun progetto configurato",
                      "aggiungerne uno dalla scheda «Progetti» (elenco dei progetti trovati)"))
    for n in sorted(cfg.data["projects"]):
        p = Path(cfg.project(n)["path"]).expanduser()
        if not p.exists():
            out.append(_c(f"progetto {n}", ERR, f"la cartella {p} non esiste",
                          "ricrearla, oppure correggere il percorso (`cbridge project set`) "
                          "o rimuovere il progetto"))
        elif not p.is_dir():
            out.append(_c(f"progetto {n}", ERR, f"{p} non e' una cartella"))
        else:
            out.append(_c(f"progetto {n}", OK, str(p)))
    out.append(_c("sync continuo", INFO, schedule.describe(cfg)))
    return out


ALL = ("config", "tls", "server", "firewall", "network", "autostart", "peers", "disk",
       "claude", "projects")


def run(cfg: Config, skip: tuple = ()) -> List[Check]:
    funcs = {"config": check_config, "tls": check_tls, "server": check_server,
             "firewall": check_firewall, "network": check_network,
             "autostart": lambda c: check_autostart(), "peers": check_peers,
             "disk": check_disk, "claude": check_claude, "projects": check_projects}
    out: List[Check] = []
    for k in ALL:
        if k in skip:
            continue
        try:
            out.extend(funcs[k](cfg))
        except Exception as exc:  # noqa: BLE001 - un controllo guasto non ferma gli altri
            out.append(_c(k, INFO, f"controllo non eseguito: {exc}"))
    return out


def summary(checks: List[Check]) -> str:
    n_err = sum(1 for c in checks if c["esito"] == ERR)
    n_warn = sum(1 for c in checks if c["esito"] == WARN)
    if not n_err and not n_warn:
        return "Nessun problema trovato."
    return f"Problemi: {n_err} errori, {n_warn} avvisi."


def lines(checks: List[Check]) -> List[str]:
    mark = {OK: "[ok]  ", WARN: "[!]   ", ERR: "[ERR] ", INFO: "[i]   "}
    out = []
    for c in checks:
        out.append(f"{mark.get(c['esito'], '      ')}{c['area']}: {c['testo']}")
        if c.get("rimedio"):
            out.append(f"        rimedio: {c['rimedio']}")
    out.append(summary(checks))
    return out
