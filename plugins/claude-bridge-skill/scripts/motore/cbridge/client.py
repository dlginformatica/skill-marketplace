"""Client verso un peer remoto: richieste firmate, TLS con impronta fissata."""

from __future__ import annotations

import gzip
import hashlib
import http.client
import json
import shutil
import socket
import ssl
import threading
import time
import zlib
from pathlib import Path
from typing import Any, BinaryIO, Callable, Dict, List, Optional, Tuple
from urllib.parse import quote, urlsplit

from .common import GZIP_MAX, CHUNK, CBError, sha256_bytes
from .config import Config, safe_name
from .local import Conflict
from .protocol import (EMPTY_SHA, H_CONTENT, H_EXPECT, H_MTIME, H_NONCE, H_OFFSET, H_RSIG,
                       sign_request, verify_response)

# Un file parzialmente trasferito si conserva (e il trasferimento riprende da li') solo
# se la parte gia' arrivata supera questa soglia; sotto conviene ripartire da capo.
RESUME_MIN = 1024 * 1024


class PeerUnreachable(CBError):
    pass


class RateLimit:
    """Limite di banda condiviso (KB/s; 0 = nessun limite), a secchiello di gettoni."""

    def __init__(self, kbps: float) -> None:
        self.rate = max(0.0, float(kbps or 0)) * 1024.0
        self._lock = threading.Lock()
        self._t = time.monotonic()
        self._debt = 0.0

    def consume(self, n: int) -> None:
        if self.rate <= 0 or n <= 0:
            return
        with self._lock:
            now = time.monotonic()
            self._debt = max(0.0, self._debt - (now - self._t) * self.rate) + n
            self._t = now
            wait = self._debt / self.rate - 0.25   # tollera mezzo secondo di raffica
        if wait > 0:
            time.sleep(wait)


class _MeterStream:
    """Avvolge il corpo di un PUT: conta i byte inviati e applica il limite di banda."""

    def __init__(self, inner: BinaryIO, on_bytes: Optional[Callable[[int], None]],
                 limit: RateLimit, scale: float = 1.0) -> None:
        self.inner = inner
        self.on_bytes = on_bytes
        self.limit = limit
        self.scale = scale

    def read(self, n: int = -1) -> bytes:
        b = self.inner.read(min(n, CHUNK) if n and n > 0 else CHUNK)
        if b:
            self.limit.consume(len(b))
            if self.on_bytes:
                self.on_bytes(int(len(b) * self.scale))
        return b


