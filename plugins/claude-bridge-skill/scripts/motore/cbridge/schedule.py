"""Pausa del sync continuo e fasce orarie.

Configurazione (sezione "sync"):
  paused: true/false          pausa generale del sync continuo
  hours:  ["08:00-13:00", "14:00-19:30"]   fasce in cui il sync continuo e' attivo
                              (vuoto = sempre; una fascia che scavalca la mezzanotte,
                              es. "22:00-06:00", e' ammessa)
Per progetto: "paused": true esclude il progetto dal sync continuo.

Pausa e fasce valgono solo per il sync continuo (`cbridge run`, `cbridge watch`, sync
continuo della finestra): un sync, un invio o una ricezione chiesti a mano partono sempre.
"""

from __future__ import annotations

import re
import time
from typing import List, Optional, Tuple

from .common import CBError
from .config import Config

_RANGE = re.compile(r"^\s*(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})\s*$")


def parse_range(s: str) -> Tuple[int, int]:
    m = _RANGE.match(s or "")
    if not m:
        raise CBError(f"fascia oraria non valida: {s!r} (formato HH:MM-HH:MM)")
    h1, m1, h2, m2 = (int(x) for x in m.groups())
    if not (0 <= h1 <= 24 and 0 <= h2 <= 24 and 0 <= m1 < 60 and 0 <= m2 < 60):
        raise CBError(f"fascia oraria non valida: {s!r}")
    a, b = h1 * 60 + m1, h2 * 60 + m2
    if a == b:
        raise CBError(f"fascia oraria vuota: {s!r}")
    return a, b


def in_hours(hours: List[str], now: Optional[float] = None) -> bool:
    if not hours:
        return True
    lt = time.localtime(now if now is not None else time.time())
    minute = lt.tm_hour * 60 + lt.tm_min
    for h in hours:
        a, b = parse_range(h)
        if (a < b and a <= minute < b) or (a > b and (minute >= a or minute < b)):
            return True
    return False


def allowed(cfg: Config, now: Optional[float] = None) -> Tuple[bool, str]:
    """(si puo' fare il sync continuo adesso?, motivo se no)."""
    sy = cfg.data["sync"]
    if sy.get("paused"):
        return False, "sync continuo in pausa"
    hours = list(sy.get("hours") or [])
    if hours and not in_hours(hours, now):
        return False, "fuori dalle fasce orarie del sync (" + ", ".join(hours) + ")"
    return True, ""


def paused_projects(cfg: Config) -> List[str]:
    return sorted(n for n, p in cfg.data["projects"].items() if p.get("paused"))


def describe(cfg: Config) -> str:
    sy = cfg.data["sync"]
    bits = ["in pausa" if sy.get("paused") else "attivo"]
    if sy.get("hours"):
        bits.append("fasce " + ", ".join(sy["hours"]))
    pp = paused_projects(cfg)
    if pp:
        bits.append("progetti in pausa: " + ", ".join(pp))
    if float(sy.get("bandwidth_kbps", 0) or 0) > 0:
        bits.append(f"banda massima {int(float(sy['bandwidth_kbps']))} KB/s")
    return "; ".join(bits)
