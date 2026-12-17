"""Riconoscimento della rete privata Tailscale (collegamento fra reti diverse).

Claude Bridge non contiene codice di rete specifico per Tailscale: con Tailscale
attivo su entrambi i PC, ciascuno ha un indirizzo 100.x.y.z (e un nome
`<pc>.<tailnet>.ts.net`) raggiungibile da qualunque rete, e il collegamento
avviene come in rete locale. Questo modulo serve solo a mostrare quell'indirizzo
e quel nome all'utente. Se il comando `tailscale` non c'e' o non risponde,
restituisce (None, None) senza errori.
"""

from __future__ import annotations

import ipaddress
import json
import os
import shutil
import subprocess
import sys
import time
from typing import Dict, List, Optional, Tuple

CGNAT = ipaddress.ip_network("100.64.0.0/10")   # spazio indirizzi usato da Tailscale
_CACHE: dict = {"t": 0.0, "v": (None, None)}
_TTL = 30.0


def is_tailnet_ip(ip: str) -> bool:
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return a.version == 4 and a in CGNAT


def _exe() -> Optional[str]:
    found = shutil.which("tailscale")
    if found:
        return found
    if sys.platform == "win32":
        for base in (os.environ.get("ProgramFiles", r"C:\Program Files"),
                     os.environ.get("ProgramFiles(x86)", "")):
            p = os.path.join(base, "Tailscale", "tailscale.exe") if base else ""
            if p and os.path.isfile(p):
                return p
    if sys.platform == "darwin":
        p = "/Applications/Tailscale.app/Contents/MacOS/Tailscale"
        if os.path.isfile(p):
            return p
    return None


def _status() -> Optional[dict]:
    """Uscita di `tailscale status --json`, o None se Tailscale non c'e' o non risponde."""
    exe = _exe()
    if not exe:
        return None
    flags = 0x08000000 if sys.platform == "win32" else 0   # CREATE_NO_WINDOW
    try:
        r = subprocess.run([exe, "status", "--json"], capture_output=True, text=True,
                           timeout=4, creationflags=flags)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    try:
        d = json.loads(r.stdout)
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


def _node(n: dict) -> Tuple[Optional[str], Optional[str]]:
    ip = next((a for a in n.get("TailscaleIPs") or [] if is_tailnet_ip(a)), None)
    name = (n.get("DNSName") or "").rstrip(".") or None
    return ip, name


def _query() -> Tuple[Optional[str], Optional[str]]:
    d = _status()
    if not d:
        return None, None
    return _node(d.get("Self") or {})


def peers_from_status(d: Optional[dict]) -> List[Dict[str, str]]:
    """Altri dispositivi della rete Tailscale in linea: [{ip, name, host}]."""
    out: List[Dict[str, str]] = []
    for n in ((d or {}).get("Peer") or {}).values():
        if not isinstance(n, dict) or n.get("Online") is False:
            continue
        ip, name = _node(n)
        if ip:
            out.append({"ip": ip, "name": name or "", "host": n.get("HostName") or ""})
    return sorted(out, key=lambda x: (x["host"].lower(), x["ip"]))


def peers() -> List[Dict[str, str]]:
    """Dispositivi Tailscale in linea a cui chiedere se hanno Claude Bridge."""
    return peers_from_status(_status())


def info(refresh: bool = False) -> Tuple[Optional[str], Optional[str]]:
    """(indirizzo 100.x, nome MagicDNS) di questo PC, o (None, None)."""
    now = time.time()
    if refresh or now - _CACHE["t"] > _TTL:
        _CACHE["v"] = _query()
        _CACHE["t"] = now
    return _CACHE["v"]


def describe(ip: str) -> str:
    if is_tailnet_ip(ip):
        _, name = info()
        return f"{ip} (Tailscale, da qualunque rete" + (f"; nome {name})" if name else ")")
    if ip.startswith("127."):
        return f"{ip} (solo questo PC)"
    return f"{ip} (rete locale)"
