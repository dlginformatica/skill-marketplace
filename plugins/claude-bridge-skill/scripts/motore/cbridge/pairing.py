"""Abbinamento per indirizzo IP con PIN monouso.

Flusso:
  1. Sul PC A: `cbridge pin` (o pulsante nella GUI) apre per 10 minuti una
     finestra di abbinamento e mostra un PIN di 12 caratteri (circa 59 bit).
  2. Sul PC B: `cbridge connect <IP-di-A> --pin <PIN>`. B si collega in TLS ad A,
     legge l'impronta del certificato e invia una prova HMAC(PIN, impronta vista,
     nomi, impronta di B, nonce). Un intermediario con un altro certificato non puo'
     produrre una prova valida (l'impronta vista sarebbe la sua) e non conosce il PIN.
  3. A verifica la prova, genera un segreto dedicato alla coppia A-B, registra B e
     risponde con il segreto e una contro-prova HMAC(PIN, ...) che B verifica: un
     falso server senza PIN non puo' consegnare un segreto accettato.
Il PIN si chiude al primo abbinamento riuscito, alla scadenza o dopo 5 tentativi errati.
"""

from __future__ import annotations

import hashlib
import hmac
import http.client
import json
import secrets
import ssl
import time
from pathlib import Path
from typing import Any, Dict, Optional

from .common import CBError, load_json, save_json
from .config import Config, new_secret, safe_name

ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
PIN_LEN = 12
PIN_TTL = 600


def _pin_path(cfg: Config) -> Path:
    return cfg.state_dir() / "pin.json"


def normalize_pin(pin: str) -> str:
    return "".join(ch for ch in pin.upper() if ch in ALPHABET)


def format_pin(pin: str) -> str:
    return "-".join(pin[i:i + 4] for i in range(0, len(pin), 4))


def open_pin(cfg: Config, ttl: int = PIN_TTL) -> Dict[str, Any]:
    pin = "".join(secrets.choice(ALPHABET) for _ in range(PIN_LEN))
    data = {"pin": pin, "expires": time.time() + ttl, "attempts": 0}
    save_json(_pin_path(cfg), data, mode=0o600)
    return data


def close_pin(cfg: Config) -> None:
    try:
        _pin_path(cfg).unlink()
    except OSError:
        pass


def current_pin(cfg: Config) -> Optional[Dict[str, Any]]:
    d = load_json(_pin_path(cfg), None)
    if not d or float(d.get("expires", 0)) < time.time():
        return None
    return d


def _mac(pin: str, *fields: str) -> str:
    return hmac.new(pin.encode(), "\n".join(fields).encode("utf-8"), hashlib.sha256).hexdigest()


def server_accept(cfg: Config, state: Any, body: Dict[str, Any], ip: str) -> Dict[str, Any]:
    from .cli import _fingerprint  # import locale per evitare cicli
    d = current_pin(cfg)
    if d is None:
        return {"error": "nessuna finestra di abbinamento aperta su questo PC (aprirla con "
                         "`cbridge pin` o dalla GUI)"}
    limit = int(cfg.data["server"].get("pin_attempts", 5))
    if int(d.get("attempts", 0)) >= limit:
        close_pin(cfg)
        return {"error": "troppi tentativi: finestra di abbinamento chiusa"}
    machine = safe_name(str(body.get("machine", "")))
    client_fp = str(body.get("fingerprint", ""))
    nonce = str(body.get("nonce", ""))
    own_fp = _fingerprint(cfg)
    if not machine or len(nonce) < 16:
        return {"error": "richiesta incompleta"}
    if machine == cfg.machine:
        return {"error": f"i due PC hanno lo stesso nome '{machine}'"}
    expected = _mac(d["pin"], "pinpair", own_fp, machine, client_fp, nonce)
    if not hmac.compare_digest(expected, str(body.get("proof", ""))):
        d["attempts"] = int(d.get("attempts", 0)) + 1
        save_json(_pin_path(cfg), d, mode=0o600)
        return {"error": f"PIN errato ({d['attempts']}/{limit})"}
    secret = new_secret()
    url = str(body.get("url") or "")
    cfg.data["peers"][machine] = {"url": url, "fingerprint": client_fp, "secret": secret,
                                  "projects": "*", "paired_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                                  "paired_from": ip}
    cfg.save()
    close_pin(cfg)
    return {"machine": cfg.machine, "secret": secret,
            "proof": _mac(d["pin"], "pinresp", own_fp, nonce, secret, cfg.machine),
            "projects": sorted(cfg.data["projects"])}


def client_pair(cfg: Config, host: str, port: int, pin: str, my_url: str, my_fp: str,
                alias: str = "", timeout: float = 20.0) -> Dict[str, Any]:
    pin = normalize_pin(pin)
    if len(pin) != PIN_LEN:
        raise CBError(f"il PIN deve avere {PIN_LEN} caratteri (es. ABCD-EFGH-JKLM)")
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    conn = http.client.HTTPSConnection(host, port, timeout=timeout, context=ctx)
    try:
        conn.connect()
    except OSError as exc:
        raise CBError(f"{host}:{port} non raggiungibile: {exc}") from exc
    try:
        seen_fp = hashlib.sha256(conn.sock.getpeercert(binary_form=True) or b"").hexdigest()
        nonce = secrets.token_hex(16)
        body = {"machine": cfg.machine, "fingerprint": my_fp, "url": my_url, "nonce": nonce,
                "proof": _mac(pin, "pinpair", seen_fp, cfg.machine, my_fp, nonce)}
        raw = json.dumps(body).encode()
        conn.request("POST", "/v1/pin-pair", body=raw,
                     headers={"Content-Type": "application/json", "Content-Length": str(len(raw))})
        resp = conn.getresponse()
        res = json.loads(resp.read().decode("utf-8") or "{}")
    finally:
        conn.close()
    if resp.status != 200:
        raise CBError(f"abbinamento rifiutato da {host}: {res.get('error', resp.status)}")
    remote = safe_name(str(res.get("machine", "")))
    if not hmac.compare_digest(_mac(pin, "pinresp", seen_fp, nonce, str(res.get("secret", "")),
                                    remote), str(res.get("proof", ""))):
        raise CBError("risposta di abbinamento non autentica: possibile intercettazione, "
                      "abbinamento annullato")
    name = safe_name(alias or remote)
    cfg.data["peers"][name] = {"url": f"https://{host}:{port}", "fingerprint": seen_fp,
                               "secret": res["secret"], "projects": "*",
                               "paired_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if not cfg.data["sync"].get("drive_peer"):
        cfg.data["sync"]["drive_peer"] = name
    cfg.save()
    return {"peer": name, "machine": remote, "fingerprint": seen_fp,
            "projects": res.get("projects", [])}
