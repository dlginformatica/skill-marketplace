"""Ricerca dei PC con Claude Bridge nella rete locale (UDP broadcast).

Il server risponde sulla stessa porta del servizio, in UDP, a una richiesta
`CBDISCOVER1` con nome del PC, porta e impronta del certificato: dati pubblici,
mai segreti. Serve solo a trovare l'indirizzo IP; l'abbinamento resta
protetto dal PIN. Disattivabile con `server.discovery: false`.
"""

from __future__ import annotations

import json
import socket
import threading
import time
from typing import Any, Dict, List, Optional

from .common import log

MAGIC = b"CBDISCOVER1"


class Responder:
    def __init__(self, port: int, info: Dict[str, Any]) -> None:
        self.port = port
        self.info = info
        self._stop = threading.Event()
        self.sock: Optional[socket.socket] = None
        self.thread: Optional[threading.Thread] = None

    def start(self) -> bool:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("", self.port))
            s.settimeout(0.5)
        except OSError as exc:
            log(f"ricerca in rete non attiva (UDP {self.port}): {exc}", "DEBUG")
            return False
        self.sock = s
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()
        return True

    def _loop(self) -> None:
        assert self.sock is not None
        reply = json.dumps({"cb": 1, **self.info}).encode()
        while not self._stop.is_set():
            try:
                data, addr = self.sock.recvfrom(512)
            except socket.timeout:
                continue
            except OSError:
                break
            if data.strip() == MAGIC:
                try:
                    self.sock.sendto(reply, addr)
                except OSError:
                    pass

    def stop(self) -> None:
        self._stop.set()
        if self.sock is not None:
            try:
                self.sock.close()
            except OSError:
                pass


def discover(port: int, timeout: float = 2.0, targets: Optional[List[str]] = None
             ) -> List[Dict[str, Any]]:
    """Restituisce i PC che hanno risposto: [{ip, machine, port, fingerprint, tls}]."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    if hasattr(socket, "SIO_UDP_CONNRESET"):
        # Windows: un "porta irraggiungibile" (ICMP) da una destinazione senza Claude
        # Bridge non deve far fallire la ricezione delle risposte degli altri PC
        try:
            s.ioctl(socket.SIO_UDP_CONNRESET, False)  # type: ignore[attr-defined]
        except (OSError, ValueError):
            pass
    s.settimeout(0.2)
    found: Dict[str, Dict[str, Any]] = {}
    dests = list(targets or ["255.255.255.255", "<broadcast>"])

    def send_all() -> None:
        for t in dests:
            try:
                s.sendto(MAGIC, (t, port))
            except OSError:
                pass
    try:
        send_all()
        resent = False
        start = time.time()
        end = start + timeout
        while time.time() < end:
            if not resent and time.time() - start >= timeout / 3:
                send_all()          # UDP puo' perdere datagrammi: un secondo invio
                resent = True
            try:
                data, addr = s.recvfrom(2048)
            except socket.timeout:
                continue
            except ConnectionResetError:
                continue            # ICMP di una destinazione senza risponditore
            except OSError:
                break
            try:
                d = json.loads(data.decode())
            except ValueError:
                continue
            if d.get("cb") == 1:
                d["ip"] = addr[0]
                found[f"{addr[0]}:{d.get('port')}"] = d
    finally:
        s.close()
    return sorted(found.values(), key=lambda d: (d.get("machine", ""), d["ip"]))


BROADCAST = ["255.255.255.255", "<broadcast>"]


def find_partners(port: int, timeout: float = 2.0, tailscale: bool = True,
                  extra: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """Ricerca automatica dei partner: rete locale (broadcast) piu' dispositivi Tailscale.

    Ogni risultato porta `via`: "rete locale" o "Tailscale" (con `ts_name` se noto).
    Le richieste ai dispositivi Tailscale sono singole (unicast): Tailscale non
    inoltra il broadcast.
    """
    from . import tailnet
    ts = tailnet.peers() if tailscale else []
    names = {p["ip"]: p.get("name", "") for p in ts}
    targets = BROADCAST + [p["ip"] for p in ts] + list(extra or [])
    found = discover(port, timeout, targets)
    for d in found:
        if tailnet.is_tailnet_ip(d["ip"]):
            d["via"] = "Tailscale"
            if names.get(d["ip"]):
                d["ts_name"] = names[d["ip"]]
        elif d["ip"].startswith("127."):
            d["via"] = "questo PC"
        else:
            d["via"] = "rete locale"
    return found


def relocate(cfg: Any, peer_name: str, timeout: float = 2.0,
             found: Optional[List[Dict[str, Any]]] = None) -> Optional[str]:
    """Ritrova un partner gia' abbinato che ha cambiato indirizzo.

    Lo riconosce dall'impronta del certificato fissata all'abbinamento (non dal
    nome, che chiunque puo' dichiarare). Se lo trova a un indirizzo diverso,
    aggiorna la configurazione e restituisce il nuovo URL; altrimenti None.
    Non agisce se per quel partner `auto_address` e' false.
    """
    from urllib.parse import urlsplit
    p = cfg.data["peers"].get(peer_name)
    if not p or not p.get("fingerprint") or not p.get("auto_address", True):
        return None
    fp = p["fingerprint"].replace(":", "").lower()
    u = urlsplit(p.get("url", ""))
    port = u.port or int(cfg.data["server"]["port"])
    if found is None:
        # porte candidate: quella nota del partner, quella di questo PC, la predefinita
        from .config import DEFAULT_PORT
        extra = [u.hostname] if u.hostname else []
        found = []
        for prt in dict.fromkeys([port, int(cfg.data["server"]["port"] or 0), DEFAULT_PORT]):
            if prt:
                found += find_partners(prt, timeout, extra=extra)
    for d in found:
        if (d.get("fingerprint") or "").replace(":", "").lower() != fp:
            continue
        scheme = "https" if d.get("tls", True) else "http"
        url = f"{scheme}://{d['ip']}:{d.get('port') or port}"
        if url == p.get("url"):
            return None
        p["url"] = url
        cfg.save()
        log(f"partner {peer_name} ritrovato in rete ({d.get('via', '')}): {url}")
        return url
    return None