class RemotePeer:
    def __init__(self, cfg: Config, url: str, fingerprint: str = "", name: str = "",
                 timeout: float = 60.0, secret: Optional[bytes] = None) -> None:
        self.cfg = cfg
        self.name = name
        self.secret = secret if secret is not None else (
            cfg.secret_for(name) if name else cfg.secret)
        u = urlsplit(url if "://" in url else f"https://{url}")
        if u.scheme not in ("https", "http"):
            raise CBError(f"URL del peer non valido: {url}")
        self.scheme = u.scheme
        self.host = u.hostname or ""
        self.port = u.port or 47821
        self.fingerprint = fingerprint.lower().replace(":", "").replace("sha256", "")
        self.timeout = timeout
        self._conn: Optional[http.client.HTTPConnection] = None
        self.server_fingerprint = ""
        # avanzamento byte per byte (anche dentro un file grande) e limite di banda
        self.on_bytes: Optional[Callable[[int], None]] = None
        self.limit = RateLimit(float(cfg.data.get("sync", {}).get("bandwidth_kbps", 0) or 0))

    @classmethod
    def from_config(cls, cfg: Config, peer_name: str) -> "RemotePeer":
        p = cfg.peer(peer_name)
        if not p.get("url"):
            raise CBError(f"peer '{peer_name}' senza URL: e' solo client, non accetta connessioni.")
        return cls(cfg, p["url"], p.get("fingerprint", ""), name=peer_name,
                   secret=cfg.secret_for(peer_name))

    # -------------------------------------------------------------- #
    def _connect(self) -> http.client.HTTPConnection:
        if self._conn is not None:
            return self._conn
        try:
            if self.scheme == "https":
                ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE  # autenticazione per impronta fissata (sotto)
                ctx.minimum_version = ssl.TLSVersion.TLSv1_2
                conn: http.client.HTTPConnection = http.client.HTTPSConnection(
                    self.host, self.port, timeout=self.timeout, context=ctx)
                conn.connect()
                der = conn.sock.getpeercert(binary_form=True)  # type: ignore[union-attr]
                fp = hashlib.sha256(der or b"").hexdigest()
                self.server_fingerprint = fp
                if self.fingerprint and fp != self.fingerprint:
                    conn.close()
                    raise CBError(
                        f"IMPRONTA TLS DIVERSA per {self.host}:{self.port}: attesa "
                        f"{self.fingerprint[:16]}…, ricevuta {fp[:16]}…. Possibile intercettazione "
                        f"o certificato rigenerato: ripetere l'abbinamento se legittimo.")
            else:
                conn = http.client.HTTPConnection(self.host, self.port, timeout=self.timeout)
                conn.connect()
        except (OSError, socket.timeout) as exc:
            raise PeerUnreachable(f"peer {self.host}:{self.port} non raggiungibile: {exc}") from exc
        self._conn = conn
        return conn

    def close(self) -> None:
        if self._conn is not None:
            try:
                self._conn.close()
            except OSError:
                pass
            self._conn = None

    def _request(self, method: str, path: str, body: Optional[bytes] = None,
                 stream: Optional[BinaryIO] = None, stream_len: int = 0,
                 body_sha: Optional[str] = None, headers: Optional[Dict[str, str]] = None,
                 sink: Optional[Path] = None, sink_append: bool = False
                 ) -> Tuple[int, Dict[str, str], Optional[bytes]]:
        """Esegue una richiesta firmata. Con `sink` il corpo della risposta va su file.

        sink_append: il file `sink` contiene gia' l'inizio del contenuto (ripresa); se il
        server conferma la ripresa (intestazione di offset uguale alla lunghezza del file)
        il resto viene accodato e l'impronta verificata e' quella del file completo.
        """
        if body is not None:
            bsha = sha256_bytes(body)
        else:
            bsha = body_sha or EMPTY_SHA
        h = sign_request(self.secret, self.cfg.machine, method, path, bsha)
        h.update(headers or {})
        h["Accept-Encoding"] = "gzip"
        payload: Any = body if body is not None else (stream if stream is not None else b"")
        if body is not None:
            h["Content-Length"] = str(len(body))
        elif stream is not None:
            h["Content-Length"] = str(stream_len)
        else:
            h["Content-Length"] = "0"
        for attempt in (1, 2):
            conn = self._connect()
            try:
                conn.request(method, path, body=payload, headers=h)
                resp = conn.getresponse()
                break
            except (http.client.RemoteDisconnected, BrokenPipeError, ConnectionResetError,
                    http.client.CannotSendRequest) as exc:
                self.close()
                if attempt == 2 or stream is not None:
                    raise PeerUnreachable(f"connessione con {self.host} persa: {exc}") from exc
                h = sign_request(self.secret, self.cfg.machine, method, path, bsha)
                h.update(headers or {})
                h["Accept-Encoding"] = "gzip"
                h["Content-Length"] = str(len(body)) if body is not None else "0"
            except (OSError, socket.timeout) as exc:
                self.close()
                raise PeerUnreachable(f"errore di rete con {self.host}: {exc}") from exc
        rh = {k: v for k, v in resp.getheaders()}
        rh_l = {k.lower(): v for k, v in rh.items()}
        gz = rh_l.get("content-encoding", "") == "gzip"
        want = rh_l.get(H_CONTENT.lower(), "")
        rsig = rh_l.get(H_RSIG.lower())
        if not verify_response(self.secret, h[H_NONCE], resp.status, want, rsig):
            resp.read()
            self.close()
            if resp.status == 401:
                raise CBError("il peer ha rifiutato l'autenticazione (segreto diverso?)")
            raise CBError(f"risposta non autentica da {self.host} (stato {resp.status})")
        if sink is not None and resp.status == 200:
            hasher = hashlib.sha256()
            dec = zlib.decompressobj(16 + zlib.MAX_WBITS) if gz else None
            have = sink.stat().st_size if (sink_append and sink.exists()) else 0
            try:
                off = int(rh_l.get(H_OFFSET.lower(), "0") or 0)
            except ValueError:
                off = 0
            if have and off == have:
                with open(sink, "rb") as old:
                    for blk in iter(lambda: old.read(CHUNK), b""):
                        hasher.update(blk)
                if self.on_bytes:
                    self.on_bytes(have)
                mode = "ab"
            else:
                mode = "wb"
            with open(sink, mode) as out:
                while True:
                    raw = resp.read(CHUNK)
                    if not raw:
                        break
                    self.limit.consume(len(raw))
                    b = dec.decompress(raw) if dec else raw
                    hasher.update(b)
                    out.write(b)
                    if self.on_bytes:
                        self.on_bytes(len(b))
                if dec:
                    tail = dec.flush()
                    hasher.update(tail)
                    out.write(tail)
            if hasher.hexdigest() != want:
                try:
                    sink.unlink()
                except OSError:
                    pass
                raise CBError("contenuto scaricato alterato (hash diverso)")
            return resp.status, rh_l, None
        data = resp.read()
        if gz:
            data = gzip.decompress(data)
        if sha256_bytes(data) != want:
            raise CBError("risposta alterata (hash diverso)")
        return resp.status, rh_l, data

    def _json(self, method: str, path: str, obj: Any = None) -> Any:
        body = json.dumps(obj if obj is not None else {}, ensure_ascii=False).encode("utf-8")
        status, _, data = self._request(method, path, body=body)
        try:
            res = json.loads((data or b"{}").decode("utf-8"))
        except ValueError:
            res = {"error": (data or b"")[:200].decode("utf-8", "replace")}
        if status == 409:
            raise Conflict(res.get("error", "conflitto"))
        if status != 200:
            raise CBError(f"{self.host}: {res.get('error', status)}")
        return res

    # -------------------------------------------------------------- #
    def hello(self) -> Dict[str, Any]:
        status, _, data = self._request("GET", "/v1/hello")
        if status != 200:
            raise CBError(f"hello fallito: {status}")
        return json.loads((data or b"{}").decode("utf-8"))

    def pair(self, machine: str, url: str, fingerprint: str, proof: str) -> Dict[str, Any]:
        return self._json("POST", "/v1/pair", {"machine": machine, "url": url,
                                               "fingerprint": fingerprint, "proof": proof})

    def create_project(self, name: str, dirname: str, components: Dict[str, Any],
                       kind: str = "project", include: Optional[list] = None,
                       auto_sync: bool = True, selftest: bool = False) -> Dict[str, Any]:
        body = {"name": name, "dirname": dirname, "components": components, "type": kind,
                "include": include or [], "auto_sync": auto_sync}
        if selftest:
            body["selftest"] = True
        return self._json("POST", "/v1/projects", body)

    def selftest_cleanup(self, name: str) -> Dict[str, Any]:
        """Toglie dal peer un progetto di prova creato da `cbridge selftest`."""
        return self._json("POST", "/v1/selftest/cleanup", {"name": name})

    def catalog(self) -> Dict[str, Any]:
        """Elenco dei progetti Claude presenti sul peer (cbridge.catalog.scan)."""
        return self._json("GET", "/v1/catalog")

    def search(self, query: str, projects: Optional[List[str]] = None,
               tools: bool = False) -> Dict[str, Any]:
        """Ricerca nelle conversazioni del peer (cbridge.chatsearch)."""
        path = (f"/v1/search?q={quote(query, safe='')}&p="
                f"{quote(','.join(projects or []), safe='')}&tools={'1' if tools else '0'}")
        return self._json("GET", path)

    def env(self) -> Dict[str, Any]:
        """Profilo dell'ambiente del peer (cbridge.envcheck.profile)."""
        return self._json("GET", "/v1/env")

    def env_config(self) -> Dict[str, Any]:
        """Configurazione allineabile del peer (cbridge.envcheck.client_config)."""
        return self._json("GET", "/v1/env/config")

    def changes(self) -> Dict[str, Any]:
        """Contatori di modifica dei progetti osservati dal peer (cbridge.fswatch)."""
        return self._json("GET", "/v1/changes")

    def share(self, path: str, name: str = "") -> Dict[str, Any]:
        """Chiede al peer di sincronizzare un progetto del suo catalogo."""
        return self._json("POST", "/v1/catalog/share", {"path": path, "name": name})

    def manifest(self, project: str, full: bool = False) -> Dict[str, Any]:
        """Inventario del progetto sul peer; full=True ricalcola tutte le impronte."""
        status, _, data = self._request("GET", f"/v1/manifest?p={quote(project, safe='')}"
                                               + ("&full=1" if full else ""))
        res = json.loads((data or b"{}").decode("utf-8"))
        if status != 200:
            raise CBError(f"manifest di '{project}' da {self.host}: {res.get('error', status)}")
        return res

    def owner(self, project: str, own: Dict[str, Any]) -> Dict[str, Any]:
        return self._json("POST", f"/v1/owner?p={quote(project, safe='')}", own)

    def lock(self, project: str, take: bool = True) -> None:
        self._json("POST" if take else "DELETE", f"/v1/lock?p={quote(project, safe='')}", {})

    def _fpath(self, project: str, key: str) -> str:
        return f"/v1/file?p={quote(project, safe='')}&k={quote(key, safe='')}"

    def partial_path(self, project: str, sha: str) -> Path:
        """File parziale di un download interrotto (per progetto e impronta attesa)."""
        return self.cfg.home / "partial" / "in" / safe_name(project) / f"{sha}.part"

    def get(self, project: str, key: str, dest: Path, expect_sha: Optional[str] = None
            ) -> Tuple[str, Optional[float]]:
        """Scarica `key` in `dest`. Con expect_sha un download interrotto riprende."""
        path = self._fpath(project, key)
        if not expect_sha:
            status, rh, data = self._request("GET", path, sink=dest)
        else:
            part = self.partial_path(project, expect_sha)
            part.parent.mkdir(parents=True, exist_ok=True)
            have = part.stat().st_size if part.exists() else 0
            if have:
                path += f"&o={have}&h={expect_sha}"
            try:
                status, rh, data = self._request("GET", path, sink=part, sink_append=bool(have))
            except BaseException:
                try:
                    if part.exists() and part.stat().st_size < RESUME_MIN:
                        part.unlink()
                except OSError:
                    pass
                raise
            if status == 200:
                shutil.move(str(part), str(dest))
            elif part.exists() and not have:
                part.unlink()
        if status == 404:
            raise FileNotFoundError(key)
        if status != 200:
            msg = (data or b"").decode("utf-8", "replace")[:300]
            raise CBError(f"download di {key}: {status} {msg}")
        mt = rh.get(H_MTIME.lower())
        return rh.get(H_CONTENT.lower(), ""), (float(mt) if mt else None)

    def put(self, project: str, key: str, stream: BinaryIO, size: int, sha: str,
            mtime: Optional[float], expect: Optional[str]) -> None:
        headers = {H_EXPECT: expect or "none"}
        if mtime is not None:
            headers[H_MTIME] = repr(mtime)
        path = self._fpath(project, key)
        off = 0
        if size >= RESUME_MIN:
            # il server conserva la parte gia' ricevuta di un caricamento interrotto
            try:
                off = int(self._json("GET", f"/v1/partial?p={quote(project, safe='')}"
                                            f"&h={sha}").get("have", 0))
            except (CBError, ValueError):
                off = 0
            if 0 < off < size:
                stream.seek(off)
                path += f"&o={off}"
                if self.on_bytes:
                    self.on_bytes(off)
            else:
                off = 0
        rest = size - off
        compress = bool(self.cfg.data["sync"].get("compress")) and 512 < rest <= GZIP_MAX
        if compress:
            body = gzip.compress(stream.read(), compresslevel=5)
            headers["Content-Encoding"] = "gzip"
            headers["Content-Type"] = "application/octet-stream"
            ms = _MeterStream(_Bytes(body), self.on_bytes, self.limit,
                              scale=rest / max(1, len(body)))
            status, _, data = self._request("PUT", path, stream=ms,  # type: ignore[arg-type]
                                            stream_len=len(body), body_sha=sha, headers=headers)
        else:
            ms = _MeterStream(stream, self.on_bytes, self.limit)
            status, _, data = self._request("PUT", path, stream=ms,  # type: ignore[arg-type]
                                            stream_len=rest, body_sha=sha, headers=headers)
        self._check(status, data, key)

    def send_update(self, name: str, path: Path, sha: str, size: int) -> None:
        """Invia un file di aggiornamento: il PC abbinato lo conserva e lo propone."""
        with open(path, "rb") as fh:
            ms = _MeterStream(fh, self.on_bytes, self.limit)
            status, _, data = self._request(
                "PUT", f"/v1/update?n={quote(name, safe='')}", stream=ms,  # type: ignore[arg-type]
                stream_len=size, body_sha=sha)
        if status == 404:
            raise CBError(f"{self.host} ha una versione di Claude Bridge che non riceve "
                          "aggiornamenti (precedente alla 3.0): aggiornarlo a mano")
        self._check(status, data, name)

    def delete(self, project: str, key: str, expect: Optional[str]) -> None:
        status, _, data = self._request("DELETE", self._fpath(project, key),
                                        headers={H_EXPECT: expect or "none"})
        self._check(status, data, key)

    @staticmethod
    def _check(status: int, data: Optional[bytes], key: str) -> None:
        if status == 200:
            return
        try:
            msg = json.loads((data or b"{}").decode("utf-8")).get("error", "")
        except ValueError:
            msg = ""
        if status == 409:
            raise Conflict(msg or key)
        raise CBError(f"{key}: {status} {msg}")


class _Bytes:
    """Adattatore minimale per inviare bytes come stream con http.client."""

    def __init__(self, data: bytes) -> None:
        self._data = data
        self._pos = 0

    def read(self, n: int = -1) -> bytes:
        if n is None or n < 0:
            n = len(self._data) - self._pos
        b = self._data[self._pos:self._pos + n]
        self._pos += len(b)
        return b
