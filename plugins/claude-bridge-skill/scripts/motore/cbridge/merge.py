"""Unione (merge) di progetti Claude: sullo stesso PC fra progetti diversi, oppure con un
progetto di un altro PC, oppure con una qualunque cartella di progetto Claude.

Principio: nessuna informazione va persa. Ogni elemento dell'origine (file del progetto,
storia delle sessioni, memoria, voce di ~/.claude.json, todo, file-history, skill) viene
confrontato con la destinazione e:

  UGUALE          contenuto identico: nulla da fare
  DUPLICATO       l'origine ha lo stesso contenuto della destinazione sotto un altro nome:
                  segnalato, non copiato (con --keep-duplicates viene copiato comunque)
  AGGIUNTA        presente solo nell'origine: copiato nella destinazione
  UNIONE-TESTO    testo discorsivo (.md, .txt, CLAUDE.md, MEMORY.md, ...): unione riga per
                  riga che conserva l'ordine e aggiunge le righe e i blocchi mancanti
  UNIONE-JSON     .json e la voce di ~/.claude.json: fusione ricorsiva (chiavi unite, liste
                  unite senza doppioni); i valori in contrasto restano della destinazione e
                  la versione dell'origine viene salvata come copia
  UNIONE-STORIA   storie delle sessioni (.jsonl): righe unite senza doppioni (per uuid se
                  presente), ordinate per data se ogni riga ne ha una
  COPIA           file non unibili (codice, binari) o unione disattivata: la destinazione
                  resta com'e' e la versione dell'origine viene salvata accanto come
                  `nome.merge-<origine>-<AAAAMMGG-hhmmss>.est` (si risolve come un conflitto)
  SOSTITUZIONE    con --prefer source o --prefer newer, se vince l'origine: l'origine prende
                  il posto e la destinazione viene salvata come copia
  SIMILE          file solo nell'origine con un nome o un contenuto molto simile a un file
                  della destinazione: segnalato nel rapporto come possibile corrispondenza

Ogni file sovrascritto finisce comunque fra le versioni precedenti di Claude Bridge, e il
rapporto completo dell'unione viene salvato in <dati>/reports/.

Tutto avviene sulla forma canonica dei contenuti (percorsi del progetto e della cartella
utente sostituiti da segnaposto): i percorsi presenti nella storia e in CLAUDE.md
dell'origine vengono riscritti per la cartella della destinazione.
"""

from __future__ import annotations

import copy
import datetime as _dt
import difflib
import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import locks
from .common import CBError, human_bytes, now_iso, sha256_bytes, stamp
from .config import Config, safe_name
from .local import LocalProject

PROSE_EXTS = {".md", ".markdown", ".txt", ".rst", ".org", ".adoc", ""}
JSON_EXTS = {".json"}
JSONL_EXTS = {".jsonl"}
SIMILAR_MIN = 0.75
SIMILAR_MAX_BYTES = 256 * 1024
TEXT_MAX_BYTES = 8 * 1024 * 1024
ACTIONS = ("UGUALE", "DUPLICATO", "AGGIUNTA", "UNIONE-TESTO", "UNIONE-JSON",
           "UNIONE-STORIA", "COPIA", "SOSTITUZIONE", "SIMILE")
SPACES = {"f": "file del progetto", "h": "storia e memoria", "c": "voce di ~/.claude.json",
          "t": "todo", "fh": "file-history", "s": "skill", "x": "cartelle aggiuntive"}


# ---------------------------------------------------------------------- #
# Origini
# ---------------------------------------------------------------------- #
class Source:
    """Un progetto da cui leggere: inventario canonico e contenuti."""

    label = ""
    description = ""

    def items(self) -> Dict[str, Dict[str, Any]]:
        raise NotImplementedError

    def read(self, key: str) -> bytes:
        raise NotImplementedError

    def close(self) -> None:
        pass


