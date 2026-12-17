"""Vista locale di un progetto Claude: inventario, lettura e scrittura degli elementi.

Ogni elemento sincronizzato ha una CHIAVE logica indipendente dal PC:

  f/<rel>             file della cartella di progetto
  h/<rel>             storia di Claude Code: ~/.claude/projects/<cartella-codificata>/
                      (sessioni .jsonl, sottoagenti, memoria di progetto)
  c/project.json      voce del progetto in ~/.claude.json (MCP, permessi, trust)
  t/<file>            todo delle sessioni del progetto (~/.claude/todos/)
  fh/<sessione>/<rel> file-history delle sessioni del progetto (~/.claude/file-history/)
  s/<skill>/<rel>     skill utente selezionate (~/.claude/skills/)
  x/<nome>/<rel>      cartelle aggiuntive configurate (es. dati di Cowork)

Gli hash sono calcolati sulla forma canonica (paths.PathRewriter) per gli
elementi testuali che contengono percorsi assoluti, sui byte grezzi per gli
altri.
"""

from __future__ import annotations

import fnmatch
import io
import json
import os
import re
import shutil
import tempfile
import threading
from pathlib import Path
from typing import Any, BinaryIO, Callable, Dict, List, Optional, Tuple

from .common import CBError, atomic_write_bytes, load_json, save_json, sha256_bytes, \
    sha256_file, stamp
from . import ownership
from .config import DEFAULT_EXCLUDES, VOLATILE_PREFIXES, Config
from .paths import TEXT_EXTS, PathRewriter, encode_project_dir, is_windows_path, norm_key_path

REWRITE_IN_FILES = [".claude/*", "CLAUDE.md", "CLAUDE.local.md", ".mcp.json"]
_COPY_TAG = re.compile(r"\.(?:conflict|versione|merge)-[^/]*?-\d{8}-\d{6}(?=(?:\.[^./]*)?$)")
_KEY_PART = re.compile(r"^[^\x00-\x1f<>:\"|?*\\]+$")
_UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
_WIN_RESERVED = {"con", "prn", "aux", "nul"} | {f"com{i}" for i in range(1, 10)} | \
    {f"lpt{i}" for i in range(1, 10)}


class Conflict(Exception):
    """Lo stato corrente non corrisponde a quello atteso (compare-and-swap)."""


def validate_key(key: str) -> Tuple[str, List[str]]:
    if not key or len(key) > 1024 or key.startswith("/") or "\\" in key:
        raise CBError(f"chiave non valida: {key!r}")
    parts = key.split("/")
    for p in parts:
        if p in ("", ".", "..") or not _KEY_PART.match(p) or p.rstrip(" .") != p:
            raise CBError(f"chiave non valida: {key!r}")
        if p.split(".")[0].lower() in _WIN_RESERVED:
            raise CBError(f"chiave con nome riservato Windows: {key!r}")
    if parts[0] not in ("f", "h", "c", "t", "fh", "s", "x"):
        raise CBError(f"spazio della chiave sconosciuto: {key!r}")
    return parts[0], parts[1:]


def conflict_key(key: str, machine: str) -> str:
    head, _, last = key.rpartition("/")
    stem, dot, ext = last.rpartition(".")
    if not dot or not stem:
        stem, ext = last, ""
    tag = f".conflict-{machine}-{stamp()}"
    name = f"{stem}{tag}.{ext}" if ext else f"{stem}{tag}"
    return f"{head}/{name}" if head else name


def _match_exclude(rel: str, patterns: List[str]) -> bool:
    parts = rel.split("/")
    name = parts[-1]
    for pat in patterns:
        if pat.endswith("/"):
            d = pat[:-1]
            if "/" in d:
                if rel.startswith(d + "/"):
                    return True
            elif any(fnmatch.fnmatchcase(p, d) for p in parts[:-1]):
                return True
        elif "/" in pat:
            if fnmatch.fnmatchcase(rel, pat):
                return True
        elif fnmatch.fnmatchcase(name, pat):
            return True
    return False


def _match_include(rel: str, patterns: List[str]) -> bool:
    if not patterns:
        return True
    for pat in patterns:
        if pat.endswith("/"):
            if rel.startswith(pat):
                return True
        elif rel == pat or fnmatch.fnmatchcase(rel, pat):
            return True
    return False


