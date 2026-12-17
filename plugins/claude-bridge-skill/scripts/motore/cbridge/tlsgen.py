"""Generazione di un certificato TLS autofirmato con la sola libreria standard.

Algoritmi standard, nessuna crittografia inventata: chiave RSA 2048 bit (primi
generati con `secrets` e test di Miller-Rabin a 64 round), firma
sha256WithRSAEncryption PKCS#1 v1.5, certificato X.509 v3 in DER/PEM. Il
certificato non e' firmato da un'autorita': il client lo autentica tramite
l'impronta SHA-256 fissata al momento dell'abbinamento (pinning).

Se e' disponibile `openssl` nel PATH si puo' usare in alternativa
(`cbridge tls --openssl`).
"""

from __future__ import annotations

import base64
import datetime as _dt
import hashlib
import secrets
import shutil
import subprocess
from pathlib import Path
from typing import List

_SMALL_PRIMES = [p for p in range(3, 2000) if all(p % d for d in range(2, int(p ** 0.5) + 1))]


def _is_probable_prime(n: int, rounds: int = 64) -> bool:
    if n < 2:
        return False
    for p in _SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def _gen_prime(bits: int, e: int) -> int:
    while True:
        c = secrets.randbits(bits) | (1 << (bits - 1)) | (1 << (bits - 2)) | 1
        if c % e != 1 and _is_probable_prime(c):
            return c


# ---------------------------------------------------------------------- #
# DER minimale
# ---------------------------------------------------------------------- #
def _len(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(b)]) + b


def _tlv(tag: int, content: bytes) -> bytes:
    return bytes([tag]) + _len(len(content)) + content


def _int(v: int) -> bytes:
    b = v.to_bytes(max(1, (v.bit_length() + 8) // 8), "big")
    return _tlv(0x02, b)


def _seq(*items: bytes) -> bytes:
    return _tlv(0x30, b"".join(items))


def _set(*items: bytes) -> bytes:
    return _tlv(0x31, b"".join(items))


def _oid(dotted: str) -> bytes:
    parts = [int(x) for x in dotted.split(".")]
    out = bytearray([parts[0] * 40 + parts[1]])
    for p in parts[2:]:
        enc = [p & 0x7F]
        p >>= 7
        while p:
            enc.append(0x80 | (p & 0x7F))
            p >>= 7
        out += bytes(reversed(enc))
    return _tlv(0x06, bytes(out))


def _null() -> bytes:
    return b"\x05\x00"


def _utf8(s: str) -> bytes:
    return _tlv(0x0C, s.encode("utf-8"))


def _time(t: _dt.datetime) -> bytes:
    if t.year < 2050:
        return _tlv(0x17, t.strftime("%y%m%d%H%M%SZ").encode())
    return _tlv(0x18, t.strftime("%Y%m%d%H%M%SZ").encode())


def _bitstring(b: bytes) -> bytes:
    return _tlv(0x03, b"\x00" + b)


def _octet(b: bytes) -> bytes:
    return _tlv(0x04, b)


def _ctx(n: int, content: bytes, constructed: bool = True) -> bytes:
    return _tlv((0xA0 if constructed else 0x80) | n, content)


def _pem(label: str, der: bytes) -> str:
    b64 = base64.b64encode(der).decode()
    lines = [b64[i:i + 64] for i in range(0, len(b64), 64)]
    return f"-----BEGIN {label}-----\n" + "\n".join(lines) + f"\n-----END {label}-----\n"


def generate_self_signed(cn: str, sans: List[str], days: int = 3650, bits: int = 2048):
    """Restituisce (cert_pem, key_pem, fingerprint_sha256_hex)."""
    e = 65537
    while True:
        p = _gen_prime(bits // 2, e)
        q = _gen_prime(bits // 2, e)
        if p != q and (p * q).bit_length() == bits:
            break
    if p < q:
        p, q = q, p
    n = p * q
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    dp, dq, qinv = d % (p - 1), d % (q - 1), pow(q, -1, p)
    key_der = _seq(_int(0), _int(n), _int(e), _int(d), _int(p), _int(q), _int(dp), _int(dq),
                   _int(qinv))

    sha256_rsa = _seq(_oid("1.2.840.113549.1.1.11"), _null())
    name = _seq(_set(_seq(_oid("2.5.4.3"), _utf8(cn))),
                _set(_seq(_oid("2.5.4.10"), _utf8("Claude Bridge"))))
    now = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0)
    validity = _seq(_time(now - _dt.timedelta(days=1)), _time(now + _dt.timedelta(days=days)))
    spki = _seq(_seq(_oid("1.2.840.113549.1.1.1"), _null()), _bitstring(_seq(_int(n), _int(e))))
    gen_names = b""
    for s in sans:
        parts = s.split(".")
        if len(parts) == 4 and all(x.isdigit() and int(x) < 256 for x in parts):
            gen_names += _ctx(7, bytes(int(x) for x in parts), constructed=False)
        else:
            gen_names += _ctx(2, s.encode("ascii", "ignore"), constructed=False)
    exts = [_seq(_oid("2.5.29.19"), _octet(_seq()))]  # basicConstraints: CA=false
    if gen_names:
        exts.append(_seq(_oid("2.5.29.17"), _octet(_seq(gen_names))))
    serial = secrets.randbits(63) | 1
    tbs = _seq(_ctx(0, _int(2)), _int(serial), sha256_rsa, name, validity, name, spki,
               _ctx(3, _seq(*exts)))

    digest_info = _seq(_seq(_oid("2.16.840.1.101.3.4.2.1"), _null()),
                       _octet(hashlib.sha256(tbs).digest()))
    k = (n.bit_length() + 7) // 8
    em = b"\x00\x01" + b"\xff" * (k - len(digest_info) - 3) + b"\x00" + digest_info
    m = int.from_bytes(em, "big")
    # firma con il teorema cinese del resto
    s1, s2 = pow(m, dp, p), pow(m, dq, q)
    h = (qinv * (s1 - s2)) % p
    sig = s2 + h * q
    assert pow(sig, e, n) == m
    cert_der = _seq(tbs, sha256_rsa, _bitstring(sig.to_bytes(k, "big")))
    fp = hashlib.sha256(cert_der).hexdigest()
    return _pem("CERTIFICATE", cert_der), _pem("RSA PRIVATE KEY", key_der), fp


def fingerprint_of_pem(cert_path: Path) -> str:
    text = cert_path.read_text(encoding="ascii")
    b64 = "".join(l for l in text.splitlines() if l and not l.startswith("-----"))
    return hashlib.sha256(base64.b64decode(b64)).hexdigest()


def write_cert(cert_path: Path, key_path: Path, cn: str, sans: List[str],
               use_openssl: bool = False) -> str:
    cert_path.parent.mkdir(parents=True, exist_ok=True)
    key_path.parent.mkdir(parents=True, exist_ok=True)
    if use_openssl and shutil.which("openssl"):
        san = ",".join(("IP:" if s.replace(".", "").isdigit() else "DNS:") + s for s in sans)
        cmd = ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-sha256", "-days", "3650",
               "-nodes", "-keyout", str(key_path), "-out", str(cert_path), "-subj", f"/CN={cn}"]
        if san:
            cmd += ["-addext", f"subjectAltName={san}"]
        subprocess.run(cmd, check=True, capture_output=True)
    else:
        cert, key, _ = generate_self_signed(cn, sans)
        cert_path.write_text(cert, encoding="ascii")
        key_path.write_text(key, encoding="ascii")
    try:
        key_path.chmod(0o600)
    except OSError:
        pass
    return fingerprint_of_pem(cert_path)
