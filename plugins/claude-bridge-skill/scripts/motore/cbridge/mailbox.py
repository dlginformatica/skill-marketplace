"""Casella postale su cartella condivisa (dalla 4.0): scambio senza collegamento diretto.

Quando i due PC non possono parlarsi (nessuna rete comune, niente Tailscale), il progetto
viaggia come pacchetto firmato attraverso una cartella che entrambi vedono: una cartella
di OneDrive, Google Drive, Dropbox, una chiavetta USB o una cartella di rete.

  cbridge mailbox set <cartella> [--peer PC]   imposta la cartella condivisa
  cbridge mailbox send <progetto> [--peer PC]  deposita un pacchetto per il PC abbinato
  cbridge mailbox list                         pacchetti in arrivo per questo PC
  cbridge mailbox receive [--tutti] [--tieni]  verifica e applica i pacchetti in arrivo

Il pacchetto e' un'esportazione di Claude Bridge (zip con le impronte SHA-256 di ogni
elemento, forma canonica dei percorsi) accompagnata da una busta `.cbmail.json` con
mittente, destinatario, progetto e firma HMAC-SHA256 calcolata con il segreto della
coppia di PC: un pacchetto alterato o depositato da altri viene rifiutato.

LIMITE DICHIARATO: il pacchetto e' firmato ma NON cifrato (Claude Bridge usa solo la
libreria standard di Python, che non offre cifratura simmetrica). Chi ha accesso alla
cartella condivisa - incluso il fornitore del servizio cloud - puo' leggerne il
contenuto. Per progetti riservati usare il collegamento diretto o una cartella cifrata.

Ricezione: se il progetto non esiste su questo PC viene creato; se esiste, il contenuto
del pacchetto viene UNITO al progetto locale con il modulo di unione (nessun file locale
viene sovrascritto: le versioni diverse diventano copie di conflitto), dopo un punto di
ripristino.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import shutil
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from .common import CBError, log, now_iso, sha256_file
from .config import Config, safe_name

SUFFIX = ".cbmail.json"
FORMAT = "cbridge-mailbox/1"


def folder(cfg: Config, override: Optional[str] = None) -> Path:
    f = override or cfg.data.get("mailbox", {}).get("folder") or ""
    if not f:
        raise CBError("cartella della casella non impostata: `cbridge mailbox set <cartella>`")
    p = Path(f).expanduser()
    if not p.is_dir():
        raise CBError(f"cartella della casella non trovata: {p}")
    return p


def _sign(key: bytes, env: Dict[str, Any]) -> str:
    body = json.dumps({k: v for k, v in env.items() if k != "sig" and not k.startswith("_")},
                      sort_keys=True,
                      ensure_ascii=False).encode("utf-8")
    return hmac.new(key, body, hashlib.sha256).hexdigest()


def _peer_machine(cfg: Config, peer: str) -> str:
    p = cfg.peer(peer)
    return str(p.get("machine") or peer)


def send(cfg: Config, project: str, peer: str, where: Optional[str] = None
         ) -> Dict[str, Any]:
    from .tools import export_project
    box = folder(cfg, where)
    to = _peer_machine(cfg, peer)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    base = f"{safe_name(cfg.machine)}-a-{safe_name(to)}-{safe_name(project)}-{stamp}"
    n = 2
    while (box / (base + ".zip")).exists() or (box / (base + SUFFIX)).exists():
        base = base.rsplit("~", 1)[0] + f"~{n}"
        n += 1
    tmp = cfg.home / "mailbox-out" / (base + ".zip")
    res = export_project(cfg, project, str(tmp))
    dest = box / (base + ".zip")
    part = dest.with_name(dest.name + ".part")
    shutil.copyfile(res["path"], part)
    part.replace(dest)
    try:
        Path(res["path"]).unlink()
    except OSError:
        pass
    env = {"format": FORMAT, "from": cfg.machine, "to": to, "project": project,
           "time": now_iso(), "file": dest.name, "sha256": sha256_file(dest),
           "bytes": dest.stat().st_size, "items": res["items"]}
    env["sig"] = _sign(cfg.secret_for(peer), env)
    (box / (base + SUFFIX)).write_text(json.dumps(env, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
    log(f"casella: depositato {dest.name} per {to}")
    return env


def _find_peer_by_machine(cfg: Config, machine: str) -> Optional[str]:
    for n, p in cfg.data["peers"].items():
        if n == machine or p.get("machine") == machine:
            return n
    return None


def incoming(cfg: Config, where: Optional[str] = None) -> List[Dict[str, Any]]:
    box = folder(cfg, where)
    out = []
    for f in sorted(box.glob("*" + SUFFIX)):
        try:
            env = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if env.get("format") != FORMAT or env.get("to") != cfg.machine:
            continue
        env["_envelope"] = str(f)
        env["_zip"] = str(box / env.get("file", ""))
        env["_status"] = check(cfg, env)
        out.append(env)
    return out


def check(cfg: Config, env: Dict[str, Any]) -> str:
    """"ok" oppure il motivo del rifiuto."""
    peer = _find_peer_by_machine(cfg, str(env.get("from", "")))
    if peer is None:
        return f"mittente {env.get('from')} non abbinato a questo PC"
    try:
        want = _sign(cfg.secret_for(peer), env)
    except CBError as exc:
        return str(exc)
    if not hmac.compare_digest(want, str(env.get("sig", ""))):
        return "firma non valida (pacchetto alterato o di un altro PC)"
    z = Path(env["_zip"])
    if not z.is_file():
        return "archivio non ancora arrivato nella cartella (sincronizzazione del cloud in corso?)"
    if z.stat().st_size != int(env.get("bytes", -1)) or sha256_file(z) != env.get("sha256"):
        return "archivio incompleto o alterato"
    return "ok"


def receive(cfg: Config, env: Dict[str, Any], keep: bool = False) -> Dict[str, Any]:
    from . import merge as mmod
    from .tools import import_project
    st = check(cfg, env)
    if st != "ok":
        raise CBError(f"pacchetto {env.get('file')} rifiutato: {st}")
    project = str(env["project"])
    if project not in cfg.data["projects"]:
        dest = cfg.projects_root / safe_name(project)
        res = import_project(cfg, env["_zip"], str(dest), project)
        out = {"project": project, "mode": "nuovo", "path": res["path"],
               "written": res["written"], "conflicts": res["conflicts"]}
    else:
        tmp_name = safe_name(f"_casella-{project}-{int(time.time())}")
        tmp_dir = cfg.home / "mailbox-in" / tmp_name
        import_project(cfg, env["_zip"], str(tmp_dir), tmp_name)
        try:
            plan = mmod.merge(cfg, tmp_name, project)
            c = plan.counts()
            out = {"project": project, "mode": "unione", "path": cfg.data["projects"][project]
                   ["path"], "written": sum(c.values()) - c.get("UGUALE", 0),
                   "conflicts": c.get("COPIA", 0), "counts": c}
        finally:
            _drop_temp(cfg, tmp_name, tmp_dir)
    if not keep:
        for p in (env["_zip"], env["_envelope"]):
            try:
                Path(p).unlink()
            except OSError:
                pass
    log(f"casella: ricevuto {env.get('file')} ({out['mode']})")
    return out


def _drop_temp(cfg: Config, name: str, path: Path) -> None:
    from .local import LocalProject
    try:
        hd = LocalProject(cfg, name).history_dir
    except CBError:
        hd = None
    cfg.data["projects"].pop(name, None)
    cfg.save()
    from .paths import encode_project_dir
    for d in (path, hd):
        if d is None or not d.is_dir():
            continue
        # solo la cartella temporanea e la sua storia, mai altro
        if cfg.home in d.parents or d.name == encode_project_dir(str(path)):
            shutil.rmtree(d, ignore_errors=True)
