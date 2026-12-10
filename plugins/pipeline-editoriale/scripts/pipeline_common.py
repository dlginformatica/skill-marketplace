"""pipeline_common.py — utilità condivise dagli script della pipeline (stdlib + PyYAML)."""
import json
import re
import sys

# Console Windows (cp1252) e caratteri non ASCII nei report: forza UTF-8 su stdout/stderr (equivale a PYTHONUTF8=1)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

from pathlib import Path

import yaml

EMOJI_RE = re.compile(
    "(?:[\U0001F1E6-\U0001F1FF]{2})|[\U0001F300-\U0001FAFF\U00002600-\U000027BF]"
)  # una bandiera (coppia di regional indicator) conta 1; i variation selector non contano
URL_RE = re.compile(r"https?://\S+|www\.\S+")
SENT_SPLIT_RE = re.compile(r"(?<=[.!?…»])\s+(?=[A-ZÀ-Ý«\"'(])")
MD_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
MD_LIST_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")


def load_config(path):
    with Path(path).open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def read_text(path):
    raw = Path(path).read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"{path}: BOM UTF-8 presente (la pipeline richiede UTF-8 senza BOM)")
    return raw.decode("utf-8")


def strip_markdown(text):
    """Testo nudo per conteggi: via code fence, link markdown (tiene l'ancora), marcatori."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$", "", text, flags=re.M)  # righe separatrici di tabella
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.M)
    text = re.sub(r"[*_]{1,3}([^*_]+)[*_]{1,3}", r"\1", text)
    return text


def word_count(text):
    return len(re.findall(r"\b[\w'’-]+\b", strip_markdown(text)))


def sentences(text):
    body = strip_markdown(text)
    body = re.sub(r"\n+", " ", body)
    parts = [s.strip() for s in SENT_SPLIT_RE.split(body) if s.strip()]
    return parts


def get_channel(cfg, channel_id):
    for ch in cfg.get("channels", []):
        if ch["id"] == channel_id:
            return ch
    raise KeyError(f"canale '{channel_id}' non definito nel config")


def get_voice(cfg, voice_id=None):
    voices = cfg.get("voices", [])
    if voice_id:
        for v in voices:
            if v["id"] == voice_id:
                return v
    for v in voices:
        if v.get("default"):
            return v
    return voices[0] if voices else {}


class Report:
    """Raccoglie esiti PASS/FAIL/WARN e li stampa in testo o JSON."""

    def __init__(self, name, target):
        self.name = name
        self.target = str(target)
        self.items = []

    def add(self, check, ok, detail="", level="FAIL"):
        self.items.append({"check": check, "status": "PASS" if ok else level, "detail": detail})

    @property
    def failed(self):
        return [i for i in self.items if i["status"] == "FAIL"]

    @property
    def warnings(self):
        return [i for i in self.items if i["status"] == "WARN"]

    @property
    def ok(self):
        return not self.failed

    def emit(self, as_json=False):
        if as_json:
            print(json.dumps({"script": self.name, "target": self.target, "ok": self.ok, "warnings": len(self.warnings), "items": self.items}, ensure_ascii=False, indent=2))
        else:
            print(f"{self.name} — {self.target}: {'PASS' if self.ok else 'FAIL'} ({len(self.failed)} fallimenti, {len(self.warnings)} avvisi)")
            for i in self.items:
                mark = {"PASS": "  ok ", "FAIL": " FAIL", "WARN": " warn"}[i["status"]]
                print(f"{mark}  {i['check']}{(' — ' + i['detail']) if i['detail'] else ''}")
        return 0 if self.ok else 1


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)
