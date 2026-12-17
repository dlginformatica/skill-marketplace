"""Autenticazione reciproca delle richieste e delle risposte (HMAC-SHA256).

Ogni richiesta porta: macchina, istante, nonce casuale, hash SHA-256 del corpo
e la firma HMAC su metodo, percorso, istante, nonce e hash. Il server respinge
firme errate, istanti fuori finestra (5 minuti) e nonce gia' visti (replay).
Ogni risposta e' firmata sul nonce della richiesta, lo stato HTTP e l'hash del
contenuto: il client scarta risposte non autentiche o alterate. Il segreto non
viaggia mai in rete dopo l'abbinamento.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import threading
import time
from typing import Dict, Optional

MAX_SKEW = 300
EMPTY_SHA = hashlib.sha256(b"").hexdigest()

H_MACHINE = "X-CB-Machine"
H_TIME = "X-CB-Time"
H_NONCE = "X-CB-Nonce"
H_BODY = "X-CB-Body-SHA256"
H_SIG = "X-CB-Sig"
H_RSIG = "X-CB-RSig"
H_CONTENT = "X-CB-Content-SHA256"
H_MTIME = "X-CB-Mtime"
H_EXPECT = "X-CB-Expect"
H_OFFSET = "X-CB-Offset"     # byte da cui riparte il contenuto (ripresa)


def _mac(secret: bytes, *fields: str) -> str:
    return hmac.new(secret, "\n".join(fields).encode("utf-8"), hashlib.sha256).hexdigest()


def sign_request(secret: bytes, machine: str, method: str, path: str,
                 body_sha: str) -> Dict[str, str]:
    ts = str(int(time.time()))
    nonce = secrets.token_hex(16)
    sig = _mac(secret, "req", method.upper(), path, ts, nonce, body_sha, machine)
    return {H_MACHINE: machine, H_TIME: ts, H_NONCE: nonce, H_BODY: body_sha, H_SIG: sig}


class NonceCache:
    def __init__(self) -> None:
        self._seen: Dict[str, float] = {}
        self._lock = threading.Lock()

    def check_and_add(self, nonce: str) -> bool:
        now = time.time()
        with self._lock:
            if len(self._seen) > 10000:
                self._seen = {n: t for n, t in self._seen.items() if now - t < 2 * MAX_SKEW}
            if nonce in self._seen:
                return False
            self._seen[nonce] = now
            return True


def verify_request(secret: bytes, nonces: NonceCache, method: str, path: str,
                   headers) -> Optional[str]:
    """Restituisce None se valida, altrimenti il motivo del rifiuto."""
    try:
        machine = headers[H_MACHINE]
        ts = headers[H_TIME]
        nonce = headers[H_NONCE]
        body_sha = headers[H_BODY]
        sig = headers[H_SIG]
    except KeyError:
        return "intestazioni di autenticazione mancanti"
    if not (machine and ts and nonce and body_sha and sig):
        return "intestazioni di autenticazione mancanti"
    try:
        if abs(time.time() - int(ts)) > MAX_SKEW:
            return "orologio fuori finestra (sincronizzare l'ora dei due PC)"
    except ValueError:
        return "istante non valido"
    expected = _mac(secret, "req", method.upper(), path, ts, nonce, body_sha, machine)
    if not hmac.compare_digest(expected, sig):
        return "firma non valida (segreto diverso: ripetere l'abbinamento)"
    if not nonces.check_and_add(nonce):
        return "richiesta ripetuta (replay)"
    return None


def sign_response(secret: bytes, req_nonce: str, status: int, content_sha: str) -> str:
    return _mac(secret, "resp", req_nonce, str(status), content_sha)


def verify_response(secret: bytes, req_nonce: str, status: int, content_sha: str,
                    rsig: Optional[str]) -> bool:
    if not rsig:
        return False
    return hmac.compare_digest(sign_response(secret, req_nonce, status, content_sha), rsig)


def pair_proof(secret: bytes, machine: str, fingerprint: str) -> str:
    return _mac(secret, "pair", machine, fingerprint)
