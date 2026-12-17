"""Aggiornamento di Claude Bridge da file, con verifica delle impronte, e invio
dell'aggiornamento al PC abbinato.

File ammessi: ClaudeBridge.exe, cbridge.exe (eseguibili) e ClaudeBridge-<versione>-setup.py
(installer). Ogni file viene verificato con SHA256SUMS.txt (se dato) prima di qualunque
modifica. Gli eseguibili in uso non si possono sovrascrivere su Windows ma si possono
rinominare: il vecchio diventa <nome>.old e il nuovo prende il suo posto; il programma va
poi riavviato.

Un aggiornamento ricevuto dal PC abbinato (PUT /v1/update, firmato con il segreto della
coppia) resta in <dati>/updates/incoming e viene solo proposto: lo installa l'utente.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import launch
from .common import CBError, load_json, save_json, sha256_file
from .config import Config

EXE_NAMES = (launch.GUI_EXE, launch.CLI_EXE)
SETUP_RE = re.compile(r"^ClaudeBridge-(\d+\.\d+\.\d+)-setup\.py$")
MAX_UPDATE = 200 * 1024 * 1024


def allowed_name(name: str) -> bool:
    return name in EXE_NAMES or bool(SETUP_RE.match(name))


def read_sums(path: Path) -> Dict[str, str]:
    """Legge un file SHA256SUMS ("<hex>  nome" oppure "<hex> *nome")."""
    out: Dict[str, str] = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$", line)
        if m:
            out[Path(m.group(2).replace("\\", "/")).name] = m.group(1).lower()
    return out


def check_files(files: List[Path], sums: Optional[Path]) -> List[Dict[str, Any]]:
    """Verifica nome e impronta di ogni file; solleva CBError al primo problema."""
    table = read_sums(sums) if sums else {}
    out = []
    for f in files:
        if not f.is_file():
            raise CBError(f"{f} non esiste")
        if not allowed_name(f.name):
            raise CBError(f"{f.name}: file non riconosciuto (ammessi {', '.join(EXE_NAMES)} e "
                          "ClaudeBridge-<versione>-setup.py)")
        h = sha256_file(f)
        if sums:
            want = table.get(f.name)
            if not want:
                raise CBError(f"{f.name} non compare in {sums.name}")
            if want != h:
                raise CBError(f"{f.name}: impronta diversa da {sums.name} (file danneggiato o "
                              "non originale); aggiornamento annullato")
        m = SETUP_RE.match(f.name)
        out.append({"path": f, "name": f.name, "sha": h, "size": f.stat().st_size,
                    "verified": bool(sums), "version": m.group(1) if m else ""})
    return out


def _python() -> Optional[str]:
    if not launch.frozen():
        return sys.executable
    return shutil.which("py") or shutil.which("python") or shutil.which("python3")


def install(items: List[Dict[str, Any]], target: Optional[Path] = None) -> List[str]:
    """Applica l'aggiornamento. Restituisce le righe di esito."""
    msgs: List[str] = []
    exes = [i for i in items if i["name"] in EXE_NAMES]
    setups = [i for i in items if i["name"] not in EXE_NAMES]
    if exes:
        if target is None:
            if not launch.frozen():
                raise CBError("questo PC usa la versione Python: aggiornarlo con l'installer "
                              "ClaudeBridge-<versione>-setup.py, oppure indicare con --target "
                              "la cartella degli eseguibili")
            target = Path(sys.executable).resolve().parent
        target.mkdir(parents=True, exist_ok=True)
        for i in exes:
            dest = target / i["name"]
            old = dest.with_name(dest.name + ".old")
            if dest.exists():
                if old.exists():
                    try:
                        old.unlink()
                    except OSError:
                        old = dest.with_name(f"{dest.name}.{int(time.time())}.old")
                dest.replace(old)  # su Windows un exe in uso si puo' rinominare
            try:
                shutil.copyfile(str(i["path"]), str(dest))
                if sha256_file(dest) != i["sha"]:
                    raise CBError(f"{dest}: copia non integra")
            except BaseException:
                if old.exists() and not dest.exists():
                    old.replace(dest)
                raise
            msgs.append(f"{dest} aggiornato (precedente conservato come {old.name})")
        msgs.append("Chiudere e riaprire Claude Bridge per usare la nuova versione.")
    for i in setups:
        py = _python()
        if not py:
            raise CBError("Python non trovato: avviare a mano l'installer "
                          f"{i['path']} con doppio clic")
        r = subprocess.run([py, str(i["path"]), "--verify"], capture_output=True, text=True)
        if r.returncode != 0:
            raise CBError(f"{i['name']}: verifica interna fallita: {(r.stderr or r.stdout).strip()}")
        r = subprocess.run([py, str(i["path"]), "--silent", "--no-launch"],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise CBError(f"{i['name']}: installazione fallita: {(r.stderr or r.stdout).strip()}")
        msgs.append(f"Installata la versione {i['version']} con {i['name']}. Chiudere e "
                    "riaprire Claude Bridge.")
    return msgs


# ---------------------------------------------------------------------- #
# Aggiornamenti ricevuti dal PC abbinato
# ---------------------------------------------------------------------- #
def incoming_dir(cfg: Config) -> Path:
    return cfg.home / "updates" / "incoming"


def _index_path(cfg: Config) -> Path:
    return incoming_dir(cfg) / "index.json"


def pending(cfg: Config) -> List[Dict[str, Any]]:
    idx = load_json(_index_path(cfg), {}) or {}
    out = []
    for name, v in sorted(idx.items()):
        p = incoming_dir(cfg) / name
        if p.exists():
            out.append(dict(v, name=name, path=str(p)))
    return out


def store_incoming(cfg: Config, name: str, tmp: Path, sha: str, sender: str) -> None:
    """Chiamata dal server dopo aver ricevuto e verificato il file."""
    if not allowed_name(name):
        raise CBError(f"nome di file non ammesso: {name}")
    d = incoming_dir(cfg)
    d.mkdir(parents=True, exist_ok=True)
    if sha256_file(tmp) != sha:
        raise CBError("impronta del file ricevuto non corrispondente")
    tmp.replace(d / name)
    idx = load_json(_index_path(cfg), {}) or {}
    m = SETUP_RE.match(name)
    idx[name] = {"sha": sha, "from": sender, "time": time.time(),
                 "size": (d / name).stat().st_size, "version": m.group(1) if m else ""}
    save_json(_index_path(cfg), idx)


def clear_pending(cfg: Config) -> None:
    for i in pending(cfg):
        try:
            Path(i["path"]).unlink()
        except OSError:
            pass
    try:
        _index_path(cfg).unlink()
    except OSError:
        pass


def install_pending(cfg: Config) -> List[str]:
    items = pending(cfg)
    if not items:
        return ["Nessun aggiornamento ricevuto."]
    checked = []
    for i in items:
        p = Path(i["path"])
        if sha256_file(p) != i["sha"]:
            raise CBError(f"{p.name}: impronta cambiata dopo la ricezione; aggiornamento annullato")
        checked.append({"path": p, "name": p.name, "sha": i["sha"], "size": i["size"],
                        "verified": True, "version": i.get("version", "")})
    msgs = install(checked)
    clear_pending(cfg)
    return msgs


def send(cfg: Config, peer_name: str, items: List[Dict[str, Any]]) -> List[str]:
    from .engine import connect
    rp, info = connect(cfg, peer_name)
    msgs = []
    try:
        for i in items:
            rp.send_update(i["name"], Path(i["path"]), i["sha"], i["size"])
            msgs.append(f"{i['name']} inviato a {peer_name}")
    finally:
        rp.close()
    msgs.append(f"{peer_name} lo proporra' all'avvio di Claude Bridge (oppure: "
                "`cbridge update --install-pending` su quel PC).")
    return msgs


def describe_pending(items: List[Dict[str, Any]]) -> str:
    return "; ".join(f"{i['name']} da {i.get('from', '?')}"
                     + (f" (versione {i['version']})" if i.get("version") else "")
                     for i in items)


def to_json(items: List[Dict[str, Any]]) -> str:
    return json.dumps([{k: (str(v) if isinstance(v, Path) else v) for k, v in i.items()}
                       for i in items], ensure_ascii=False, indent=2)