class LocalSource(Source):
    def __init__(self, cfg: Config, project: str, label: str = "") -> None:
        self.lp = LocalProject(cfg, project)
        self.label = safe_name(label or project)
        self.description = f"progetto '{project}' di questo PC ({self.lp.root})"
        self._items: Optional[Dict[str, Dict[str, Any]]] = None

    def items(self) -> Dict[str, Dict[str, Any]]:
        if self._items is None:
            self._items = self.lp.manifest()
        return self._items

    def read(self, key: str) -> bytes:
        fh, _, _, _ = self.lp.open_read(key)
        with fh:
            return fh.read()


class FolderSource(LocalSource):
    """Una cartella qualunque (anche non configurata), letta come un progetto Claude."""

    def __init__(self, cfg: Config, path: str, label: str = "") -> None:
        p = Path(path).expanduser().resolve()
        if not p.is_dir():
            raise CBError(f"cartella inesistente: {p}")
        tmp_cfg = Config(cfg.home, copy.deepcopy(cfg.data))
        name = "__merge_" + safe_name(p.name)
        tmp_cfg.add_project(name, str(p))
        super().__init__(tmp_cfg, name, label or p.name)
        self.lp.no_cache = True
        self.description = f"cartella {p}"


class RemoteSource(Source):
    def __init__(self, cfg: Config, peer: str, project: str) -> None:
        from .engine import connect
        self.rp, _ = connect(cfg, peer)
        self.project = project
        self.label = safe_name(f"{peer}-{project}")
        self.description = f"progetto '{project}' del PC {peer}"
        self._man = self.rp.manifest(project)
        self._tmp = Path(tempfile.mkdtemp(prefix="cbmerge-"))

    def items(self) -> Dict[str, Dict[str, Any]]:
        return self._man.get("items", {})

    def read(self, key: str) -> bytes:
        dest = self._tmp / "x"
        exp = self.items().get(key, {}).get("h")
        h, _ = self.rp.get(self.project, key, dest, expect_sha=exp)
        data = dest.read_bytes()
        dest.unlink()
        if exp and sha256_bytes(data) != exp:
            raise CBError(f"{key}: contenuto ricevuto alterato")
        return data

    def close(self) -> None:
        self.rp.close()
        shutil.rmtree(self._tmp, ignore_errors=True)


def open_source(cfg: Config, ref: str, peer: Optional[str] = None) -> Source:
    """ref: nome di un progetto di questo PC, percorso di una cartella, oppure
    PC:progetto (o --peer) per un progetto di un altro PC."""
    if peer:
        return RemoteSource(cfg, peer, ref)
    if ":" in ref and not Path(ref).expanduser().exists() and \
            ref.split(":", 1)[0] in cfg.data["peers"]:
        pc, proj = ref.split(":", 1)
        return RemoteSource(cfg, pc, proj)
    if ref in cfg.data["projects"]:
        return LocalSource(cfg, ref)
    if Path(ref).expanduser().is_dir():
        return FolderSource(cfg, ref)
    raise CBError(f"origine '{ref}' non trovata: indicare un progetto di questo PC, una "
                  "cartella, oppure PC:progetto")


# ---------------------------------------------------------------------- #
# Algoritmi di unione
# ---------------------------------------------------------------------- #
def _ext(key: str) -> str:
    last = key.rsplit("/", 1)[-1]
    return Path(last).suffix.lower() if "." in last[1:] else ""


def kind_of(key: str) -> str:
    """prose | json | jsonl | other"""
    if key == "c/project.json":
        return "json"
    e = _ext(key)
    if e in JSONL_EXTS:
        return "jsonl"
    if e in JSON_EXTS:
        return "json"
    if e in PROSE_EXTS:
        return "prose"
    return "other"


def _decode(b: bytes) -> Optional[str]:
    if len(b) > TEXT_MAX_BYTES or b"\x00" in b[:8192]:
        return None
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return None


