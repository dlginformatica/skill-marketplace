"""Rimappatura dei percorsi assoluti fra PC diversi.

La storia di Claude Code (file .jsonl), i todo e la voce del progetto in
~/.claude.json contengono percorsi assoluti: la cartella del progetto, la
cartella utente e il nome codificato della cartella della storia. Per
spostarli su un PC con percorsi diversi, il contenuto viaggia in forma
CANONICA: ogni occorrenza di quei percorsi e' sostituita da un segnaposto, che
il PC di destinazione rimpiazza con i propri percorsi. Gli hash del sync sono
sempre calcolati sulla forma canonica, cosi' lo stesso contenuto ha lo stesso
hash su entrambi i PC anche se i percorsi locali differiscono.

Varianti riconosciute per ogni percorso:
  N  nativa         D:\\Claude\\X   (su POSIX: /home/u/x)
  J  JSON-escaped   D:\\\\Claude\\\\X (backslash raddoppiati dentro stringhe JSON)
  F  forward slash  D:/Claude/X     (forma usata da Claude Code per le chiavi di ~/.claude.json)
"""

from __future__ import annotations

import bisect
import re
from typing import Dict, List, Tuple

TOKEN_PREFIX = "@@CB."
_ESC = "@@CB.ESC."
_TOKEN_RE = re.compile(r"@@CB\.(?:(ESC)\.|(ROOT|HOME)\.([NJF])@@|(ENC)@@)")
_BOUNDARY = r"(?=$|[\\/\"'\s,;:)\]}>`|])"
_LEFT = r"(?<![A-Za-z0-9_.\-/\\])"

TEXT_EXTS = {".jsonl", ".json", ".md", ".txt", ".yaml", ".yml", ".toml", ".csv", ".log"}
JSON_EXTS = {".jsonl", ".json"}


def encode_project_dir(path: str) -> str:
    """Nome della cartella in ~/.claude/projects/ per un percorso di progetto.

    Regola di Claude Code: ogni carattere che non sia lettera o cifra ASCII o
    trattino diventa trattino (D:\\Claude\\X.y -> D--Claude-X-y).
    """
    return re.sub(r"[^A-Za-z0-9-]", "-", path)


def is_windows_path(p: str) -> bool:
    return bool(re.match(r"^[A-Za-z]:[\\/]", p)) or p.startswith("\\\\")


def variants(p: str) -> Dict[str, str]:
    p = p.rstrip("\\/") if len(p) > 3 else p
    if is_windows_path(p):
        native = p.replace("/", "\\")
        return {"N": native, "J": native.replace("\\", "\\\\"), "F": native.replace("\\", "/")}
    return {"N": p, "J": p, "F": p}


class PathRewriter:
    """Converte fra forma locale e forma canonica (con segnaposto)."""

    def __init__(self, root: str, home: str) -> None:
        self.root = variants(root)
        self.home = variants(home)
        self.enc = encode_project_dir(self.root["N"])
        self.windows = is_windows_path(self.root["N"])
        flags = re.IGNORECASE if self.windows else 0
        # coppie (stringa, nome-variabile) ordinate per lunghezza decrescente
        cands: List[Tuple[str, str, str]] = []
        for var, vals in (("ROOT", self.root), ("HOME", self.home)):
            for kind in ("J", "N", "F"):
                cands.append((vals[kind], var, kind))
        cands.sort(key=lambda t: -len(t[0]))
        self._patterns: List[Tuple[re.Pattern, str, str, Dict[str, str]]] = []
        seen = set()
        for s, var, kind in cands:
            key = (s.lower() if self.windows else s, var)
            if key in seen:
                continue
            seen.add(key)
            # varianti coincidenti (POSIX): il tipo si decide dal contesto
            same = [k for k, v in (self.root if var == "ROOT" else self.home).items() if v == s]
            self._patterns.append((re.compile(_LEFT + re.escape(s) + _BOUNDARY, flags), var, kind,
                                   {"same": "".join(same)}))
        self._enc_re = re.compile(r"(?<![A-Za-z0-9-])" + re.escape(self.enc) + r"(?![A-Za-z0-9-])",
                                  flags)

    # ------------------------------------------------------------------ #
    def to_canonical(self, text: str, json_context: bool) -> str:
        text = text.replace(TOKEN_PREFIX, _ESC)
        # sostituzione in un'unica passata per non riscrivere segnaposto gia' inseriti
        parts: List[Tuple[int, int, str]] = []
        spans: List[Tuple[int, int]] = []  # intervalli gia' occupati, ordinati

        def claim(a: int, b: int) -> bool:
            i = bisect.bisect_left(spans, (a, b))
            if i > 0 and spans[i - 1][1] > a:
                return False
            if i < len(spans) and spans[i][0] < b:
                return False
            spans.insert(i, (a, b))
            return True

        for rx, var, kind, info in self._patterns:
            same = info["same"]
            if len(same) > 1:
                kind = "J" if (json_context and "J" in same) else ("N" if "N" in same else kind)
            for m in rx.finditer(text):
                if claim(m.start(), m.end()):
                    parts.append((m.start(), m.end(), f"@@CB.{var}.{kind}@@"))
        for m in self._enc_re.finditer(text):
            if claim(m.start(), m.end()):
                parts.append((m.start(), m.end(), "@@CB.ENC@@"))
        if not parts:
            return text
        parts.sort()
        out, pos = [], 0
        for a, b, tok in parts:
            out.append(text[pos:a])
            out.append(tok)
            pos = b
        out.append(text[pos:])
        return "".join(out)

    def to_local(self, text: str) -> str:
        def rep(m: "re.Match[str]") -> str:
            if m.group(1):
                return TOKEN_PREFIX
            if m.group(4):
                return self.enc
            vals = self.root if m.group(2) == "ROOT" else self.home
            return vals[m.group(3)]

        return _TOKEN_RE.sub(rep, text)

    # ------------------------------------------------------------------ #
    def canonical_bytes(self, data: bytes, ext: str) -> Tuple[bytes, bool]:
        """Restituisce (bytes canonici, riscritto?). I file non UTF-8 restano grezzi."""
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            return data, False
        out = self.to_canonical(text, ext.lower() in JSON_EXTS)
        return out.encode("utf-8"), True

    def local_bytes(self, data: bytes) -> bytes:
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            return data
        return self.to_local(text).encode("utf-8")


def norm_key_path(p: str) -> str:
    """Normalizza un percorso per il confronto (chiavi di ~/.claude.json)."""
    s = p.replace("\\", "/").rstrip("/")
    return s.lower() if is_windows_path(p) else s
