"""Server HTTP(S) di Claude Bridge.

Espone i progetti configurati su questo PC ai peer abbinati. Ogni richiesta e'
autenticata (protocol.py); i percorsi sono derivati solo da chiavi logiche
validate (local.validate_key), mai da percorsi forniti dal client.
"""

from __future__ import annotations

import gzip
import ipaddress
import json
import os
import shutil
import ssl
import threading
import time
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import parse_qs, urlsplit

from . import PROTOCOL, __version__, catalog, envcheck, locks, ownership, pairing
from .client import RESUME_MIN
from .common import CHUNK, GZIP_MAX, CBError, log, sha256_bytes
from .selftest import SELFTEST_PREFIX
from .config import Config, safe_name
from .local import Conflict, LocalProject
from .protocol import (H_BODY, H_CONTENT, H_EXPECT, H_MACHINE, H_MTIME, H_NONCE,
                       H_OFFSET, H_RSIG, NonceCache, pair_proof, sign_response, verify_request)

MAX_JSON = 8 * 1024 * 1024


class BridgeState:
    def __init__(self, home: Path) -> None:
        self.home = home
        self.nonces = NonceCache()
        self._cfg: Optional[Config] = None
        self._cfg_mtime = 0.0
        self._projects: Dict[str, LocalProject] = {}
        self.cfg_guard = threading.Lock()
        self.pin: Dict[str, Any] = {}  # finestra di abbinamento con PIN
        self.watcher: Any = None       # cbridge.fswatch.Watcher (solo Windows)

    def cfg(self) -> Config:
        with self.cfg_guard:
            p = self.home / "config.json"
            mt = p.stat().st_mtime if p.exists() else 0.0
            if self._cfg is None or mt != self._cfg_mtime:
                self._cfg = Config.load(self.home)
                self._cfg_mtime = mt
                self._projects = {}
            return self._cfg

    def project(self, name: str) -> LocalProject:
        cfg = self.cfg()
        with self.cfg_guard:
            lp = self._projects.get(name)
            if lp is None:
                lp = LocalProject(cfg, name)
                self._projects[name] = lp
            return lp


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = f"ClaudeBridge/{__version__}"
    state: BridgeState  # impostato da make_server
    timeout = 120

    # -------------------------------------------------------------- #
    def log_message(self, fmt: str, *args: Any) -> None:  # silenzia il log di default
        log(f"{self.client_address[0]} {fmt % args}", "DEBUG")

    def _client_allowed(self, cfg: Config) -> bool:
        nets = cfg.data["server"].get("allow_networks") or []
        if not nets:
            return True
        ip = ipaddress.ip_address(self.client_address[0])
        return any(ip in ipaddress.ip_network(n, strict=False) for n in nets)

    def _send(self, status: int, body: bytes, ctype: str = "application/json",
              extra: Optional[Dict[str, str]] = None, content_sha: Optional[str] = None) -> None:
        cfg = self.state.cfg()
        sha = content_sha or sha256_bytes(body)
        nonce = self.headers.get(H_NONCE, "")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header(H_CONTENT, sha)
        try:
            self.send_header(H_RSIG, sign_response(self._secret(cfg), nonce, status, sha))
        except CBError:
            pass
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _secret(self, cfg: Config) -> bytes:
        return cfg.secret_for(self.headers.get(H_MACHINE, ""))

    def _json(self, status: int, obj: Any) -> None:
        self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def _err(self, status: int, msg: str) -> None:
        self._json(status, {"error": msg})

    def _read(self, n: int) -> bytes:
        """Legge al massimo n byte del corpo, tenendo il conto di quanto resta."""
        n = min(n, self._left)
        if n <= 0:
            return b""
        b = self.rfile.read(n)
        self._left -= len(b)
        if not b:
            self._left = 0
        return b

    def _drain(self) -> None:
        while self._left > 0:
            if not self._read(CHUNK):
                break

    def _read_json(self) -> Any:
        n = self._left
        if n > MAX_JSON:
            raise CBError("corpo troppo grande")
        body = b""
        while len(body) < n:
            b = self._read(n - len(body))
            if not b:
                break
            body += b
        if sha256_bytes(body) != self.headers.get(H_BODY):
            raise CBError("hash del corpo non corrispondente")
        return json.loads(body.decode("utf-8")) if body else {}

    # -------------------------------------------------------------- #
    def _dispatch(self) -> None:
        try:
            self._left = max(0, int(self.headers.get("Content-Length") or 0))
        except ValueError:
            self._left = 0
            self.close_connection = True
        try:
            cfg = self.state.cfg()
        except CBError as exc:
            self._drain()
            return self._err(500, str(exc))
        if not self._client_allowed(cfg):
            self._drain()
            log(f"rifiutato {self.client_address[0]}: rete non ammessa", "WARN")
            return self._err(403, "rete non ammessa")
        url = urlsplit(self.path)
        if (self.command, url.path) == ("POST", "/v1/pin-pair"):
            return self._pin_pair(cfg)
        reason = verify_request(self._secret(cfg), self.state.nonces, self.command, self.path,
                                self.headers)
        if reason:
            self._drain()
            log(f"rifiutato {self.client_address[0]} {self.command} {url.path}: {reason}", "WARN")
            return self._err(401, reason)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        route = (self.command, url.path)
        self._note_address(cfg)
        try:
            if route == ("GET", "/v1/hello"):
                return self._json(200, {
                    "protocol": PROTOCOL, "version": __version__, "machine": cfg.machine,
                    "time": time.time(),
                    "projects": sorted(cfg.data["projects"]),
                    "sync_projects": sorted(n for n in cfg.data["projects"]
                                            if cfg.project(n).get("auto_sync", True)),
                    "ownership": {n: ownership.get(cfg, n) for n in cfg.data["projects"]}})
            if route == ("POST", "/v1/pair"):
                return self._pair(cfg)
            if route == ("POST", "/v1/projects"):
                return self._create_project(cfg)
            if route == ("POST", "/v1/selftest/cleanup"):
                return self._selftest_cleanup(cfg)
            if route == ("GET", "/v1/catalog"):
                self._drain()
                if not cfg.data["server"].get("share_catalog", True):
                    return self._err(403, f"{cfg.machine} non mostra l'elenco dei suoi "
                                          "progetti (opzione server.share_catalog)")
                return self._json(200, {"machine": cfg.machine, "entries": catalog.scan(cfg),
                                        "remote_share": bool(cfg.data["server"].get(
                                            "remote_share", False))})
            if route == ("GET", "/v1/env"):
                self._drain()
                if not cfg.data["server"].get("share_env", True):
                    return self._err(403, f"{cfg.machine} non mostra il suo ambiente "
                                          "(opzione server.share_env)")
                return self._json(200, envcheck.profile(cfg))
            if route == ("GET", "/v1/env/config"):
                self._drain()
                if not cfg.data["server"].get("share_config", True):
                    return self._err(403, f"{cfg.machine} non condivide la sua configurazione "
                                          "(opzione server.share_config)")
                return self._json(200, envcheck.client_config(cfg))
            if route == ("POST", "/v1/catalog/share"):
                return self._catalog_share(cfg)
            if route == ("GET", "/v1/search"):
                self._drain()
                if not cfg.data["server"].get("share_search", True):
                    return self._err(403, f"{cfg.machine} non consente la ricerca nelle sue "
                                          "conversazioni (opzione server.share_search)")
                from . import chatsearch
                qq = q.get("q", "")
                if not chatsearch.valid_query(qq):
                    return self._err(400, "testo da cercare non valido")
                projs = [x for x in q.get("p", "").split(",") if x] or None
                hits = chatsearch.search(cfg, qq, projs, everything=False,
                                         tools=q.get("tools") == "1")
                return self._json(200, {"machine": cfg.machine, "hits": hits})
            if route == ("GET", "/v1/changes"):
                w = self.state.watcher
                return self._json(200, {"supported": bool(w is not None and w.supported),
                                        "started": w.started if w is not None else 0,
                                        "gen": w.snapshot() if w is not None else {}})
            if route == ("GET", "/v1/manifest"):
                lp = self._project(q)
                lp.no_cache = q.get("full") == "1"
                man = lp.manifest()
                comps = {k: v for k, v in lp.comps.items() if k != "extra"}
                return self._json(200, {"machine": cfg.machine, "items": man,
                                        "now": time.time(),
                                        "ownership": lp.pcfg.get("ownership") or {},
                                        "skipped": lp.skipped, "scope": lp.scope(),
                                        "type": lp.kind, "components": comps,
                                        "include": lp.includes})
            if route == ("GET", "/v1/file"):
                self._drain()
                return self._get_file(q)
            if route == ("GET", "/v1/partial"):
                # quanti byte di un caricamento interrotto sono gia' qui (ripresa)
                self._drain()
                h = q.get("h", "")
                part = self._partial_in(q.get("p", ""), h) if len(h) == 64 else None
                have = part.stat().st_size if (part is not None and part.exists()) else 0
                return self._json(200, {"have": have})
            if route == ("PUT", "/v1/file"):
                return self._put_file(q)
            if route == ("PUT", "/v1/update"):
                return self._put_update(cfg, q)
            if route == ("DELETE", "/v1/file"):
                lp = self._project(q)
                self._require_lock(lp.name)
                exp = self.headers.get(H_EXPECT, "none")
                lp.delete(q.get("k", ""), None if exp == "none" else exp)
                return self._json(200, {"ok": True})
            if route == ("POST", "/v1/owner"):
                return self._owner(q)
            if route == ("POST", "/v1/lock"):
                return self._lock(q, take=True)
            if route == ("DELETE", "/v1/lock"):
                return self._lock(q, take=False)
            self._drain()
            return self._err(404, "risorsa sconosciuta")
        except Conflict as exc:
            self._drain()
            return self._err(409, str(exc))
        except FileNotFoundError as exc:
            self._drain()
            return self._err(404, f"elemento assente: {exc}")
        except CBError as exc:
            self._drain()
            return self._err(400, str(exc))
        except (BrokenPipeError, ConnectionResetError):
            raise
        except Exception as exc:  # pragma: no cover - rete di sicurezza
            log(f"errore interno {route}: {exc!r}", "ERROR")
            try:
                self._drain()
                return self._err(500, f"errore interno: {exc.__class__.__name__}")
            except OSError:
                return None

    do_GET = do_PUT = do_POST = do_DELETE = _dispatch

    # -------------------------------------------------------------- #
    def _note_address(self, cfg: Config) -> None:
        """Se un peer autenticato arriva da un IP diverso da quello noto, lo aggiorna."""
        m = self.headers.get(H_MACHINE, "")
        peer = cfg.data["peers"].get(m)
        if not peer or not peer.get("url") or not peer.get("auto_address", True):
            return
        u = urlsplit(peer["url"])
        ip = self.client_address[0]
        if u.hostname and u.hostname != ip and not ip.startswith("127."):
            peer["url"] = f"{u.scheme}://{ip}:{u.port or cfg.data['server']['port']}"
            cfg.save()
            log(f"indirizzo del peer {m} aggiornato a {peer['url']}")

    def _owner(self, q: Dict[str, str]) -> None:
        body = self._read_json()
        lp = self._project(q)
        cfg = self.state.cfg()
        cur = ownership.get(cfg, lp.name)
        want = {"owner": str(body.get("owner", "")), "epoch": int(body.get("epoch", 0))}
        if want["epoch"] > cur["epoch"]:
            if locks.holder(cfg, lp.name) not in (None, "peer:" + self.headers.get(H_MACHINE, "")):
                return self._err(409, "sync in corso su questo PC, riprovare")
            ownership.apply(cfg, lp.name, want)
            log(f"{lp.name}: titolare ora {want['owner'] or '(nessuno)'} "
                f"(richiesta di {self.headers.get(H_MACHINE)})")
            if want["owner"] and want["owner"] != cfg.machine and \
                    cur["owner"] in ("", cfg.machine):
                from . import notify
                notify.send(cfg, "owner", f"{lp.name} preso in carico da {want['owner']}",
                            "Su questo PC il progetto ora e' in sola lettura.",
                            key=f"{lp.name}-{want['epoch']}")
            cur = ownership.get(cfg, lp.name)
        return self._json(200, cur)

    def _pin_pair(self, cfg: Config) -> None:
        """Abbinamento per IP con PIN monouso (unico endpoint senza segreto condiviso)."""
        try:
            body = self._read_json_unsigned()
        except CBError as exc:
            return self._err(400, str(exc))
        res = pairing.server_accept(cfg, self.state, body, self.client_address[0])
        if "error" in res:
            log(f"abbinamento con PIN rifiutato da {self.client_address[0]}: {res['error']}",
                "WARN")
            return self._json_unsigned(403, res)
        return self._json_unsigned(200, res)

    def _read_json_unsigned(self) -> Any:
        if self._left > 64 * 1024:
            raise CBError("corpo troppo grande")
        body = b""
        while self._left > 0:
            b = self._read(self._left)
            if not b:
                break
            body += b
        return json.loads(body.decode("utf-8") or "{}")

    def _json_unsigned(self, status: int, obj: Any) -> None:
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _project(self, q: Dict[str, str]) -> LocalProject:
        name = q.get("p", "")
        if name not in self.state.cfg().data["projects"]:
            raise CBError(f"progetto '{name}' non configurato su {self.state.cfg().machine}")
        return self.state.project(name)

    def _require_lock(self, project: str) -> None:
        owner = "peer:" + self.headers.get(H_MACHINE, "")
        cur = locks.holder(self.state.cfg(), project)
        if cur != owner:
            raise Conflict(f"progetto '{project}' non bloccato da questo peer "
                           f"(detentore: {cur or 'nessuno'})")

    def _lock(self, q: Dict[str, str], take: bool) -> None:
        self._read_json()
        lp = self._project(q)
        owner = "peer:" + self.headers.get(H_MACHINE, "")
        cfg = self.state.cfg()
        if take:
            if not locks.acquire(cfg, lp.name, owner):
                return self._err(409, f"progetto '{lp.name}' gia' in sync "
                                      f"({locks.holder(cfg, lp.name)})")
        else:
            locks.release(cfg, lp.name, owner)
        return self._json(200, {"ok": True})

    def _pair(self, cfg: Config) -> None:
        body = self._read_json()
        machine = safe_name(str(body.get("machine", "")))
        fp = str(body.get("fingerprint", ""))
        if body.get("proof") != pair_proof(self._secret(cfg), machine, fp):
            return self._err(401, "prova di abbinamento non valida")
        peers = cfg.data["peers"]
        url = str(body.get("url") or "")
        entry = peers.get(machine, {})
        if url:
            entry["url"] = url
        if fp:
            entry["fingerprint"] = fp
        entry["paired_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        peers[machine] = entry
        cfg.save()
        log(f"abbinato il peer {machine} ({url or 'solo client'})")
        return self._json(200, {"ok": True, "machine": cfg.machine})

    def _create_project(self, cfg: Config) -> None:
        body = self._read_json()
        name = safe_name(str(body.get("name", "")))
        if name in cfg.data["projects"]:
            return self._json(200, {"ok": True, "existing": True,
                                    "path": cfg.data["projects"][name]["path"]})
        if not cfg.data["server"].get("accept_new_projects", True):
            return self._err(403, "questo PC non accetta progetti nuovi (accept_new_projects)")
        dirname = safe_name(str(body.get("dirname") or name))
        target = cfg.projects_root / dirname
        comps = body.get("components") if isinstance(body.get("components"), dict) else None
        kind = "global" if body.get("type") == "global" else "project"
        allowed = {"files", "history", "claude_json", "todos", "file_history", "skills"}
        comps = {k: v for k, v in (comps or {}).items() if k in allowed}
        entry = cfg.add_project(name, str(target), comps, kind=kind)
        entry["auto_sync"] = bool(body.get("auto_sync", True))
        if body.get("selftest") and name.startswith(SELFTEST_PREFIX):
            entry["selftest"] = True
        if kind == "global" and isinstance(body.get("include"), list):
            entry["include"] = [str(x) for x in body["include"]]
        cfg.save()
        if kind == "project":
            Path(entry["path"]).mkdir(parents=True, exist_ok=True)
        log(f"creato il progetto {name} in {entry['path']} su richiesta di "
            f"{self.headers.get(H_MACHINE)}")
        return self._json(200, {"ok": True, "existing": False, "path": entry["path"]})

    def _selftest_cleanup(self, cfg: Config) -> None:
        """Rimuove un progetto di prova: solo se creato da selftest (nome e contrassegno) e
        solo dentro la cartella dei progetti di questo PC."""
        body = self._read_json()
        name = safe_name(str(body.get("name", "")))
        entry = cfg.data["projects"].get(name)
        if not name.startswith(SELFTEST_PREFIX) or not entry or not entry.get("selftest"):
            return self._err(403, "si possono rimuovere solo i progetti di prova di selftest")
        path = Path(entry["path"])
        root = cfg.projects_root.resolve()
        try:
            path.resolve().relative_to(root)
        except ValueError:
            return self._err(403, "cartella di prova fuori dalla cartella dei progetti")
        from . import ownership as _own
        if path.is_dir():
            for f in path.rglob("*"):
                _own.make_writable(f)
            shutil.rmtree(path, ignore_errors=True)
        del cfg.data["projects"][name]
        cfg.save()
        log(f"progetto di prova {name} rimosso su richiesta di {self.headers.get(H_MACHINE)}")
        return self._json(200, {"ok": True})

    def _catalog_share(self, cfg: Config) -> None:
        """Il PC abbinato chiede di sincronizzare un progetto del catalogo di questo PC.

        Ammesso solo con server.remote_share attivo e solo per un percorso che
        compare nel catalogo (progetto noto a Claude Code, con storia o in una
        cartella radice scelta dall'utente), mai per la cartella utente.
        """
        body = self._read_json()
        if not cfg.data["server"].get("remote_share", False):
            return self._err(403, f"{cfg.machine} non accetta richieste di condivisione: "
                                  "attivarle su quel PC (scheda Opzioni, riquadro Condivisione con i PC abbinati, "
                                  "oppure server.remote_share)")
        path = str(body.get("path", ""))
        e = catalog.find(catalog.scan(cfg), path) if path else None
        if e is None or not e["exists"] or e.get("home"):
            return self._err(404, "progetto non presente nel catalogo di questo PC")
        if e["configured_as"]:
            return self._json(200, {"ok": True, "existing": True, "name": e["configured_as"],
                                    "path": e["path"]})
        name = catalog.unique_name(cfg, str(body.get("name") or e["name"]))
        cfg.add_project(name, e["path"])
        cfg.save()
        log(f"progetto {name} ({e['path']}) condiviso su richiesta di "
            f"{self.headers.get(H_MACHINE)}")
        return self._json(200, {"ok": True, "existing": False, "name": name, "path": e["path"]})

    def _partial_in(self, project: str, sha: str) -> Path:
        """Parte gia' ricevuta di un caricamento interrotto (per progetto e impronta)."""
        cfg = self.state.cfg()
        return cfg.home / "partial" / "out" / safe_name(project) / f"{sha}.part"

    def _get_file(self, q: Dict[str, str]) -> None:
        lp = self._project(q)
        key = q.get("k", "")
        fh, size, sha, mtime = lp.open_read(key)
        cfg = self.state.cfg()
        with fh:
            # ripresa: si riparte dal byte richiesto solo se il contenuto e' ancora quello
            # che il client aveva iniziato a scaricare (stessa impronta)
            try:
                off = int(q.get("o", "0") or 0)
            except ValueError:
                off = 0
            if not (0 < off < size and q.get("h") == sha):
                off = 0
            if off:
                fh.seek(off)
            rest = size - off
            gz = bool(cfg.data["sync"].get("compress")) and rest <= GZIP_MAX and \
                "gzip" in (self.headers.get("Accept-Encoding") or "")
            nonce = self.headers.get(H_NONCE, "")
            extra = {H_MTIME: repr(mtime), H_OFFSET: str(off)}
            if gz:
                body = gzip.compress(fh.read(), compresslevel=5)
                extra["Content-Encoding"] = "gzip"
                return self._send(200, body, "application/octet-stream", extra, content_sha=sha)
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(rest))
            self.send_header(H_CONTENT, sha)
            self.send_header(H_MTIME, repr(mtime))
            self.send_header(H_OFFSET, str(off))
            self.send_header(H_RSIG, sign_response(self._secret(cfg), nonce, 200, sha))
            self.end_headers()
            sent = 0
            while sent < rest:
                b = fh.read(min(CHUNK, rest - sent))
                if not b:
                    break
                self.wfile.write(b)
                sent += len(b)

    def _put_file(self, q: Dict[str, str]) -> None:
        lp = self._project(q)
        self._require_lock(lp.name)
        key = q.get("k", "")
        want = self.headers.get(H_BODY, "")
        exp = self.headers.get(H_EXPECT, "none")
        mt = self.headers.get(H_MTIME)
        staged = lp.staging_file(key)
        gz = (self.headers.get("Content-Encoding") or "") == "gzip"
        dec = zlib.decompressobj(16 + zlib.MAX_WBITS) if gz else None
        part = self._partial_in(lp.name, want) if len(want) == 64 else None
        try:
            off = int(q.get("o", "0") or 0)
        except ValueError:
            off = 0
        try:
            if off:
                if part is None or not part.exists() or part.stat().st_size != off:
                    self._drain()
                    return self._err(409, "ripresa non possibile: parte ricevuta diversa")
                shutil.copyfile(str(part), str(staged))
            complete = False
            with open(staged, "ab" if off else "wb") as out:
                while self._left > 0:
                    b = self._read(CHUNK)
                    if not b:
                        self.close_connection = True
                        break
                    out.write(dec.decompress(b) if dec else b)
                else:
                    if dec:
                        out.write(dec.flush())
                    complete = True
            if not complete:
                # caricamento interrotto: la parte arrivata resta per la ripresa
                if part is not None and staged.stat().st_size >= RESUME_MIN:
                    part.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(staged), str(part))
                raise CBError("connessione interrotta durante il caricamento")
            lp.commit(key, staged, want, float(mt) if mt else None,
                      None if exp == "none" else exp)
            if part is not None and part.exists():
                part.unlink()
        finally:
            if staged.exists():
                try:
                    os.unlink(staged)
                except OSError:
                    pass
        return self._json(200, {"ok": True, "h": want})


    def _put_update(self, cfg: Config, q: Dict[str, str]) -> None:
        """Riceve un aggiornamento dal PC abbinato: viene solo conservato e proposto."""
        from . import update
        name = q.get("n", "")
        want = self.headers.get(H_BODY, "")
        if not update.allowed_name(name) or len(want) != 64:
            self._drain()
            return self._err(400, "file di aggiornamento non ammesso")
        if not cfg.data["server"].get("accept_updates", True):
            self._drain()
            return self._err(403, "questo PC non accetta aggiornamenti dal PC abbinato")
        if self._left > update.MAX_UPDATE:
            self._drain()
            return self._err(413, "file troppo grande")
        d = update.incoming_dir(cfg)
        d.mkdir(parents=True, exist_ok=True)
        tmp = d / (name + ".tmp")
        try:
            with open(tmp, "wb") as out:
                while self._left > 0:
                    b = self._read(CHUNK)
                    if not b:
                        raise CBError("connessione interrotta durante l'invio")
                    out.write(b)
            update.store_incoming(cfg, name, tmp, want, self.headers.get(H_MACHINE, "?"))
        finally:
            if tmp.exists():
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
        log(f"aggiornamento ricevuto da {self.headers.get(H_MACHINE, '?')}: {name}")
        try:
            from . import notify
            notify.send(cfg, "update", "Aggiornamento di Claude Bridge ricevuto",
                        f"{name} da {self.headers.get(H_MACHINE, '?')}: verra' proposto "
                        "alla prossima apertura.", key="update-" + want[:12])
        except Exception:  # noqa: BLE001 - la notifica non e' essenziale
            pass
        return self._json(200, {"ok": True})


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    cb_discovery: Any = None
    cb_watcher: Any = None

    def server_close(self) -> None:
        if self.cb_discovery is not None:
            self.cb_discovery.stop()
        if self.cb_watcher is not None:
            self.cb_watcher.stop()
        super().server_close()

    def handle_error(self, request: Any, client_address: Any) -> None:
        import sys as _sys
        exc = _sys.exc_info()[1]
        if isinstance(exc, (ConnectionError, ssl.SSLError, TimeoutError, OSError)):
            log(f"connessione con {client_address[0]} chiusa: {exc.__class__.__name__}", "DEBUG")
            return
        log(f"errore non gestito con {client_address[0]}: {exc!r}", "ERROR")