class LocalProject:
    """Un progetto configurato su questo PC."""

    _locks: Dict[str, threading.RLock] = {}
    _locks_guard = threading.Lock()

    def __init__(self, cfg: Config, name: str) -> None:
        self.cfg = cfg
        self.name = name
        self.pcfg = cfg.project(name)
        self.kind = self.pcfg.get("type", "project")
        self.root = Path(self.pcfg["path"]).expanduser()
        self.comps = self.pcfg["components"]
        self.home = cfg.user_home
        self.rw = PathRewriter(str(self.root), str(self.home))
        self.claude_dir = cfg.claude_dir
        self.claude_json = cfg.claude_json
        self.max_bytes = int(float(cfg.data["sync"]["max_file_mb"]) * 1024 * 1024)
        self.excludes = DEFAULT_EXCLUDES + list(self.pcfg.get("exclude", []))
        if self.kind == "global":
            self.excludes = [e for e in self.excludes if e not in (".claude/",)]
        self.includes = list(self.pcfg.get("include", []))
        self._cache_path = cfg.state_dir() / f"cache-{name}.json"
        self._cache: Dict[str, List[Any]] = load_json(self._cache_path, {}) or {}
        self._cache_dirty = False
        self.skipped: List[str] = []
        self.no_cache = False   # True: rilegge e ricalcola l'impronta di ogni file (verifica)
        # chiamata prima di ogni modifica locale (punti di ripristino, dalla 4.0)
        self.on_change: Optional[Callable[[str], None]] = None
        with LocalProject._locks_guard:
            self.lock = LocalProject._locks.setdefault(name, threading.RLock())

    @property
    def readonly(self) -> bool:
        o = self.pcfg.get("ownership") or {}
        return bool(o.get("owner")) and o.get("owner") != self.cfg.machine

    # ------------------------------------------------------------------ #
    # Percorsi
    # ------------------------------------------------------------------ #
    @property
    def history_dir(self) -> Path:
        base = self.claude_dir / "projects"
        enc = encode_project_dir(self.rw.root["N"])
        if base.is_dir():
            if (base / enc).is_dir():
                return base / enc
            if is_windows_path(self.rw.root["N"]):
                for d in base.iterdir():
                    if d.is_dir() and d.name.lower() == enc.lower():
                        return d
        return base / enc

    def _space_base(self, key: str) -> Path:
        space, parts = validate_key(key)
        if space == "f":
            return self.root
        if space == "h":
            return self.history_dir
        if space == "t":
            return self.claude_dir / "todos"
        if space == "fh":
            return self.claude_dir / "file-history" / parts[0]
        if space == "s":
            return self.claude_dir / "skills" / parts[0]
        p, _ = self.resolve(key)
        assert p is not None
        return p.parents[len(parts) - 2]

    def resolve(self, key: str) -> Tuple[Optional[Path], str]:
        """Restituisce (percorso locale, modo) con modo in raw|rewrite|virtual."""
        space, parts = validate_key(key)
        rel = "/".join(parts)
        if space == "f":
            # una copia di conflitto (o una versione tenuta) segue il modo dell'originale:
            # CLAUDE.conflict-PC-AAAAMMGG-hhmmss.md contiene percorsi come CLAUDE.md
            base_rel = _COPY_TAG.sub("", rel)
            mode = "rewrite" if (_match_include(base_rel, REWRITE_IN_FILES) and
                                 Path(base_rel).suffix.lower() in TEXT_EXTS | {""}) else "raw"
            if self.kind == "global":
                mode = "rewrite" if Path(rel).suffix.lower() in TEXT_EXTS else "raw"
            return self.root.joinpath(*parts), mode
        if space == "h":
            mode = "rewrite" if Path(rel).suffix.lower() in TEXT_EXTS else "raw"
            return self.history_dir.joinpath(*parts), mode
        if space == "c":
            if rel != "project.json":
                raise CBError(f"chiave non valida: {key!r}")
            return None, "virtual"
        if space == "t":
            if len(parts) != 1:
                raise CBError(f"chiave non valida: {key!r}")
            return self.claude_dir / "todos" / parts[0], "rewrite"
        if space == "fh":
            if len(parts) < 2:
                raise CBError(f"chiave non valida: {key!r}")
            return self.claude_dir.joinpath("file-history", *parts), "raw"
        if space == "s":
            if len(parts) < 2:
                raise CBError(f"chiave non valida: {key!r}")
            return self.claude_dir.joinpath("skills", *parts), "raw"
        if space == "x":
            extras = {e["name"]: e["path"] for e in self.comps.get("extra", []) or []}
            if parts[0] not in extras or len(parts) < 2:
                raise CBError(f"cartella aggiuntiva non configurata: {parts[0]!r}")
            return Path(extras[parts[0]]).expanduser().joinpath(*parts[1:]), "raw"
        raise CBError(f"chiave non valida: {key!r}")

    # ------------------------------------------------------------------ #
    # Inventario
    # ------------------------------------------------------------------ #
    def _walk(self, base: Path, prefix: str, out: Dict[str, Dict[str, Any]],
              use_filters: bool = True) -> None:
        if not base.is_dir():
            return
        for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
            d = Path(dirpath)
            rel_dir = d.relative_to(base).as_posix()
            rel_dir = "" if rel_dir == "." else rel_dir
            keep = []
            for dn in dirnames:
                rel = f"{rel_dir}/{dn}" if rel_dir else dn
                if (d / dn).is_symlink():
                    continue
                if use_filters and _match_exclude(rel + "/x", self.excludes):
                    continue
                keep.append(dn)
            dirnames[:] = sorted(keep)
            for fn in sorted(filenames):
                rel = f"{rel_dir}/{fn}" if rel_dir else fn
                p = d / fn
                if fn.startswith(".cbtmp-"):
                    continue
                if use_filters and (_match_exclude(rel, self.excludes) or
                                    not _match_include(rel, self.includes)):
                    continue
                if p.is_symlink():
                    continue
                key = f"{prefix}/{rel}"
                try:
                    validate_key(key)
                except CBError:
                    self.skipped.append(f"{key} (nome non portabile)")
                    continue
                self._add(key, p, out)

    def _add(self, key: str, p: Path, out: Dict[str, Dict[str, Any]]) -> None:
        try:
            st = p.stat()
        except OSError as exc:
            self.skipped.append(f"{key} ({exc.__class__.__name__})")
            return
        if st.st_size > self.max_bytes:
            self.skipped.append(f"{key} (oltre il limite di {self.max_bytes // 1048576} MB)")
            return
        _, mode = self.resolve(key)
        ck = str(p)
        c = self._cache.get(ck)
        # identita' del file: oltre a dimensione e mtime, numero di file (inode / indice
        # NTFS) e ctime. Un file sostituito per rinomina con contenuto diverso ma stessa
        # dimensione e stessa mtime (orologio a grana grossa, mtime copiata dall'altro PC)
        # e' un file nuovo e va riletto.
        ident = [st.st_ino, st.st_ctime_ns]
        if not self.no_cache and c and len(c) >= 6 and c[0] == st.st_size and \
                c[1] == st.st_mtime_ns and c[3] == mode and c[5] == ident:
            h, size = c[2], c[4]
        else:
            try:
                if mode == "rewrite":
                    data, _ = self.rw.canonical_bytes(p.read_bytes(), p.suffix)
                    h, size = sha256_bytes(data), len(data)
                else:
                    h, size = sha256_file(p), st.st_size
            except OSError as exc:
                self.skipped.append(f"{key} (illeggibile: {exc.__class__.__name__})")
                return
            self._cache[ck] = [st.st_size, st.st_mtime_ns, h, mode, size, ident]
            self._cache_dirty = True
        out[key] = {"h": h, "s": size, "m": st.st_mtime}

    def scope(self) -> Dict[str, Any]:
        """Spazi di chiavi gestiti da questo lato: il sync tocca solo l'intersezione."""
        c = self.comps
        spaces = []
        if c.get("files", True):
            spaces.append("f")
        if self.kind == "project":
            for flag, sp in (("history", "h"), ("claude_json", "c"), ("todos", "t"),
                             ("file_history", "fh")):
                if c.get(flag, True):
                    spaces.append(sp)
        skills = c.get("skills") or []
        if skills:
            spaces.append("s")
        extras = [e["name"] for e in c.get("extra", []) or []]
        if extras:
            spaces.append("x")
        out = {"spaces": spaces, "skills": skills if skills == "all" else list(skills),
               "extra": extras}
        sess = c.get("sessions")
        if isinstance(sess, list):
            # sessioni selettive (dalla 4.0): solo le conversazioni elencate
            out["sessions"] = list(sess)
        return out

    def session_ids(self) -> List[str]:
        hd = self.history_dir
        if not hd.is_dir():
            return []
        return sorted(p.stem for p in hd.glob("*.jsonl") if _UUID_RE.match(p.stem))

    def manifest(self) -> Dict[str, Dict[str, Any]]:
        with self.lock:
            self.skipped = []
            out: Dict[str, Dict[str, Any]] = {}
            c = self.comps
            if c.get("files", True):
                self.root.mkdir(parents=True, exist_ok=True)
                self._walk(self.root, "f", out)
            if self.kind == "project":
                if c.get("history", True):
                    self._walk(self.history_dir, "h", out, use_filters=False)
                sids = self.session_ids()
                if c.get("todos", True) and sids:
                    td = self.claude_dir / "todos"
                    if td.is_dir():
                        for p in sorted(td.iterdir()):
                            if p.is_file() and any(p.name.startswith(s) for s in sids):
                                self._add(f"t/{p.name}", p, out)
                if c.get("file_history", True):
                    for sid in sids:
                        self._walk(self.claude_dir / "file-history" / sid, f"fh/{sid}", out,
                                   use_filters=False)
                if c.get("claude_json", True):
                    v = self._virtual_read()
                    if v is not None:
                        data, mtime = v
                        out["c/project.json"] = {"h": sha256_bytes(data), "s": len(data),
                                                 "m": mtime}
            skills = c.get("skills") or []
            sdir = self.claude_dir / "skills"
            if skills and sdir.is_dir():
                names = [p.name for p in sdir.iterdir() if p.is_dir()] if skills == "all" \
                    else list(skills)
                for n in sorted(names):
                    self._walk(sdir / n, f"s/{n}", out)
            for e in c.get("extra", []) or []:
                self._walk(Path(e["path"]).expanduser(), f"x/{e['name']}", out)
            self._flush_cache()
            return out

    def _flush_cache(self) -> None:
        if self._cache_dirty:
            # ripulisce le voci di file spariti per contenere la cache
            if len(self._cache) > 50000:
                self._cache = {k: v for k, v in self._cache.items() if os.path.exists(k)}
            save_json(self._cache_path, self._cache)
            self._cache_dirty = False

    # ------------------------------------------------------------------ #
    # Voce virtuale c/project.json
    # ------------------------------------------------------------------ #
    def _find_cj_key(self, projects: Dict[str, Any]) -> Optional[str]:
        target = norm_key_path(self.rw.root["N"])
        for k in projects:
            if norm_key_path(k) == target:
                return k
        return None

    def _virtual_read(self) -> Optional[Tuple[bytes, float]]:
        try:
            cj = json.loads(self.claude_json.read_text(encoding="utf-8"))
            mtime = self.claude_json.stat().st_mtime
        except (OSError, ValueError):
            return None
        projects = cj.get("projects") or {}
        k = self._find_cj_key(projects)
        if k is None:
            return None
        entry = {a: b for a, b in projects[k].items() if not a.startswith(VOLATILE_PREFIXES)}
        text = json.dumps(entry, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        return self.rw.to_canonical(text, True).encode("utf-8"), mtime

    def _virtual_write(self, canonical: bytes) -> None:
        new = json.loads(self.rw.local_bytes(canonical).decode("utf-8"))
        if not isinstance(new, dict):
            raise CBError("c/project.json: contenuto non valido")
        try:
            raw = self.claude_json.read_text(encoding="utf-8")
            cj = json.loads(raw)
        except FileNotFoundError:
            raw, cj = "", {}
        if raw:
            bdir = self.cfg.home / "backups"
            bdir.mkdir(parents=True, exist_ok=True)
            (bdir / f"claude.json.{stamp()}.bak").write_text(raw, encoding="utf-8")
            olds = sorted(bdir.glob("claude.json.*.bak"))
            for o in olds[:-10]:
                o.unlink()
        projects = cj.setdefault("projects", {})
        k = self._find_cj_key(projects)
        if k is None:
            k = self.rw.root["F"]
        cur = projects.get(k) or {}
        merged = {a: b for a, b in cur.items() if a.startswith(VOLATILE_PREFIXES)}
        merged.update(new)
        projects[k] = merged
        atomic_write_bytes(self.claude_json,
                           (json.dumps(cj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

    # ------------------------------------------------------------------ #
    # Lettura e scrittura
    # ------------------------------------------------------------------ #
    def current(self, key: str) -> Optional[str]:
        """Hash canonico attuale dell'elemento (None se assente), letto da disco."""
        path, mode = self.resolve(key)
        if mode == "virtual":
            v = self._virtual_read()
            return sha256_bytes(v[0]) if v else None
        if path is None or not path.is_file():
            return None
        if mode == "rewrite":
            return sha256_bytes(self.rw.canonical_bytes(path.read_bytes(), path.suffix)[0])
        return sha256_file(path)

    def open_read(self, key: str) -> Tuple[BinaryIO, int, str, float]:
        """Apre l'elemento in forma canonica: (stream, byte, sha256, mtime)."""
        path, mode = self.resolve(key)
        if mode == "virtual":
            v = self._virtual_read()
            if v is None:
                raise FileNotFoundError(key)
            return io.BytesIO(v[0]), len(v[0]), sha256_bytes(v[0]), v[1]
        assert path is not None
        st = path.stat()
        if mode == "rewrite":
            data = self.rw.canonical_bytes(path.read_bytes(), path.suffix)[0]
            return io.BytesIO(data), len(data), sha256_bytes(data), st.st_mtime
        fh = open(path, "rb")
        return fh, st.st_size, sha256_file(path), st.st_mtime

    def staging_file(self, key: str) -> Path:
        """File temporaneo sullo stesso volume della destinazione (rename atomico)."""
        path, mode = self.resolve(key)
        d = path.parent if (path is not None and mode == "raw") else self.cfg.home / "staging"
        d.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".cbtmp-", dir=str(d))
        os.close(fd)
        return Path(tmp)

    def _keep_version(self, key: str, path: Path) -> None:
        n = int(self.cfg.data["sync"].get("keep_versions", 0) or 0)
        if n <= 0 or not path.is_file():
            return
        vdir = self.cfg.versions_dir(self.name).joinpath(*key.split("/")[:-1])
        vdir.mkdir(parents=True, exist_ok=True)
        last = key.split("/")[-1]
        shutil.copy2(str(path), str(vdir / f"{last}.{stamp()}"))
        olds = sorted(vdir.glob(f"{glob_escape(last)}.*"))
        for o in olds[:-n]:
            try:
                o.unlink()
            except OSError:
                pass

    def commit(self, key: str, staged: Path, sha: str, mtime: Optional[float],
               expect: Optional[str]) -> None:
        """Installa il contenuto canonico `staged` se lo stato attuale e' `expect`."""
        with self.lock:
            try:
                if sha256_file(staged) != sha:
                    raise CBError(f"{key}: hash del contenuto ricevuto non corrispondente")
                cur = self.current(key)
                if cur != expect:
                    raise Conflict(f"{key}: atteso {short(expect)}, trovato {short(cur)}")
                if cur == sha:
                    return
                if self.on_change is not None:
                    self.on_change(key)
                path, mode = self.resolve(key)
                if mode == "virtual":
                    self._virtual_write(staged.read_bytes())
                    return
                assert path is not None
                self._keep_version(key, path)
                path.parent.mkdir(parents=True, exist_ok=True)
                ownership.make_writable(path)
                if mode == "rewrite":
                    atomic_write_bytes(path, self.rw.local_bytes(staged.read_bytes()), mtime)
                else:
                    if mtime is not None:
                        os.utime(staged, (mtime, mtime))
                    os.replace(str(staged), str(path))
                if key.startswith("f/") and self.readonly:
                    ownership._writable(path, False)
            finally:
                if staged.exists():
                    try:
                        staged.unlink()
                    except OSError:
                        pass

    def write_bytes(self, key: str, data: bytes, mtime: Optional[float],
                    expect: Optional[str]) -> None:
        st = self.staging_file(key)
        st.write_bytes(data)
        self.commit(key, st, sha256_bytes(data), mtime, expect)

    def delete(self, key: str, expect: Optional[str]) -> None:
        """Sposta l'elemento nel cestino se lo stato attuale e' `expect`."""
        with self.lock:
            path, mode = self.resolve(key)
            if mode == "virtual":
                return  # la voce di ~/.claude.json non si cancella mai via sync
            cur = self.current(key)
            if cur != expect:
                raise Conflict(f"{key}: atteso {short(expect)}, trovato {short(cur)}")
            if cur is None or path is None:
                return
            if self.on_change is not None:
                self.on_change(key)
            dest = self.cfg.trash_dir(self.name) / stamp() / Path(*key.split("/"))
            dest.parent.mkdir(parents=True, exist_ok=True)
            ownership.make_writable(path)
            shutil.move(str(path), str(dest))
            # rimuove le cartelle rimaste vuote fino alla radice dello spazio
            base = self._space_base(key)
            parent = path.parent
            while parent != base and base in parent.parents:
                try:
                    parent.rmdir()
                except OSError:
                    break
                parent = parent.parent


def exclusion_preview(root: Path, patterns: List[str], limit: int = 200000
                      ) -> Dict[str, Any]:
    """Quanti file (e quanti byte) della cartella `root` sono esclusi dai modelli dati.

    Conta anche il contenuto delle cartelle escluse, per mostrare cosa non viaggia.
    """
    n = size = 0
    examples: List[str] = []
    seen = 0
    if root.is_dir():
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            d = Path(dirpath)
            rel_dir = d.relative_to(root).as_posix()
            rel_dir = "" if rel_dir == "." else rel_dir
            excluded_dir = bool(rel_dir) and _match_exclude(rel_dir + "/x", patterns)
            for fn in filenames:
                seen += 1
                if seen > limit:
                    return {"files": n, "bytes": size, "examples": examples, "partial": True}
                rel = f"{rel_dir}/{fn}" if rel_dir else fn
                if excluded_dir or _match_exclude(rel, patterns):
                    n += 1
                    try:
                        size += (d / fn).stat().st_size
                    except OSError:
                        pass
                    if len(examples) < 20:
                        examples.append(rel)
    return {"files": n, "bytes": size, "examples": examples, "partial": False}


def short(h: Optional[str]) -> str:
    return h[:10] if h else "assente"


def glob_escape(s: str) -> str:
    return re.sub(r"([\[\]*?])", r"[\1]", s)


def in_scope(key: str, a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    """La chiave e' gestita da entrambi i lati?"""
    parts = key.split("/")
    sp = parts[0]
    if sp not in a.get("spaces", []) or sp not in b.get("spaces", []):
        return False
    if sp == "s":
        n = parts[1] if len(parts) > 1 else ""
        return all(x.get("skills") == "all" or n in (x.get("skills") or []) for x in (a, b))
    if sp == "x":
        n = parts[1] if len(parts) > 1 else ""
        return n in a.get("extra", []) and n in b.get("extra", [])
    if sp in ("h", "t", "fh"):
        sid = session_of_key(key)
        if sid:
            for x in (a, b):
                sel = x.get("sessions")
                if isinstance(sel, list) and sid not in sel:
                    return False
    return True


_SID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
                     r"[0-9a-fA-F]{12}")


def session_of_key(key: str) -> str:
    """Identificativo della sessione a cui appartiene una chiave di storia ("" se nessuna:
    per esempio la memoria del progetto, che vale per tutte le sessioni)."""
    parts = key.split("/")
    if len(parts) < 2:
        return ""
    m = _SID_RE.match(parts[1])
    return m.group(0).lower() if m else ""


# ---------------------------------------------------------------------- #
# Nomi di file non validi su Windows (dalla 4.0)
# ---------------------------------------------------------------------- #
WIN_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
                *(f"LPT{i}" for i in range(1, 10))}
WIN_BAD_CHARS = set('<>:"|?*') | {chr(i) for i in range(32)}


def windows_name_problem(rel: str) -> str:
    """Motivo per cui il percorso relativo `rel` non si puo' creare su Windows ('' se va bene)."""
    for part in rel.split("/"):
        if not part:
            continue
        bad = sorted(c for c in set(part) if c in WIN_BAD_CHARS)
        if bad:
            return "caratteri non ammessi su Windows: " + " ".join(repr(c) for c in bad)
        if part[-1] in ". ":
            return f"'{part}' finisce con punto o spazio (non ammesso su Windows)"
        if part.split(".", 1)[0].upper() in WIN_RESERVED:
            return f"'{part}' e' un nome riservato di Windows"
    return ""


def windows_incoming_problems(local_keys, remote_keys, root: str = "") -> Dict[str, str]:
    """Elementi del PC remoto che su questo PC Windows non si possono creare o che si
    sovrapporrebbero a un altro file perche' differiscono solo per maiuscole e minuscole."""
    out: Dict[str, str] = {}
    seen: Dict[str, str] = {}
    for k in local_keys:
        seen.setdefault(k.lower(), k)
    for k in sorted(remote_keys):
        if not k.startswith("f/"):
            continue
        why = windows_name_problem(k[2:])
        if not why:
            other = seen.get(k.lower())
            if other is not None and other != k:
                why = f"coincide con '{other[2:]}' su Windows (differiscono solo per maiuscole)"
        if not why and root and len(root) + len(k) > 259:
            why = "percorso oltre 260 caratteri: attivare i percorsi lunghi di Windows " \
                  "(LongPathsEnabled) o accorciare il nome"
        if why:
            out[k] = why
        else:
            seen.setdefault(k.lower(), k)
    return out
