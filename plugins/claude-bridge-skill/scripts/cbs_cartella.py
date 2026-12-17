"""Punto di scambio su cartella condivisa per claude-bridge-skill (sola libreria standard).

Sostituisce il server HTTP di Claude Bridge quando i due PC non si vedono in rete:
una cartella sincronizzata da OneDrive, Google Drive, Dropbox, una condivisione SMB,
una condivisione raggiungibile via Tailscale o un disco USB fa da «peer». La classe
`FolderRemote` offre la stessa interfaccia di `cbridge.client.RemotePeer` (hello,
create_project, manifest, lock, owner, get, put, delete, env, env_config, catalog,
close), quindi il motore di sync a tre vie di Claude Bridge (`engine.sync_project`)
funziona senza modifiche: conflitti, unione a tre vie dei testi, avanzamento rapido
delle conversazioni, blocco delle cancellazioni di massa, punti di ripristino e
prenotazione restano quelli dell'app.

Struttura della cartella (formato `cbridge-hub/1`):

    <cartella>/claude-bridge-hub/
        hub.json                         nome, formato, prova del segreto (HMAC)
        progetti/<nome>/progetto.json    componenti e ambito, firmato
        progetti/<nome>/log/<PC>.jsonl   operazioni di ciascun PC, righe firmate
        progetti/<nome>/objects/ab/<sha> contenuti canonici per impronta SHA-256
        progetti/<nome>/lock/<PC>.json   blocco cooperativo (best effort)
        ambiente/<PC>.json               profilo e configurazione allineabile, firmati
        catalogo/<PC>.json               elenco dei progetti Claude del PC, firmato
        _cestino/                        oggetti tolti da `cartella pulisci`

Ogni PC scrive solo il proprio registro: la cartella non riceve mai due scritture
dello stesso file da PC diversi, così il client del cloud non genera copie di
conflitto dei file di stato. Lo stato si ricava «piegando» i registri di tutti i
PC in ordine (tempo, PC, sequenza); la piega è deterministica, quindi tutti i PC
vedono lo stesso stato. Se due PC hanno scritto lo stesso file partendo dalla
stessa versione, il secondo diventa una copia di conflitto
`nome.conflict-<PC>-<AAAAMMGG-hhmmss>.est`: nulla si perde.

Sicurezza: il segreto della cartella non viene mai scritto nella cartella; sta solo
nella configurazione di Claude Bridge di ciascun PC (`peers.<nome>.secret`). Le righe
dei registri, i file di progetto, ambiente e catalogo sono firmati con HMAC-SHA256:
una riga alterata o scritta da chi non conosce il segreto viene ignorata e
segnalata. I contenuti NON sono cifrati: chi può leggere la cartella può leggere
i file del progetto e le conversazioni. Usare una cartella privata.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import shutil
import time
from pathlib import Path
from typing import Any, BinaryIO, Callable, Dict, List, Optional, Tuple

from cbridge import PROTOCOL, __version__
from cbridge.client import PeerUnreachable
from cbridge.common import CBError, log
from cbridge.config import Config, safe_name
from cbridge.local import Conflict

FORMAT = "cbridge-hub/1"
HUB_DIR = "claude-bridge-hub"
URL_PREFIX = "cartella:"
LOCK_TTL = 600.0
CHUNK = 1024 * 1024
CODE_PREFIX = "CBH1"


# ---------------------------------------------------------------------- #
# Firma e utilità
# ---------------------------------------------------------------------- #
def _canon(obj: Dict[str, Any]) -> bytes:
    return json.dumps({k: v for k, v in obj.items() if k != "sig"}, sort_keys=True,
                      ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def sign(secret: bytes, obj: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(obj)
    out["sig"] = hmac.new(secret, _canon(obj), hashlib.sha256).hexdigest()
    return out


def verify(secret: bytes, obj: Dict[str, Any]) -> bool:
    sig = obj.get("sig")
    if not isinstance(sig, str):
        return False
    want = hmac.new(secret, _canon(obj), hashlib.sha256).hexdigest()
    return hmac.compare_digest(sig, want)


def hub_check(secret: bytes, name: str) -> str:
    return hmac.new(secret, f"{FORMAT}:{name}".encode("utf-8"), hashlib.sha256).hexdigest()


def encode_code(secret: bytes) -> str:
    raw = base64.b32encode(secret).decode("ascii").rstrip("=")
    groups = [raw[i:i + 4] for i in range(0, len(raw), 4)]
    return CODE_PREFIX + "-" + "-".join(groups)


def decode_code(code: str) -> bytes:
    c = code.strip().upper().replace(" ", "")
    if not c.startswith(CODE_PREFIX + "-"):
        raise CBError("codice della cartella non valido: deve iniziare con " + CODE_PREFIX)
    raw = c[len(CODE_PREFIX) + 1:].replace("-", "")
    raw += "=" * (-len(raw) % 8)
    try:
        return base64.b32decode(raw)
    except (ValueError, base64.binascii.Error) as exc:  # type: ignore[attr-defined]
        raise CBError(f"codice della cartella non valido: {exc}") from exc


def _sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(CHUNK), b""):
            h.update(b)
    return h.hexdigest()


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_bytes(data)
    os.replace(str(tmp), str(path))


def _load_json(p: Path) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _stamp(t: float) -> str:
    return time.strftime("%Y%m%d-%H%M%S", time.localtime(t))


def conflict_name(key: str, machine: str, t: float) -> str:
    """Stesso schema di `cbridge.local.conflict_key`, ma con l'ora dell'operazione:
    il nome è identico su tutti i PC che piegano gli stessi registri."""
    head, _, last = key.rpartition("/")
    stem, dot, ext = last.rpartition(".")
    if not dot or not stem:
        stem, ext = last, ""
    tag = f".conflict-{safe_name(machine)}-{_stamp(t)}"
    name = f"{stem}{tag}.{ext}" if ext else f"{stem}{tag}"
    return f"{head}/{name}" if head else name


def is_folder_peer(cfg: Config, peer_name: str) -> bool:
    p = cfg.data.get("peers", {}).get(peer_name) or {}
    return str(p.get("url", "")).startswith(URL_PREFIX)


def hub_root_of(cfg: Config, peer_name: str) -> Path:
    p = cfg.peer(peer_name)
    return Path(str(p["url"])[len(URL_PREFIX):])


# ---------------------------------------------------------------------- #
# Piega dei registri
# ---------------------------------------------------------------------- #
class Fold:
    """Stato del progetto ricavato dai registri di tutti i PC."""

    def __init__(self) -> None:
        self.items: Dict[str, Dict[str, Any]] = {}
        self.own: Dict[str, Any] = {"owner": "", "epoch": 0}
        self.conflicts: List[str] = []
        self.rejected = 0
        self.bad = 0
        self.machines: Dict[str, float] = {}

    def apply(self, op: Dict[str, Any]) -> None:
        kind = op.get("op")
        by = str(op.get("by", ""))
        t = float(op.get("t", 0))
        self.machines[by] = max(self.machines.get(by, 0.0), t)
        if kind == "own":
            ep = int(op.get("epoch", 0))
            if ep > int(self.own["epoch"]):
                self.own = {"owner": str(op.get("owner", "")), "epoch": ep}
            return
        key = str(op.get("k", ""))
        if not key:
            return
        cur = self.items.get(key, {}).get("h")
        if kind == "put":
            h = op.get("h")
            entry = {"h": h, "s": int(op.get("s", 0)), "m": op.get("m")}
            if cur == op.get("x") or cur == h:
                self.items[key] = entry
            else:
                ck = conflict_name(key, by, t)
                if self.items.get(ck, {}).get("h") != h:
                    self.items[ck] = entry
                    self.conflicts.append(ck)
                self.rejected += 1
        elif kind == "del":
            if cur is None:
                return
            if cur == op.get("x"):
                self.items.pop(key, None)
            else:
                self.rejected += 1  # la cancellazione perde: il contenuto resta


def read_ops(pdir: Path, secret: bytes) -> Tuple[List[Dict[str, Any]], int]:
    ops: Dict[Tuple[str, int], Dict[str, Any]] = {}
    bad = 0
    ldir = pdir / "log"
    if not ldir.is_dir():
        return [], 0
    # anche le eventuali copie di conflitto del cloud (es. «PC (1).jsonl»): le righe
    # duplicate si riconoscono da (PC, sequenza) e si contano una volta sola
    for f in sorted(ldir.glob("*.jsonl")):
        try:
            text = f.read_text(encoding="utf-8")
        except OSError:
            continue
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                op = json.loads(line)
            except ValueError:
                bad += 1
                continue
            if not isinstance(op, dict) or not verify(secret, op):
                bad += 1
                continue
            ops.setdefault((str(op.get("by", "")), int(op.get("seq", 0))), op)
    out = sorted(ops.values(), key=lambda o: (float(o.get("t", 0)), str(o.get("by", "")),
                                               int(o.get("seq", 0))))
    return out, bad


def fold_project(pdir: Path, secret: bytes) -> Fold:
    ops, bad = read_ops(pdir, secret)
    f = Fold()
    f.bad = bad
    for op in ops:
        f.apply(op)
    return f


# ---------------------------------------------------------------------- #
# Il «peer» cartella
# ---------------------------------------------------------------------- #
class FolderRemote:
    """Peer su cartella condivisa con l'interfaccia di `cbridge.client.RemotePeer`."""

    def __init__(self, cfg: Config, peer_name: str, root: Path, secret: bytes) -> None:
        self.cfg = cfg
        self.name = peer_name
        self.root = root
        self.secret = secret
        self.machine = safe_name(cfg.machine)
        self.on_bytes: Optional[Callable[[int], None]] = None
        self._folds: Dict[str, Fold] = {}
        self._seq: Dict[str, int] = {}
        self.host = str(root)

    # -------------------------------------------------------------- #
    @classmethod
    def from_config(cls, cfg: Config, peer_name: str) -> "FolderRemote":
        return cls(cfg, peer_name, hub_root_of(cfg, peer_name), cfg.secret_for(peer_name))

    def _check_hub(self) -> Dict[str, Any]:
        hj = self.root / "hub.json"
        if not self.root.is_dir():
            raise PeerUnreachable(f"cartella {self.root} non raggiungibile (disco, rete o "
                                  f"client del cloud non disponibile)")
        data = _load_json(hj)
        if not data or data.get("format") != FORMAT:
            raise CBError(f"{self.root}: non è una cartella di scambio di Claude Bridge "
                          f"({FORMAT})")
        if not hmac.compare_digest(str(data.get("check", "")),
                                   hub_check(self.secret, str(data.get("name", "")))):
            raise CBError(f"{self.root}: il segreto di questo PC non corrisponde alla cartella "
                          f"(codice di abbinamento diverso o cartella sostituita)")
        return data

    def _pdir(self, project: str) -> Path:
        return self.root / "progetti" / safe_name(project)

    def _project_meta(self, project: str) -> Dict[str, Any]:
        meta = _load_json(self._pdir(project) / "progetto.json")
        if not meta:
            raise CBError(f"progetto '{project}' assente nella cartella {self.root}")
        if not verify(self.secret, meta):
            raise CBError(f"progetto '{project}': descrizione con firma non valida, ignorata")
        return meta

    def _fold(self, project: str, fresh: bool = False) -> Fold:
        if fresh or project not in self._folds:
            f = fold_project(self._pdir(project), self.secret)
            if f.bad:
                log(f"{project}: {f.bad} righe dei registri con firma non valida ignorate "
                    f"(cartella {self.root})", "WARN")
            self._folds[project] = f
        return self._folds[project]

    def _next_seq(self, project: str) -> int:
        if project not in self._seq:
            last = 0
            own = self._pdir(project) / "log" / f"{self.machine}.jsonl"
            if own.exists():
                for line in own.read_text(encoding="utf-8").splitlines():
                    try:
                        last = max(last, int(json.loads(line).get("seq", 0)))
                    except (ValueError, AttributeError):
                        continue
            self._seq[project] = last
        self._seq[project] += 1
        return self._seq[project]

    def _append(self, project: str, op: Dict[str, Any]) -> Dict[str, Any]:
        op = dict(op)
        op.update({"by": self.machine, "seq": self._next_seq(project), "t": time.time()})
        line = json.dumps(sign(self.secret, op), ensure_ascii=False, sort_keys=True)
        f = self._pdir(project) / "log" / f"{self.machine}.jsonl"
        f.parent.mkdir(parents=True, exist_ok=True)
        with open(f, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(line + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        self._fold(project).apply(op)
        return op

    def _obj(self, project: str, sha: str) -> Path:
        return self._pdir(project) / "objects" / sha[:2] / sha

    # -------------------------------------------------------------- #
    # Interfaccia RemotePeer
    # -------------------------------------------------------------- #
    def projects(self) -> List[str]:
        out = []
        pd = self.root / "progetti"
        if pd.is_dir():
            for d in sorted(pd.iterdir()):
                meta = _load_json(d / "progetto.json")
                if meta and verify(self.secret, meta):
                    out.append(str(meta.get("name", d.name)))
        return out

    def hello(self) -> Dict[str, Any]:
        hub = self._check_hub()
        names = self.projects()
        return {"protocol": PROTOCOL, "version": __version__, "machine": str(hub["name"]),
                "projects": names, "sync_projects": names, "via": "cartella",
                "ownership": {n: self._fold(n, fresh=True).own for n in names}}

    def create_project(self, name: str, dirname: str, components: Dict[str, Any],
                       kind: str = "project", include: Optional[list] = None,
                       auto_sync: bool = True, selftest: bool = False) -> Dict[str, Any]:
        self._check_hub()
        pdir = self._pdir(name)
        existing = (pdir / "progetto.json").exists()
        if not existing:
            comps = {k: v for k, v in (components or {}).items() if k != "extra"}
            meta = {"format": FORMAT, "name": name, "dirname": dirname, "type": kind,
                    "components": comps, "include": list(include or []),
                    "created_by": self.machine, "created": time.time()}
            from cbridge.local import LocalProject
            try:
                meta["scope"] = LocalProject(self.cfg, name).scope()
            except (CBError, KeyError):
                meta["scope"] = None
            for sub in ("log", "objects", "lock"):
                (pdir / sub).mkdir(parents=True, exist_ok=True)
            _atomic_write(pdir / "progetto.json",
                          json.dumps(sign(self.secret, meta), ensure_ascii=False,
                                     indent=2).encode("utf-8"))
        return {"path": str(pdir), "existing": existing}

    def manifest(self, project: str, full: bool = False) -> Dict[str, Any]:
        self._check_hub()
        meta = self._project_meta(project)
        f = self._fold(project, fresh=True)
        owner = f.own["owner"]
        machine = owner if owner and owner != self.machine else self.name
        return {"machine": machine, "items": {k: dict(v) for k, v in f.items.items()},
                "now": time.time(), "ownership": dict(f.own), "skipped": [],
                "scope": meta.get("scope"), "type": meta.get("type", "project"),
                "components": meta.get("components", {}), "include": meta.get("include", [])}

    def lock(self, project: str, take: bool = True) -> None:
        ld = self._pdir(project) / "lock"
        mine = ld / f"{self.machine}.json"
        if not take:
            try:
                mine.unlink()
            except OSError:
                pass
            return
        now = time.time()
        if ld.is_dir():
            for f in ld.glob("*.json"):
                if f.name == mine.name:
                    continue
                d = _load_json(f) or {}
                if now - float(d.get("t", 0)) < LOCK_TTL and verify(self.secret, d):
                    raise Conflict(f"cartella in uso da {d.get('by', f.stem)} per '{project}': "
                                   f"riprovare fra qualche minuto")
        _atomic_write(mine, json.dumps(sign(self.secret, {"by": self.machine, "t": now}))
                      .encode("utf-8"))

    def owner(self, project: str, own: Dict[str, Any]) -> Dict[str, Any]:
        f = self._fold(project, fresh=True)
        if int(own.get("epoch", 0)) > int(f.own["epoch"]):
            self._append(project, {"op": "own", "owner": str(own.get("owner", "")),
                                   "epoch": int(own.get("epoch", 0))})
        return dict(self._fold(project).own)

    def get(self, project: str, key: str, dest: Path, expect_sha: Optional[str] = None
            ) -> Tuple[str, Optional[float]]:
        f = self._fold(project)
        ent = f.items.get(key)
        sha = expect_sha or (ent or {}).get("h")
        if not sha:
            raise FileNotFoundError(key)
        src = self._obj(project, sha)
        if not src.exists():
            raise CBError(f"{key}: contenuto non ancora presente nella cartella condivisa "
                          f"(il client del cloud lo sta ancora scaricando?); riprovare più tardi")
        h = hashlib.sha256()
        with open(src, "rb") as fi, open(dest, "wb") as fo:
            for b in iter(lambda: fi.read(CHUNK), b""):
                h.update(b)
                fo.write(b)
                if self.on_bytes:
                    self.on_bytes(len(b))
        got = h.hexdigest()
        if got != sha:
            raise CBError(f"{key}: contenuto nella cartella alterato o incompleto "
                          f"(impronta {got[:12]}…, attesa {sha[:12]}…)")
        m = (ent or {}).get("m") if (ent or {}).get("h") == sha else None
        return sha, (float(m) if m is not None else None)

    def put(self, project: str, key: str, stream: BinaryIO, size: int, sha: str,
            mtime: Optional[float], expect: Optional[str]) -> None:
        f = self._fold(project)
        cur = f.items.get(key, {}).get("h")
        if cur != expect and cur != sha:
            raise Conflict(f"{key}: nella cartella c'è una versione diversa da quella attesa")
        obj = self._obj(project, sha)
        if not obj.exists():
            obj.parent.mkdir(parents=True, exist_ok=True)
            tmp = obj.with_name(f".{sha}.{os.getpid()}.tmp")
            h = hashlib.sha256()
            n = 0
            with open(tmp, "wb") as fo:
                for b in iter(lambda: stream.read(CHUNK), b""):
                    h.update(b)
                    fo.write(b)
                    n += len(b)
                    if self.on_bytes:
                        self.on_bytes(len(b))
            if h.hexdigest() != sha or n != size:
                tmp.unlink()
                raise CBError(f"{key}: contenuto letto diverso dall'impronta dichiarata")
            os.replace(str(tmp), str(obj))
        elif self.on_bytes:
            self.on_bytes(size)
        self._append(project, {"op": "put", "k": key, "h": sha, "s": int(size),
                               "m": mtime, "x": expect})

    def delete(self, project: str, key: str, expect: Optional[str]) -> None:
        f = self._fold(project)
        cur = f.items.get(key, {}).get("h")
        if cur is None:
            return
        if cur != expect:
            raise Conflict(f"{key}: nella cartella c'è una versione diversa da quella attesa")
        self._append(project, {"op": "del", "k": key, "x": expect})

    # -------------------------------------------------------------- #
    # Ambiente e catalogo pubblicati dagli altri PC
    # -------------------------------------------------------------- #
    def _latest_other(self, sub: str) -> Dict[str, Any]:
        best: Optional[Dict[str, Any]] = None
        d = self.root / sub
        if d.is_dir():
            for f in d.glob("*.json"):
                data = _load_json(f)
                if not data or not verify(self.secret, data):
                    continue
                if data.get("by") == self.machine:
                    continue
                if best is None or float(data.get("t", 0)) > float(best.get("t", 0)):
                    best = data
        if best is None:
            raise CBError(f"nessun altro PC ha pubblicato «{sub}» nella cartella {self.root}: "
                          f"eseguire sull'altro PC `cbs.py cartella ambiente --peer {self.name}`")
        log(f"{sub} letto dalla cartella: pubblicato da {best.get('by')} il "
            f"{time.strftime('%d/%m/%Y %H:%M', time.localtime(float(best.get('t', 0))))}")
        return best

    def env(self) -> Dict[str, Any]:
        return self._latest_other("ambiente")["profile"]

    def env_config(self) -> Dict[str, Any]:
        return self._latest_other("ambiente")["config"]

    def catalog(self) -> Dict[str, Any]:
        d = self._latest_other("catalogo")
        return {"machine": d.get("by"), "entries": d.get("entries", [])}

    def changes(self) -> Dict[str, Any]:
        return {"supported": False, "started": 0, "gen": {}}

    def close(self) -> None:
        return None

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)

        def _no(*_a: Any, **_k: Any) -> Any:
            raise CBError(f"«{name}» non è disponibile tramite cartella condivisa: richiede la "
                          f"connessione diretta fra i due PC (serve, LAN o Tailscale)")
        return _no


# ---------------------------------------------------------------------- #
# Aggancio al motore
# ---------------------------------------------------------------------- #
def install_hooks() -> None:
    """Fa sì che ogni comando del motore usi FolderRemote per i peer «cartella:»."""
    from cbridge import client, discovery
    if getattr(client.RemotePeer, "_cbs_hooked", False):
        return
    orig = client.RemotePeer.from_config.__func__  # type: ignore[attr-defined]

    def from_config(cls: Any, cfg: Config, peer_name: str) -> Any:
        if is_folder_peer(cfg, peer_name):
            return FolderRemote.from_config(cfg, peer_name)
        return orig(cls, cfg, peer_name)

    client.RemotePeer.from_config = classmethod(from_config)  # type: ignore[assignment]
    client.RemotePeer._cbs_hooked = True  # type: ignore[attr-defined]
    orig_rel = discovery.relocate

    def relocate(cfg: Config, peer_name: str, *a: Any, **k: Any) -> Any:
        if is_folder_peer(cfg, peer_name):
            return None  # una cartella non si cerca in rete
        return orig_rel(cfg, peer_name, *a, **k)

    discovery.relocate = relocate  # type: ignore[assignment]


# ---------------------------------------------------------------------- #
# Comandi `cartella`
# ---------------------------------------------------------------------- #
def _peer_entry(root: Path, secret: bytes, hub_name: str) -> Dict[str, Any]:
    return {"url": URL_PREFIX + str(root), "fingerprint": "",
            "secret": base64.urlsafe_b64encode(secret).decode("ascii").rstrip("="),
            "machine": hub_name, "via": "cartella", "projects": "*", "added": time.time()}


def create(cfg: Config, folder: str, name: str) -> Dict[str, Any]:
    base = Path(folder).expanduser().resolve()
    if not base.is_dir():
        raise CBError(f"la cartella {base} non esiste")
    root = base / HUB_DIR
    if (root / "hub.json").exists():
        raise CBError(f"{root} esiste già: per usarla da questo PC eseguire `cartella abbina` "
                      f"con il codice del PC che l'ha creata")
    pname = safe_name(name)
    if pname in cfg.data["peers"]:
        raise CBError(f"esiste già un peer di nome '{pname}': sceglierne un altro con --nome")
    secret = secrets.token_bytes(32)
    for sub in ("progetti", "ambiente", "catalogo"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    hub = {"format": FORMAT, "name": pname, "created": time.time(),
           "created_by": safe_name(cfg.machine), "check": hub_check(secret, pname)}
    _atomic_write(root / "hub.json", json.dumps(hub, indent=2).encode("utf-8"))
    (root / "LEGGIMI.txt").write_text(
        "Cartella di scambio di Claude Bridge (claude-bridge-skill), formato "
        f"{FORMAT}.\nNon modificare a mano: i registri sono firmati. I contenuti non sono "
        "cifrati.\n", encoding="utf-8")
    cfg.data["peers"][pname] = _peer_entry(root, secret, pname)
    cfg.save()
    return {"peer": pname, "root": str(root), "code": encode_code(secret)}


def join(cfg: Config, folder: str, code: str, name: str = "") -> Dict[str, Any]:
    base = Path(folder).expanduser().resolve()
    root = base if (base / "hub.json").exists() else base / HUB_DIR
    hub = _load_json(root / "hub.json")
    if not hub or hub.get("format") != FORMAT:
        raise CBError(f"{root}: nessuna cartella di scambio di Claude Bridge "
                      f"(il cloud l'ha già sincronizzata su questo PC?)")
    secret = decode_code(code)
    if not hmac.compare_digest(str(hub.get("check", "")), hub_check(secret, str(hub["name"]))):
        raise CBError("codice errato per questa cartella")
    pname = safe_name(name or str(hub["name"]))
    old = cfg.data["peers"].get(pname)
    if old and not str(old.get("url", "")).startswith(URL_PREFIX):
        raise CBError(f"esiste già un peer di rete di nome '{pname}': usare --nome")
    cfg.data["peers"][pname] = _peer_entry(root, secret, str(hub["name"]))
    cfg.save()
    return {"peer": pname, "root": str(root)}


def status(cfg: Config, peer: Optional[str] = None) -> List[Dict[str, Any]]:
    out = []
    for pn in sorted(cfg.data["peers"]):
        if peer and pn != peer:
            continue
        if not is_folder_peer(cfg, pn):
            continue
        fr = FolderRemote.from_config(cfg, pn)
        row: Dict[str, Any] = {"peer": pn, "root": str(fr.root), "projects": []}
        try:
            fr._check_hub()
        except CBError as exc:
            row["error"] = str(exc)
            out.append(row)
            continue
        for name in fr.projects():
            f = fr._fold(name, fresh=True)
            objs = fr._pdir(name) / "objects"
            missing = sum(1 for v in f.items.values()
                          if not (objs / str(v["h"])[:2] / str(v["h"])).exists())
            row["projects"].append({
                "name": name, "items": len(f.items),
                "bytes": sum(int(v.get("s", 0)) for v in f.items.values()),
                "owner": f.own["owner"], "epoch": f.own["epoch"],
                "conflicts": len(f.conflicts), "bad_lines": f.bad, "missing_objects": missing,
                "local": name in cfg.data["projects"],
                "machines": {m: time.strftime("%d/%m/%Y %H:%M", time.localtime(t))
                             for m, t in f.machines.items()}})
        out.append(row)
    return out


def publish_env(cfg: Config, peer: str, secrets_too: bool = False) -> List[str]:
    """Scrive nella cartella il profilo dell'ambiente, la configurazione allineabile e il
    catalogo dei progetti di questo PC. Le chiavi dei server MCP non viaggiano, salvo
    `--con-segreti` E `server.share_secrets` attivo (doppio consenso)."""
    from cbridge import catalog, envcheck
    fr = FolderRemote.from_config(cfg, peer)
    fr._check_hub()
    allow = bool(secrets_too and cfg.data["server"].get("share_secrets"))
    me = safe_name(cfg.machine)
    now = time.time()
    env = {"by": me, "t": now, "profile": envcheck.profile(cfg),
           "config": envcheck.client_config(cfg, secrets=allow)}
    _atomic_write(fr.root / "ambiente" / f"{me}.json",
                  json.dumps(sign(fr.secret, env), ensure_ascii=False).encode("utf-8"))
    notes = [f"ambiente di {me} pubblicato in {fr.root / 'ambiente'}"
             + (" (con i segreti dei server MCP)" if allow else
                " (senza i segreti dei server MCP)")]
    if secrets_too and not allow:
        notes.append("--con-segreti ignorato: richiede anche server.share_secrets attivo "
                     "nella configurazione di questo PC")
    if cfg.data["server"].get("share_catalog", True):
        cat = {"by": me, "t": now, "entries": catalog.scan(cfg)}
        _atomic_write(fr.root / "catalogo" / f"{me}.json",
                      json.dumps(sign(fr.secret, cat), ensure_ascii=False, default=str)
                      .encode("utf-8"))
        notes.append(f"catalogo dei progetti di {me} pubblicato")
    return notes


def prune(cfg: Config, peer: str, days: float = 30.0, dry_run: bool = True) -> Dict[str, Any]:
    """Sposta in `_cestino/` gli oggetti non più referenziati dallo stato corrente e più
    vecchi di `days` giorni. Non cancella nulla: il cestino si svuota a mano."""
    fr = FolderRemote.from_config(cfg, peer)
    fr._check_hub()
    limit = time.time() - days * 86400
    moved, size = [], 0
    stamp = time.strftime("%Y%m%d-%H%M%S")
    for name in fr.projects():
        f = fr._fold(name, fresh=True)
        live = {str(v["h"]) for v in f.items.values()}
        od = fr._pdir(name) / "objects"
        if not od.is_dir():
            continue
        for o in od.glob("*/*"):
            if o.name.startswith(".") or o.name in live:
                continue
            try:
                st = o.stat()
            except OSError:
                continue
            if st.st_mtime > limit:
                continue
            moved.append(f"{name}/{o.name}")
            size += st.st_size
            if not dry_run:
                dest = fr.root / "_cestino" / stamp / safe_name(name) / o.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(o), str(dest))
    return {"objects": len(moved), "bytes": size, "dry_run": dry_run,
            "trash": str(fr.root / "_cestino" / stamp), "list": moved[:50]}