def make_server(home: Path, bind: Optional[str] = None,
                port: Optional[int] = None) -> ThreadingHTTPServer:
    state = BridgeState(home)
    cfg = state.cfg()
    srv_cfg = cfg.data["server"]
    handler = type("BoundHandler", (Handler,), {"state": state})
    httpd = _Server((bind or srv_cfg["bind"], int(port or srv_cfg["port"])), handler)
    httpd.daemon_threads = True
    tls = srv_cfg.get("tls", {})
    if tls.get("enabled", True):
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(tls["cert"], tls["key"])
        httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True,
                                       do_handshake_on_connect=False)
    from . import fswatch
    if fswatch.native_available():
        w = fswatch.Watcher(lambda: sorted(state.cfg().data["projects"]),
                            lambda n: fswatch.project_paths(state.cfg(), n))
        if w.start():
            state.watcher = w
            httpd.cb_watcher = w
    if srv_cfg.get("discovery", True):
        from .cli import _fingerprint
        from .discovery import Responder
        real_port = httpd.server_address[1]
        r = Responder(real_port, {"machine": cfg.machine, "port": real_port,
                                  "fingerprint": _fingerprint(cfg),
                                  "tls": bool(tls.get("enabled", True))})
        if r.start():
            httpd.cb_discovery = r
    return httpd


def serve_forever(home: Path, bind: Optional[str] = None, port: Optional[int] = None) -> None:
    httpd = make_server(home, bind, port)
    cfg = Config.load(home)
    host, prt = httpd.server_address[:2]
    log(f"Claude Bridge {__version__} in ascolto su {host}:{prt} "
        f"({'TLS' if cfg.data['server']['tls'].get('enabled', True) else 'SENZA TLS'}) "
        f"come '{cfg.machine}'")
    try:
        httpd.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        log("arresto richiesto")
    finally:
        httpd.server_close()