def merge_text(a: str, b: str, markers: bool = False, label_b: str = "origine"
               ) -> Tuple[str, int]:
    """Unione riga per riga senza antenato comune. Restituisce (testo, righe aggiunte).

    Si parte dalla destinazione `a`; i blocchi presenti solo in `b` vengono inseriti nel
    punto corrispondente; dove i due testi divergono si tengono entrambe le versioni
    (con markers=True racchiuse fra segni di conflitto, come in git).
    """
    nl = "\r\n" if "\r\n" in a else "\n"
    al = a.splitlines()
    bl = b.splitlines()
    present = {x.strip() for x in al if x.strip()}
    out: List[str] = []
    added = 0
    sm = difflib.SequenceMatcher(None, al, bl, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            out += al[i1:i2]
        elif tag == "delete":
            out += al[i1:i2]
        elif tag == "insert":
            new = [x for x in bl[j1:j2] if not x.strip() or x.strip() not in present]
            if any(x.strip() for x in new):
                out += new
                added += sum(1 for x in new if x.strip())
        else:  # replace
            new = [x for x in bl[j1:j2] if not x.strip() or x.strip() not in present]
            if not any(x.strip() for x in new):
                out += al[i1:i2]
            elif markers:
                out += ["<<<<<<< destinazione"] + al[i1:i2] + ["======="] + new + \
                       [f">>>>>>> {label_b}"]
                added += sum(1 for x in new if x.strip())
            else:
                out += al[i1:i2] + new
                added += sum(1 for x in new if x.strip())
    for x in out:
        if x.strip():
            present.add(x.strip())
    text = nl.join(out)
    if a.endswith(("\n", "\r\n")) or (not a and b.endswith("\n")):
        text += nl
    return text, added


def merge_json(a: Any, b: Any, prefer_b: bool = False, path: str = "$"
               ) -> Tuple[Any, List[str], int]:
    """Fusione ricorsiva: (risultato, percorsi in contrasto, elementi aggiunti)."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = dict(a)
        conflicts: List[str] = []
        added = 0
        for k, v in b.items():
            if k not in a:
                out[k] = v
                added += 1
            else:
                out[k], c, n = merge_json(a[k], v, prefer_b, f"{path}.{k}")
                conflicts += c
                added += n
        return out, conflicts, added
    if isinstance(a, list) and isinstance(b, list):
        seen = {json.dumps(x, sort_keys=True, ensure_ascii=False) for x in a}
        out_l = list(a)
        added = 0
        for x in b:
            s = json.dumps(x, sort_keys=True, ensure_ascii=False)
            if s not in seen:
                out_l.append(x)
                seen.add(s)
                added += 1
        return out_l, [], added
    if a == b:
        return a, [], 0
    return (b if prefer_b else a), [path], 0


def merge_jsonl(a: str, b: str) -> Tuple[str, int]:
    """Unione di storie di sessione: righe senza doppioni, ordinate per data se possibile."""
    nl = "\r\n" if "\r\n" in a else "\n"
    rows: List[Tuple[str, Optional[Dict[str, Any]]]] = []
    seen_line = set()
    seen_uuid = set()
    added = 0
    for origin, text in (("a", a), ("b", b)):
        for line in text.splitlines():
            if not line.strip() or line in seen_line:
                continue
            try:
                obj = json.loads(line)
            except ValueError:
                obj = None
            uid = obj.get("uuid") if isinstance(obj, dict) else None
            if uid and uid in seen_uuid:
                continue
            seen_line.add(line)
            if uid:
                seen_uuid.add(uid)
            rows.append((line, obj if isinstance(obj, dict) else None))
            if origin == "b":
                added += 1
    if rows and all(o is not None and isinstance(o.get("timestamp"), str) for _, o in rows):
        rows.sort(key=lambda r: r[1]["timestamp"])  # type: ignore[index]
    return nl.join(r[0] for r in rows) + (nl if rows else ""), added


def merge_key(key: str, label: str) -> str:
    head, _, last = key.rpartition("/")
    stem, dot, ext = last.rpartition(".")
    if not dot or not stem:
        stem, ext = last, ""
    tag = f".merge-{label}-{stamp()}"
    name = f"{stem}{tag}.{ext}" if ext else f"{stem}{tag}"
    return f"{head}/{name}" if head else name


def _similarity(a: bytes, b: bytes) -> float:
    ta, tb = _decode(a), _decode(b)
    if ta is None or tb is None:
        return 0.0
    return difflib.SequenceMatcher(None, ta, tb, autojunk=False).quick_ratio() and \
        difflib.SequenceMatcher(None, ta[:20000], tb[:20000], autojunk=False).ratio()


# ---------------------------------------------------------------------- #
# Piano ed esecuzione
# ---------------------------------------------------------------------- #
class MergePlan:
    def __init__(self, source: Source, target_desc: str) -> None:
        self.source = source.description
        self.target = target_desc
        self.actions: List[Dict[str, Any]] = []
        self.kept = 0                 # elementi solo nella destinazione (restano)
        self.errors: List[str] = []
        self.applied = False
        self.report_path = ""

    def add(self, action: str, key: str, detail: str = "", **kw: Any) -> None:
        d = {"action": action, "key": key, "detail": detail}
        d.update(kw)
        self.actions.append(d)

    def counts(self) -> Dict[str, int]:
        c: Dict[str, int] = {}
        for a in self.actions:
            c[a["action"]] = c.get(a["action"], 0) + 1
        return c

    def changes(self) -> List[Dict[str, Any]]:
        return [a for a in self.actions if a["action"] not in ("UGUALE", "DUPLICATO",
                                                                "SIMILE")]

    def summary(self) -> List[str]:
        c = self.counts()
        lines = [f"Unione: da {self.source}", f"        in {self.target}"]
        lines.append("Esito: " + (", ".join(f"{k} {c[k]}" for k in ACTIONS if c.get(k))
                                  or "nessuna differenza")
                     + f"; elementi solo nella destinazione (restano): {self.kept}")
        by_space: Dict[str, int] = {}
        for a in self.changes():
            sp = a["key"].split("/", 1)[0]
            by_space[sp] = by_space.get(sp, 0) + 1
        if by_space:
            lines.append("Cambia: " + ", ".join(f"{SPACES.get(k, k)} {v}"
                                                 for k, v in sorted(by_space.items())))
        nb = sum(int(a.get("bytes", 0)) for a in self.changes())
        if nb:
            lines.append(f"Dati scritti nella destinazione: circa {human_bytes(nb)}")
        return lines

    def to_dict(self) -> Dict[str, Any]:
        return {"source": self.source, "target": self.target, "counts": self.counts(),
                "kept": self.kept, "actions": self.actions, "errors": self.errors,
                "applied": self.applied, "report": self.report_path}


def plan_merge(target_items: Dict[str, Dict[str, Any]], src: Source,
               target_read: Callable[[str], bytes], prefer: str = "target",
               code: str = "copy", similar: bool = True, keep_duplicates: bool = False,
               spaces: Optional[List[str]] = None, target_desc: str = "") -> MergePlan:
    """Calcola cosa succede, senza scrivere nulla.

    prefer: target | source | newer (vale per i file che non si possono unire)
    code: copy | markers (file di codice o non discorsivi con contenuto diverso)
    """
    if prefer not in ("target", "source", "newer"):
        raise CBError("prefer: target, source o newer")
    if code not in ("copy", "markers"):
        raise CBError("code: copy o markers")
    S = {k: v for k, v in src.items().items()
         if not spaces or k.split("/", 1)[0] in spaces}
    T = dict(target_items)
    plan = MergePlan(src, target_desc)
    by_hash: Dict[str, str] = {}
    for k, v in T.items():
        by_hash.setdefault(v.get("h", ""), k)
    plan.kept = sum(1 for k in T if k not in S)
    t_names: Dict[str, List[str]] = {}
    for k in T:
        if k.startswith("f/"):
            t_names.setdefault(k.rsplit("/", 1)[-1].lower(), []).append(k)
            t_names.setdefault(Path(k).stem.lower(), []).append(k)
    for key in sorted(S):
        s = S[key]
        size = int(s.get("s", 0) or 0)
        if key in T:
            t = T[key]
            if t.get("h") == s.get("h"):
                plan.add("UGUALE", key)
                continue
            kd = kind_of(key)
            saved = by_hash.get(s.get("h", ""))
            if saved and saved != key:
                plan.add("DUPLICATO", key, f"la versione dell'origine e' gia' presente come "
                         f"{saved}")
                continue
            if kd in ("prose", "json", "jsonl") and _already_contained(
                    kd, key, src, target_read, code):
                plan.add("UGUALE", key, "la destinazione contiene gia' tutto l'origine")
                continue
            newer_src = float(s.get("m") or 0) > float(t.get("m") or 0)
            src_wins = prefer == "source" or (prefer == "newer" and newer_src)
            if kd == "prose" or (kd == "other" and code == "markers"):
                plan.add("UNIONE-TESTO", key, "righe dell'origine aggiunte nel punto "
                         "corrispondente" + (" (con segni di conflitto)" if kd == "other"
                                             else ""), bytes=size, markers=(kd == "other"))
            elif kd == "json":
                plan.add("UNIONE-JSON", key, "chiavi e liste unite; i valori in contrasto "
                         "restano della " + ("origine" if src_wins else "destinazione")
                         + " (l'altra versione salvata come copia)", bytes=size,
                         prefer_source=src_wins)
            elif kd == "jsonl":
                plan.add("UNIONE-STORIA", key, "righe unite senza doppioni", bytes=size)
            elif src_wins:
                plan.add("SOSTITUZIONE", key, "vince l'origine ("
                         + ("piu' recente" if prefer == "newer" else "scelta") + "); la "
                         "destinazione resta come copia .merge-", bytes=size)
            else:
                plan.add("COPIA", key, "la destinazione resta; l'origine salvata come "
                         "copia .merge- accanto", bytes=size)
            continue
        dup = by_hash.get(s.get("h", ""))
        if dup and not keep_duplicates:
            plan.add("DUPLICATO", key, f"stesso contenuto gia' presente come {dup}")
            continue
        plan.add("AGGIUNTA", key, "solo nell'origine", bytes=size)
        if similar and key.startswith("f/"):
            last = key.rsplit("/", 1)[-1].lower()
            cands = list(dict.fromkeys(t_names.get(last, []) + t_names.get(
                Path(key).stem.lower(), [])))[:5]
            if cands:
                plan.add("SIMILE", key, "nome simile a " + ", ".join(cands)
                         + ": verificare se e' lo stesso documento", matches=cands)
    if similar:
        _content_similarity(plan, S, T, src, target_read)
    return plan


def _already_contained(kd: str, key: str, src: Source, target_read: Callable[[str], bytes],
                       code: str) -> bool:
    """True se l'unione non cambierebbe la destinazione (gia' unita in precedenza)."""
    try:
        ta, tb = _decode(target_read(key)), _decode(src.read(key))
    except (OSError, CBError):
        return False
    if ta is None or tb is None:
        return False
    if kd == "prose":
        return merge_text(ta, tb)[1] == 0
    if kd == "jsonl":
        return merge_jsonl(ta, tb)[1] == 0
    try:
        ja, jb = json.loads(ta), json.loads(tb)
    except ValueError:
        return False
    merged, conflicts, added = merge_json(ja, jb)
    # la voce di ~/.claude.json non genera copie: i valori in contrasto non cambiano nulla
    return added == 0 and (not conflicts or key == "c/project.json")


def _content_similarity(plan: MergePlan, S: Dict[str, Dict[str, Any]],
                        T: Dict[str, Dict[str, Any]], src: Source,
                        target_read: Callable[[str], bytes], budget: int = 400) -> None:
    """Possibili corrispondenze per contenuto fra file aggiunti e file della destinazione
    con nome diverso (testi piccoli, numero di confronti limitato)."""
    added = [a["key"] for a in plan.actions if a["action"] == "AGGIUNTA"
             and a["key"].startswith("f/") and kind_of(a["key"]) in ("prose", "json", "other")
             and 0 < int(S[a["key"]].get("s", 0) or 0) <= SIMILAR_MAX_BYTES]
    flagged = {a["key"] for a in plan.actions if a["action"] == "SIMILE"}
    tkeys = [k for k, v in T.items() if k.startswith("f/")
             and 0 < int(v.get("s", 0) or 0) <= SIMILAR_MAX_BYTES]
    if not added or not tkeys:
        return
    cache: Dict[str, bytes] = {}
    done = 0
    for k in added:
        if k in flagged:
            continue
        sk = int(S[k].get("s", 0))
        best: Tuple[float, str] = (0.0, "")
        for tk_ in tkeys:
            tsz = int(T[tk_].get("s", 0))
            if _ext(tk_) != _ext(k) or min(sk, tsz) < 0.5 * max(sk, tsz):
                continue
            if done >= budget:
                return
            done += 1
            try:
                if k not in cache:
                    cache[k] = src.read(k)
                if tk_ not in cache:
                    cache[tk_] = target_read(tk_)
            except (OSError, CBError):
                continue
            r = _similarity(cache[k], cache[tk_])
            if r > best[0]:
                best = (r, tk_)
        if best[0] >= SIMILAR_MIN:
            plan.add("SIMILE", k, f"contenuto simile al {int(best[0] * 100)}% a {best[1]}: "
                     "forse lo stesso documento con un altro nome", matches=[best[1]])


def apply_merge(cfg: Config, plan: MergePlan, src: Source, target: LocalProject,
                target_read: Callable[[str], bytes],
                target_items: Dict[str, Dict[str, Any]],
                copy_target_items: bool = False,
                progress: Optional[Callable[[int, int, str], None]] = None) -> MergePlan:
    """Esegue il piano sulla destinazione `target` (progetto di questo PC)."""
    if target.readonly:
        raise CBError(f"'{target.name}' e' prenotato da {target.pcfg['ownership']['owner']}: "
                      "prenderlo in carico prima di unirvi un altro progetto")
    owner = f"merge:{os.getpid()}"
    if not locks.acquire(cfg, target.name, owner):
        raise CBError(f"progetto '{target.name}' gia' in sync ({locks.holder(cfg, target.name)})"
                      ": riprovare fra poco")
    label = safe_name(src.label)[:40] or "origine"
    todo = plan.changes()
    total = len(todo) + (len(target_items) if copy_target_items else 0)
    n = 0

    def tick(key: str) -> None:
        nonlocal n
        n += 1
        if progress:
            progress(n, total, key)

    def put(key: str, data: bytes, mtime: Optional[float] = None) -> None:
        target.write_bytes(key, data, mtime, target.current(key))
    from . import restorepoints
    rpoint = restorepoints.begin(cfg, target.name, f"unione da {src.label}", target)
    try:
        if copy_target_items:
            # unione in un progetto nuovo: prima il contenuto della destinazione scelta
            for key, v in sorted(target_items.items()):
                try:
                    put(key, target_read(key), float(v.get("m") or 0) or None)
                except Exception as exc:  # noqa: BLE001
                    plan.errors.append(f"{key}: {exc}")
                tick(key)
        for a in todo:
            key = a["key"]
            try:
                sdata = src.read(key)
                smt = float(src.items().get(key, {}).get("m") or 0) or None
                act = a["action"]
                if act == "AGGIUNTA":
                    put(key, sdata, smt)
                elif act == "COPIA":
                    ck = merge_key(key, label)
                    put(ck, sdata, smt)
                    a["copy"] = ck
                elif act == "SOSTITUZIONE":
                    tdata = target_read(key)
                    ck = merge_key(key, "destinazione")
                    put(ck, tdata)
                    put(key, sdata, smt)
                    a["copy"] = ck
                elif act == "UNIONE-TESTO":
                    tdata = target_read(key)
                    ta, tb = _decode(tdata), _decode(sdata)
                    if ta is None or tb is None:
                        ck = merge_key(key, label)
                        put(ck, sdata, smt)
                        a.update(action="COPIA", copy=ck, detail="non e' testo UTF-8: "
                                 "origine salvata come copia")
                    else:
                        merged, added = merge_text(ta, tb, bool(a.get("markers")),
                                                   f"origine {label}")
                        put(key, merged.encode("utf-8"))
                        a["detail"] = f"{added} righe aggiunte dall'origine"
                elif act == "UNIONE-JSON":
                    tdata = target_read(key)
                    try:
                        ja = json.loads(tdata.decode("utf-8"))
                        jb = json.loads(sdata.decode("utf-8"))
                    except (ValueError, UnicodeDecodeError):
                        ck = merge_key(key, label)
                        put(ck, sdata, smt)
                        a.update(action="COPIA", copy=ck, detail="JSON non leggibile: "
                                 "origine salvata come copia")
                    else:
                        merged_j, conflicts, added = merge_json(ja, jb,
                                                                bool(a.get("prefer_source")))
                        indent = 2 if b"\n" in tdata[:200] else None
                        put(key, (json.dumps(merged_j, ensure_ascii=False, indent=indent)
                                  + ("\n" if tdata.endswith(b"\n") else "")).encode("utf-8"))
                        a["detail"] = f"{added} elementi aggiunti"
                        if conflicts and key != "c/project.json":
                            loser = tdata if a.get("prefer_source") else sdata
                            ck = merge_key(key, "destinazione" if a.get("prefer_source")
                                           else label)
                            put(ck, loser)
                            a["copy"] = ck
                        if conflicts:
                            a["detail"] += ("; valori in contrasto: " + ", ".join(conflicts[:8])
                                            + (" ..." if len(conflicts) > 8 else ""))
                            a["conflicts"] = conflicts
                elif act == "UNIONE-STORIA":
                    tdata = target_read(key)
                    ta, tb = _decode(tdata), _decode(sdata)
                    if ta is None or tb is None:
                        ck = merge_key(key, label)
                        put(ck, sdata, smt)
                        a.update(action="COPIA", copy=ck)
                    else:
                        merged, added = merge_jsonl(ta, tb)
                        put(key, merged.encode("utf-8"))
                        a["detail"] = f"{added} righe aggiunte dall'origine"
            except Exception as exc:  # noqa: BLE001 - un elemento non ferma gli altri
                plan.errors.append(f"{key}: {exc}")
            tick(key)
    finally:
        if rpoint is not None:
            rpoint.save()
        locks.release(cfg, target.name, owner)
    plan.applied = True
    plan.report_path = str(write_report(cfg, plan, target.name))
    return plan


def write_report(cfg: Config, plan: MergePlan, name: str) -> Path:
    d = cfg.home / "reports"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"unione-{safe_name(name)}-{_dt.datetime.now().strftime('%Y%m%d-%H%M%S')}.md"
    lines = [f"# Rapporto di unione ({now_iso()})", ""] + [f"- {x}" for x in plan.summary()]
    for act in ACTIONS:
        rows = [a for a in plan.actions if a["action"] == act]
        if not rows or act == "UGUALE":
            continue
        lines += ["", f"## {act} ({len(rows)})", ""]
        for a in rows[:5000]:
            extra = f" -> copia {a['copy']}" if a.get("copy") else ""
            lines.append(f"- `{a['key']}`: {a['detail']}{extra}")
    if plan.errors:
        lines += ["", f"## Errori ({len(plan.errors)})", ""] + [f"- {e}" for e in plan.errors]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


def merge(cfg: Config, source_ref: str, target: Optional[str] = None,
          peer: Optional[str] = None, into: Optional[str] = None,
          into_path: Optional[str] = None, prefer: str = "target", code: str = "copy",
          similar: bool = True, keep_duplicates: bool = False,
          spaces: Optional[List[str]] = None, dry_run: bool = False,
          progress: Optional[Callable[[int, int, str], None]] = None) -> MergePlan:
    """Unisce `source_ref` in `target` (progetto di questo PC), oppure, con `into`, unisce
    target e origine in un progetto nuovo lasciando intatti entrambi."""
    if not target:
        raise CBError("indicare il progetto di destinazione")
    if target not in cfg.data["projects"]:
        raise CBError(f"progetto '{target}' non configurato su questo PC")
    src = open_source(cfg, source_ref, peer)
    try:
        base = LocalProject(cfg, target)
        if isinstance(src, LocalSource) and not isinstance(src, FolderSource) and \
                src.lp.name == target:
            raise CBError("origine e destinazione sono lo stesso progetto")
        if isinstance(src, FolderSource) and src.lp.root == base.root:
            raise CBError("origine e destinazione sono la stessa cartella")
        t_items = base.manifest()

        def t_read(key: str) -> bytes:
            fh, _, _, _ = base.open_read(key)
            with fh:
                return fh.read()
        if into:
            name = safe_name(into)
            if name in cfg.data["projects"]:
                raise CBError(f"il progetto '{name}' esiste gia': scegliere un altro nome")
            dest = Path(into_path or (cfg.projects_root / name)).expanduser()
            if dest.exists() and any(dest.iterdir()):
                raise CBError(f"la cartella {dest} non e' vuota")
            desc = f"nuovo progetto '{name}' ({dest}) = '{target}' + origine"
        else:
            desc = f"progetto '{target}' di questo PC ({base.root})"
        plan = plan_merge(t_items, src, t_read, prefer, code, similar, keep_duplicates,
                          spaces, desc)
        if dry_run:
            return plan
        if into:
            dest.mkdir(parents=True, exist_ok=True)
            comps = copy.deepcopy(base.comps)
            cfg.add_project(name, str(dest), comps, kind=base.kind)
            cfg.project(name)["exclude"] = list(base.pcfg.get("exclude", []))
            cfg.save()
            new_lp = LocalProject(cfg, name)
            return apply_merge(cfg, plan, src, new_lp, t_read, t_items,
                               copy_target_items=True, progress=progress)
        return apply_merge(cfg, plan, src, base, t_read, t_items, progress=progress)
    finally:
        src.close()


def _changes(base: List[str], other: List[str]) -> List[Tuple[int, int, List[str]]]:
    """Modifiche di `other` rispetto a `base`: (inizio, fine nella base, righe nuove)."""
    sm = difflib.SequenceMatcher(None, base, other, autojunk=False)
    return [(i1, i2, other[j1:j2]) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal"]


def merge3(base: str, a: str, b: str) -> Optional[str]:
    """Unione a tre vie riga per riga (dalla 4.0): applica alla base le modifiche di `a` e
    quelle di `b`. Riconosce cancellazioni e spostamenti voluti da una sola parte. Se le
    due parti modificano in modo diverso le stesse righe (o righe contigue) restituisce None
    e il chiamante ripiega sulla copia di conflitto: nessuna scelta arbitraria."""
    if a == b:
        return a
    if a == base:
        return b
    if b == base:
        return a
    nl = "\r\n" if "\r\n" in (a or base) else "\n"
    bl, al, ol = base.splitlines(), a.splitlines(), b.splitlines()
    ca, cb = _changes(bl, al), _changes(bl, ol)
    merged: List[Tuple[int, int, List[str]]] = []
    i = j = 0
    while i < len(ca) or j < len(cb):
        x = ca[i] if i < len(ca) else None
        y = cb[j] if j < len(cb) else None
        if x is not None and y is not None:
            # sovrapposte o adiacenti sullo stesso punto della base
            if x[0] <= y[1] and y[0] <= x[1]:
                if x == y:
                    merged.append(x)
                    i += 1
                    j += 1
                    continue
                return None
            if x[0] < y[0]:
                merged.append(x)
                i += 1
            else:
                merged.append(y)
                j += 1
        elif x is not None:
            merged.append(x)
            i += 1
        else:
            merged.append(y)  # type: ignore[arg-type]
            j += 1
    out: List[str] = []
    pos = 0
    for s, e, lines in merged:
        out += bl[pos:s]
        out += lines
        pos = e
    out += bl[pos:]
    text = nl.join(out)
    ends = a.endswith(("\n", "\r\n")) or b.endswith(("\n", "\r\n"))
    return text + nl if ends and out else text
