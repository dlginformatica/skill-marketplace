"""Motore di sincronizzazione a tre vie fra un progetto locale e un peer remoto.

Per ogni coppia (peer, progetto) il client conserva la BASE: l'hash canonico di
ogni elemento al termine dell'ultimo sync riuscito (dopo il quale i due lati
coincidono). Confrontando locale (L), remoto (R) e base (B):

  L == R                      allineato: la base viene aggiornata
  L == B, R != B              cambiato solo il remoto  -> PULL (o cancellazione locale)
  R == B, L != B              cambiato solo il locale  -> PUSH (o cancellazione remota)
  L != B, R != B, L != R      cambiati entrambi:
     - uno dei due cancellato  -> vince la modifica (nulla si perde)
     - .jsonl con prefisso comune -> avanzamento rapido alla versione piu' lunga
     - altrimenti               -> CONFLITTO: la versione piu' recente resta al posto
                                   canonico, l'altra viene salvata accanto come
                                   <nome>.conflict-<pc>-<data>.<ext> su entrambi i PC

Ogni scrittura e' condizionata (compare-and-swap): se un file cambia mentre il
sync e' in corso, l'operazione viene saltata e ripresa al giro successivo.
Le cancellazioni finiscono nel cestino locale (~/.claude-bridge/trash/).
"""

from __future__ import annotations

import os
import shutil
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from . import journal, locks, ownership
from .client import PeerUnreachable, RemotePeer
from .common import (CHUNK, CBError, Interrupted, human_bytes, load_json, log, now_iso,
                     save_json, sha256_bytes)
from .config import Config, safe_name
from .local import Conflict, LocalProject, conflict_key, in_scope

Progress = Optional[Callable[[str], None]]
# Avanzamento strutturato per barre di progressione: riceve un dizionario con
# project, phase ("inventario" | "trasferimento" | "fine"), done_ops, total_ops,
# done_bytes, total_bytes (stima), key (ultimo elemento trattato).
Meter = Optional[Callable[[Dict[str, Any]], None]]


class SyncReport:
    def __init__(self, project: str, peer: str, dry_run: bool) -> None:
        self.project = project
        self.peer = peer
        self.dry_run = dry_run
        self.actions: List[Dict[str, str]] = []
        self.conflicts: List[str] = []
        self.errors: List[str] = []
        self.skipped_local: List[str] = []
        self.skipped_remote: List[str] = []
        self.owner = ""
        self.dest_path = ""
        self.bytes_up = 0
        self.bytes_down = 0
        self.plan_up = 0        # byte da inviare previsti (stima, anche in prova a secco)
        self.plan_down = 0      # byte da ricevere previsti
        self.plan_ops = 0       # elementi diversi fra i due PC
        self.preview_note = ""  # nota dell'anteprima (es. cartella di destinazione non vuota)
        self.deferred: List[str] = []   # file in scrittura proprio ora: rimandati al giro dopo
        self.interrupted = False
        self.started = time.time()
        self.elapsed = 0.0

    def add(self, action: str, key: str, detail: str = "") -> None:
        self.actions.append({"action": action, "key": key, "detail": detail})

    def counts(self) -> Dict[str, int]:
        c: Dict[str, int] = {}
        for a in self.actions:
            c[a["action"]] = c.get(a["action"], 0) + 1
        return c

    def to_dict(self) -> Dict[str, Any]:
        return {"project": self.project, "peer": self.peer, "dry_run": self.dry_run,
                "counts": self.counts(), "actions": self.actions, "conflicts": self.conflicts,
                "errors": self.errors, "skipped_local": self.skipped_local,
                "skipped_remote": self.skipped_remote, "bytes_up": self.bytes_up,
                "bytes_down": self.bytes_down, "elapsed_s": round(self.elapsed, 2),
                "plan_ops": self.plan_ops, "plan_up": self.plan_up,
                "plan_down": self.plan_down, "owner": self.owner,
                "note": self.preview_note, "deferred": self.deferred,
                "interrupted": self.interrupted}

    def summary(self) -> str:
        c = self.counts()
        parts = [f"{k} {v}" for k, v in sorted(c.items())] or ["nessuna azione"]
        head = f"[{self.project} ↔ {self.peer}] {'PROVA ' if self.dry_run else ''}" + ", ".join(parts)
        if self.conflicts:
            head += f"; conflitti {len(self.conflicts)}"
        if self.errors:
            head += f"; errori {len(self.errors)}"
        if self.deferred:
            head += f"; rimandati {len(self.deferred)} (in uso)"
        if self.interrupted:
            head += "; INTERROTTO (riprende dal punto raggiunto)"
        return head


def plan_summary(rep: SyncReport) -> List[str]:
    """Righe leggibili dell'anteprima (riga di comando e finestra)."""
    c = rep.counts()
    n_in = c.get("PULL", 0)
    n_out = c.get("PUSH", 0)
    n_conf = c.get("CONFLICT", 0) + c.get("RIPRISTINO", 0) + c.get("MERGE?", 0)
    lines = [f"Progetto {rep.project} con {rep.peer}"]
    if rep.preview_note:
        lines.append(rep.preview_note[:1].upper() + rep.preview_note[1:])
    if not rep.actions:
        lines.append("Nessuna differenza: i due PC sono gia' allineati.")
    else:
        lines.append(f"Arrivano su questo PC: {n_in} file ({human_bytes(rep.plan_down)} circa)")
        lines.append(f"Partono verso {rep.peer}: {n_out} file ({human_bytes(rep.plan_up)} circa)")
        if c.get("DELETE-LOCAL"):
            lines.append(f"Da spostare nel cestino su questo PC: {c['DELETE-LOCAL']}")
        if c.get("DELETE-REMOTE"):
            lines.append(f"Da spostare nel cestino su {rep.peer}: {c['DELETE-REMOTE']}")
        if n_conf:
            lines.append(f"Conflitti o ripristini (si conservano entrambe le versioni): {n_conf}")
    for e in rep.errors:
        lines.append(f"Avviso: {e}")
    return lines


def _state_path(cfg: Config, peer: str, project: str) -> Path:
    return cfg.state_dir() / f"base-{safe_name(peer)}-{safe_name(project)}.json"


def load_base(cfg: Config, peer: str, project: str) -> Dict[str, Any]:
    return load_json(_state_path(cfg, peer, project), {"base": {}}) or {"base": {}}


def save_base(cfg: Config, peer: str, project: str, st: Dict[str, Any]) -> None:
    save_json(_state_path(cfg, peer, project), st)


def plan_bytes(L: Dict[str, Dict[str, Any]], R: Dict[str, Dict[str, Any]],
               B: Dict[str, str], keys: List[str]) -> Dict[str, int]:
    """Stima di elementi e byte da trasferire (per anteprima e barra di avanzamento).

    Per ogni elemento diverso fra i due lati: se e' cambiato solo il remoto conta la
    dimensione remota in arrivo, se solo il locale quella locale in uscita; se sono
    cambiati entrambi (conflitto, ripristino, storia) conta entrambe, perche' nel caso
    peggiore le due versioni attraversano la rete. Le cancellazioni non muovono byte.
    """
    ops = up = down = 0
    for k in keys:
        l = L.get(k, {}).get("h")
        r = R.get(k, {}).get("h")
        if l == r:
            continue
        ops += 1
        ls = int(L.get(k, {}).get("s", 0) or 0)
        rs = int(R.get(k, {}).get("s", 0) or 0)
        b = B.get(k)
        if l == b:
            down += rs
        elif r == b:
            up += ls
        else:
            up += ls
            down += rs
    return {"ops": ops, "up": up, "down": down}


def version_gap(mine: str, theirs: str) -> str:
    """'' se compatibili e uguali; altrimenti una frase che descrive la differenza."""
    def mm(v: str) -> "tuple[int, int]":
        try:
            a, b = (v or "0.0").split(".")[:2]
            return int(a), int(b)
        except ValueError:
            return 0, 0
    if not theirs:
        return "versione sconosciuta (precedente alla 2.0)"
    if theirs == mine:
        return ""
    if mm(theirs)[0] != mm(mine)[0]:
        return (f"versione {theirs}, questo PC {mine}: versioni principali diverse, "
                "aggiornare entrambi alla stessa versione")
    if mm(theirs) < mm(mine):
        return (f"versione {theirs}, piu' vecchia di questo PC ({mine}): alcune funzioni "
                "nuove non sono disponibili finche' non viene aggiornato")
    return (f"versione {theirs}, piu' recente di questo PC ({mine}): conviene aggiornare "
            "questo PC")


def _note_version(cfg: Config, peer_name: str, info: Dict[str, Any]) -> Dict[str, Any]:
    """Registra la versione del partner e avvisa (una volta per versione) se diversa."""
    from . import __version__, notify
    v = str(info.get("version", ""))
    try:
        p = cfg.data["peers"].get(peer_name)
        if p is not None and p.get("version") != v:
            p["version"] = v
            cfg.save()
            gap = version_gap(__version__, v)
            if gap:
                log(f"{peer_name}: {gap}", "WARN")
                notify.send(cfg, "error", f"{peer_name} ha un'altra versione", gap,
                            key=f"ver-{peer_name}-{v}")
    except (CBError, OSError):
        pass
    return info


def connect(cfg: Config, peer_name: str, relocate: bool = True
            ) -> "tuple[RemotePeer, Dict[str, Any]]":
    """Apre la connessione al partner; se non risponde, lo cerca in rete e riprova.

    Il partner viene riconosciuto dall'impronta del certificato fissata
    all'abbinamento (discovery.relocate): un PC diverso con lo stesso nome non
    viene mai accettato.
    """
    rp = RemotePeer.from_config(cfg, peer_name)
    try:
        return rp, _note_version(cfg, peer_name, rp.hello())
    except PeerUnreachable as first:
        rp.close()
        if not relocate or not cfg.data["sync"].get("auto_relocate", True):
            raise
        from .discovery import relocate as _relocate
        try:
            url = _relocate(cfg, peer_name)
        except OSError:
            url = None
        if not url:
            raise first
        rp = RemotePeer.from_config(cfg, peer_name)
        try:
            return rp, _note_version(cfg, peer_name, rp.hello())
        except BaseException:
            rp.close()
            raise


# ---------------------------------------------------------------------- #
# Testi della base (dalla 4.0): per i testi piccoli si conserva il contenuto dell'ultima
# versione comune, cosi' due modifiche diverse allo stesso file si possono unire a tre vie
# invece di produrre una copia di conflitto.
# ---------------------------------------------------------------------- #
BASE_TEXT_MAX = 1024 * 1024
BASE_TEXT_EXTS = {".md", ".markdown", ".txt", ".rst", ".org", ".adoc"}


def _is_base_text(key: str) -> bool:
    name = key.rsplit("/", 1)[-1].lower()
    ext = "." + name.rsplit(".", 1)[-1] if "." in name else ""
    return key.startswith(("f/", "h/", "s/", "x/")) and ext in BASE_TEXT_EXTS


def _base_text_dir(cfg: Config, peer: str, project: str) -> Path:
    return cfg.state_dir() / "base-text" / safe_name(peer) / safe_name(project)


def _save_base_texts(cfg: Config, peer: str, project: str, lp: "LocalProject",
                     B: Dict[str, str], L: Dict[str, Dict[str, Any]]) -> None:
    d = _base_text_dir(cfg, peer, project)
    want = {h for k, h in B.items() if _is_base_text(k)}
    try:
        d.mkdir(parents=True, exist_ok=True)
        for k, h in B.items():
            if not _is_base_text(k) or (d / h).exists():
                continue
            if int(L.get(k, {}).get("s", BASE_TEXT_MAX + 1)) > BASE_TEXT_MAX:
                continue
            try:
                fh, size, sha, _m = lp.open_read(k)
                with fh:
                    data = fh.read(BASE_TEXT_MAX + 1)
                if sha == h and len(data) <= BASE_TEXT_MAX:
                    (d / h).write_bytes(data)
            except (OSError, CBError):
                continue
        for f in d.iterdir():
            if f.name not in want:
                f.unlink()
    except OSError as exc:
        log(f"{project}: testi della base non salvati: {exc}", "DEBUG")


def _load_base_text(cfg: Config, peer: str, project: str, h: Optional[str]) -> Optional[bytes]:
    if not h:
        return None
    f = _base_text_dir(cfg, peer, project) / h
    try:
        return f.read_bytes()
    except OSError:
        return None


def sync_project(cfg: Config, peer_name: str, project: str, dry_run: bool = False,
                 remote: Optional[RemotePeer] = None, progress: Progress = None,
                 allow_mass_delete: bool = False, meter: Meter = None,
                 cancel: Optional[Callable[[], bool]] = None,
                 defer_active: bool = False) -> SyncReport:
    """Sincronizza un progetto. `defer_active` (sync continuo): i file modificati negli
    ultimi `sync.active_seconds` secondi su uno dei due PC vengono rimandati al giro dopo;
    `cancel`: funzione interrogata fra un'operazione e l'altra per interrompere."""
    rep = SyncReport(project, peer_name, dry_run)
    own_remote = remote is None
    rp = remote or RemotePeer.from_config(cfg, peer_name)
    lp = LocalProject(cfg, project)
    say = progress or (lambda m: log(m, "DEBUG"))
    locked = False
    lock_owner = f"local:{os.getpid()}"
    total = {"ops": 0, "up": 0, "down": 0}
    done_ops = 0
    moved = {"n": 0, "t": 0.0, "key": ""}
    rpoint = None

    def tick(phase: str, key: str = "") -> None:
        if meter is None:
            return
        try:
            meter({"project": project, "phase": phase, "key": key, "dry_run": dry_run,
                   "done_ops": done_ops, "total_ops": total["ops"],
                   "done_bytes": max(moved["n"], rep.bytes_up + rep.bytes_down),
                   "total_bytes": total["up"] + total["down"]})
        except Exception:  # noqa: BLE001 - un errore della barra non ferma il sync
            pass

    def on_bytes(n: int) -> None:
        # avanzamento anche dentro un file grande: al massimo 5 aggiornamenti al secondo
        moved["n"] += n
        now = time.monotonic()
        if now - moved["t"] >= 0.2:
            moved["t"] = now
            tick("trasferimento", moved["key"])
    prev_on_bytes = rp.on_bytes
    rp.on_bytes = on_bytes

    tick("inventario")
    try:
        if not dry_run:
            if not locks.acquire(cfg, project, lock_owner):
                raise Conflict(f"progetto '{project}' gia' in sync "
                               f"({locks.holder(cfg, project)})")
            locked = True
            rp.lock(project, True)
        say(f"{project}: inventario locale")
        L = lp.manifest()
        rep.skipped_local = list(lp.skipped)
        say(f"{project}: inventario remoto")
        rman = rp.manifest(project)
        R: Dict[str, Dict[str, Any]] = rman.get("items", {})
        lscope = lp.scope()
        rscope = rman.get("scope") or lscope
        L = {k: v for k, v in L.items() if in_scope(k, lscope, rscope)}
        R = {k: v for k, v in R.items() if in_scope(k, lscope, rscope)}
        rep.skipped_remote = list(rman.get("skipped", []))
        remote_machine = rman.get("machine", peer_name)
        # --- prenotazione: riconciliazione della titolarita' (vince l'epoca piu' alta)
        lo = ownership.get(cfg, project)
        ro_raw = rman.get("ownership") or {}
        ro = {"owner": str(ro_raw.get("owner", "")), "epoch": int(ro_raw.get("epoch", 0))}
        if not dry_run and ro["epoch"] >= lo["epoch"] and \
                (ro["owner"] or lo["owner"]) == remote_machine:
            # contatto riuscito con il titolare: segno di vita
            ownership.touch(cfg, project, remote_machine)
        if ro["epoch"] > lo["epoch"]:
            if not dry_run:
                ownership.apply(cfg, project, ro)
                if ro["owner"] and ro["owner"] != cfg.machine and \
                        lo["owner"] in ("", cfg.machine):
                    from . import notify
                    notify.send(cfg, "owner", f"{project} preso in carico da {ro['owner']}",
                                "Su questo PC il progetto ora e' in sola lettura.",
                                key=f"{project}-{ro['epoch']}")
            lo = ro
        elif lo["epoch"] > ro["epoch"] and not dry_run:
            rp.owner(project, lo)
        owner = lo["owner"]
        owner_side = "local" if owner and owner == cfg.machine else \
            "remote" if owner and owner == remote_machine else None
        rep.owner = owner
        st = load_base(cfg, peer_name, project)
        B: Dict[str, str] = st.setdefault("base", {})
        ops = 0

        def checkpoint(force: bool = False) -> None:
            nonlocal ops
            ops += 1
            if cancel is not None and not dry_run and cancel():
                # stato coerente: ogni operazione completata ha gia' aggiornato la base
                save_base(cfg, peer_name, project, st)
                rep.interrupted = True
                raise Interrupted(f"{project}: interrotto dall'utente dopo {ops - 1} operazioni")
            if not dry_run and (force or ops % 50 == 0):
                save_base(cfg, peer_name, project, st)
                locks.acquire(cfg, project, lock_owner)
                rp.lock(project, True)

        def set_base(key: str, h: Optional[str]) -> None:
            if h is None:
                B.pop(key, None)
            else:
                B[key] = h

        # ------------------------------------------------------------- #
        def push(key: str, expect: Optional[str], tag: str = "PUSH") -> Optional[str]:
            moved["key"] = key
            fh, size, sha, mtime = lp.open_read(key)
            with fh:
                rp.put(project, key, fh, size, sha, mtime, expect)
            rep.bytes_up += size
            return sha

        def pull(key: str, expect: Optional[str]) -> str:
            moved["key"] = key
            staged = lp.staging_file(key)
            try:
                sha, mtime = rp.get(project, key, staged, R.get(key, {}).get("h"))
                rep.bytes_down += staged.stat().st_size
                lp.commit(key, staged, sha, mtime, expect)
            finally:
                if staged.exists():
                    staged.unlink()
            return sha

        def local_copy(src: str, dst: str) -> str:
            # copia a flusso: memoria costante anche per file molto grandi
            fh, size, sha, mtime = lp.open_read(src)
            staged = lp.staging_file(dst)
            try:
                with fh, open(staged, "wb") as out:
                    shutil.copyfileobj(fh, out, CHUNK)
                lp.commit(dst, staged, sha, mtime, None)
            finally:
                if staged.exists():
                    staged.unlink()
            return sha

        def try_merge3(key: str, l: str, r: str) -> bool:
            """Due modifiche diverse a un testo con base nota: unione a tre vie."""
            if not _is_base_text(key):
                return False
            base = _load_base_text(cfg, peer_name, project, B.get(key))
            if base is None or max(int(L[key].get("s", 0)), int(R[key].get("s", 0))) > \
                    BASE_TEXT_MAX:
                return False
            from .merge import merge3
            staged = lp.staging_file(key)
            try:
                rp.get(project, key, staged, r)
                theirs = staged.read_bytes()
            except (CBError, OSError):
                return False
            finally:
                if staged.exists():
                    staged.unlink()
            fh, _s, _h, _m = lp.open_read(key)
            with fh:
                mine = fh.read()
            try:
                res = merge3(base.decode("utf-8"), mine.decode("utf-8"), theirs.decode("utf-8"))
            except UnicodeDecodeError:
                return False
            if res is None:
                return False
            rep.add("UNIONE-3", key, "modifiche di entrambi i PC unite (base comune nota)")
            if dry_run:
                return True
            lp.write_bytes(key, res.encode("utf-8"), None, l)
            nh = sha256_bytes(res.encode("utf-8"))
            set_base(key, push(key, r) if nh != r else nh)
            return True

        def conflict_keep_both(key: str, l: str, r: str) -> None:
            if key != "c/project.json" and try_merge3(key, l, r):
                return
            lm = float(L[key].get("m", 0))
            rm = float(R[key].get("m", 0))
            local_wins = lm >= rm
            if key == "c/project.json":
                # voce di configurazione: vince la piu' recente, la precedente resta nei
                # backup di ~/.claude.json (cartella dati, backups/)
                if local_wins:
                    rep.add("PUSH", key, "configurazione: vince la piu' recente (locale)")
                    if not dry_run:
                        set_base(key, push(key, r))
                else:
                    rep.add("PULL", key, "configurazione: vince la piu' recente (remota)")
                    if not dry_run:
                        set_base(key, pull(key, l))
                return
            loser_machine = remote_machine if local_wins else cfg.machine
            ck = conflict_key(key, safe_name(loser_machine))
            rep.conflicts.append(key)
            rep.add("CONFLICT", key, f"canonica {'locale' if local_wins else 'remota'}; "
                                     f"l'altra in {ck.rsplit('/', 1)[-1]}")
            if dry_run:
                return
            if local_wins:
                # remota -> copia di conflitto (su entrambi), locale -> canonica
                set_base(ck, ck_from_remote(key, ck))
                set_base(ck, push(ck, None))
                set_base(key, push(key, r))
            else:
                set_base(ck, local_copy(key, ck))
                set_base(ck, push(ck, None))
                set_base(key, pull(key, l))

        def ck_from_remote(key: str, ck: str) -> str:
            # scarica la versione remota di `key` e la installa localmente come `ck`
            staged = lp.staging_file(ck)
            try:
                sha, mtime = rp.get(project, key, staged, R.get(key, {}).get("h"))
                rep.bytes_down += staged.stat().st_size
                lp.commit(ck, staged, sha, mtime, None)
            finally:
                if staged.exists():
                    staged.unlink()
            return sha

        def merge_jsonl(key: str, l: str, r: str) -> None:
            staged = lp.staging_file(key)
            try:
                rsha, rmt = rp.get(project, key, staged, R.get(key, {}).get("h"))
                rep.bytes_down += staged.stat().st_size
                rdata = staged.read_bytes()
                fh, _, lsha, _ = lp.open_read(key)
                with fh:
                    ldata = fh.read()
                if lsha != l or rsha != r:
                    raise Conflict(f"{key}: cambiato durante il sync")
                if rdata.startswith(ldata):
                    rep.add("PULL", key, "storia: avanzamento rapido (remota piu' lunga)")
                    if not dry_run:
                        lp.commit(key, staged, rsha, rmt, l)
                        set_base(key, rsha)
                    return
                if ldata.startswith(rdata):
                    rep.add("PUSH", key, "storia: avanzamento rapido (locale piu' lunga)")
                    if not dry_run:
                        set_base(key, push(key, r))
                    return
            finally:
                if staged.exists():
                    staged.unlink()
            conflict_keep_both(key, l, r)

        # ------------------------------------------------------------- #
        # le chiavi fuori dall'ambito comune non vengono mai toccate (ne' cancellate)
        keys = sorted(set(L) | set(R) | {k for k in B if in_scope(k, lscope, rscope)})
        # nomi che su questo PC Windows non si possono creare o che si sovrapporrebbero
        # (maiuscole/minuscole): esclusi con spiegazione, mai sovrascritti per errore
        if os.name == "nt" or cfg.data["sync"].get("windows_names_check") == "always":
            from .local import windows_incoming_problems
            incoming = [k for k in R if k not in L and k not in B]
            probs = windows_incoming_problems(list(L), incoming,
                                              "" if lp.kind == "global" else str(lp.root))
            for k, why in sorted(probs.items()):
                rep.add("NON-AMMESSO", k, why + "; rinominarlo sull'altro PC")
            if probs:
                keys = [k for k in keys if k not in probs]
        # file in scrittura proprio ora (sessione di Claude Code attiva, salvataggio in
        # corso): rimandati al giro successivo, senza toccare la base
        window = float(cfg.data["sync"].get("active_seconds", 15) or 0)
        if defer_active and window > 0:
            now_l = time.time()
            now_r = float(rman.get("now") or 0)
            busy = set()
            for k in keys:
                lv, rv = L.get(k), R.get(k)
                if lv and lv.get("h") != B.get(k) and now_l - float(lv.get("m", 0)) < window:
                    busy.add(k)
                if rv and now_r and rv.get("h") != B.get(k) and \
                        now_r - float(rv.get("m", 0)) < window:
                    busy.add(k)
            if busy:
                rep.deferred = sorted(busy)
                keys = [k for k in keys if k not in busy]
        # protezione dalle cancellazioni di massa (cartella smontata o svuotata per errore)
        del_local = sum(1 for k in keys if k in B and L.get(k, {}).get("h") == B[k]
                        and k not in R)
        del_remote = sum(1 for k in keys if k in B and R.get(k, {}).get("h") == B[k]
                         and k not in L)
        ratio = float(cfg.data["sync"].get("mass_delete_ratio", 0.5))
        limit = max(20, int(ratio * len(B)))
        if not allow_mass_delete and (del_local > limit or del_remote > limit):
            side = "su questo PC" if del_remote > limit else f"su {peer_name}"
            raise CBError(
                f"{project}: sync bloccato per sicurezza: {max(del_local, del_remote)} file "
                f"risultano cancellati {side} (soglia {limit}). Se e' voluto, rieseguire "
                f"con --allow-mass-delete; altrimenti verificare che la cartella sia presente.")
        def revert_local(key: str, l: Optional[str], r: Optional[str]) -> None:
            # questo PC non e' titolare: la modifica locale diventa copia di conflitto
            rep.conflicts.append(key)
            rep.add("RIPRISTINO", key, f"modifica su {cfg.machine} (non titolare): salvata come "
                                       f"copia di conflitto, vale la versione di {owner}")
            if dry_run:
                return
            if l is not None:
                ck = conflict_key(key, safe_name(cfg.machine))
                set_base(ck, local_copy(key, ck))
                set_base(ck, push(ck, None))
            if r is None:
                if l is not None:
                    lp.delete(key, l)
                set_base(key, None)
            else:
                set_base(key, pull(key, l))

        def revert_remote(key: str, l: Optional[str], r: Optional[str]) -> None:
            rep.conflicts.append(key)
            rep.add("RIPRISTINO", key, f"modifica su {remote_machine} (non titolare): salvata "
                                       f"come copia di conflitto, vale la versione di {owner}")
            if dry_run:
                return
            if r is not None:
                ck = conflict_key(key, safe_name(remote_machine))
                set_base(ck, ck_from_remote(key, ck))
                set_base(ck, push(ck, None))
            if l is None:
                if r is not None:
                    rp.delete(project, key, r)
                set_base(key, None)
            else:
                set_base(key, push(key, r))

        say(f"{project}: {len(L)} elementi locali, {len(R)} remoti, base {len(B)}")
        if not dry_run:
            from . import restorepoints
            rpoint = restorepoints.begin(cfg, project, f"sync con {peer_name}", lp)
        total = plan_bytes(L, R, B, keys)
        rep.plan_ops, rep.plan_up, rep.plan_down = total["ops"], total["up"], total["down"]
        tick("trasferimento")
        for key in keys:
            l = L.get(key, {}).get("h")
            r = R.get(key, {}).get("h")
            b = B.get(key)
            if l == r:
                if not dry_run:
                    set_base(key, l)
                continue
            done_ops += 1
            try:
                if owner_side == "remote" and l != b and key != "c/project.json":
                    revert_local(key, l, r)
                    checkpoint()
                    tick("trasferimento", key)
                    continue
                if owner_side == "local" and r != b and key != "c/project.json":
                    revert_remote(key, l, r)
                    checkpoint()
                    tick("trasferimento", key)
                    continue
                if l == b:
                    if r is not None:
                        rep.add("PULL", key)
                        if not dry_run:
                            set_base(key, pull(key, l))
                    elif key == "c/project.json":
                        continue
                    else:
                        rep.add("DELETE-LOCAL", key, "nel cestino")
                        if not dry_run:
                            lp.delete(key, l)
                            set_base(key, None)
                elif r == b:
                    if l is not None:
                        rep.add("PUSH", key)
                        if not dry_run:
                            set_base(key, push(key, r))
                    elif key == "c/project.json":
                        continue
                    else:
                        rep.add("DELETE-REMOTE", key, "nel cestino del peer")
                        if not dry_run:
                            rp.delete(project, key, r)
                            set_base(key, None)
                else:
                    if l is None:
                        rep.add("PULL", key, "modifica remota contro cancellazione locale: "
                                             "vince la modifica")
                        if not dry_run:
                            set_base(key, pull(key, None))
                    elif r is None:
                        rep.add("PUSH", key, "modifica locale contro cancellazione remota: "
                                             "vince la modifica")
                        if not dry_run:
                            set_base(key, push(key, None))
                    elif key.endswith(".jsonl") and not dry_run:
                        merge_jsonl(key, l, r)
                    elif key.endswith(".jsonl"):
                        rep.add("MERGE?", key, "storia modificata su entrambi i PC: "
                                               "avanzamento rapido o copia di conflitto")
                    else:
                        conflict_keep_both(key, l, r)
                checkpoint()
                tick("trasferimento", key)
            except Conflict as exc:
                rep.errors.append(f"{key}: cambiato durante il sync, riprovo al prossimo giro "
                                  f"({exc})")
            except PeerUnreachable:
                raise
            except (CBError, OSError) as exc:
                rep.errors.append(f"{key}: {exc}")
                log(f"{project} {key}: {exc}", "WARN")
        if not dry_run:
            if lp.readonly:
                ownership.ensure_marker(cfg, project)
            st["last_sync"] = now_iso()
            st["remote_machine"] = remote_machine
            save_base(cfg, peer_name, project, st)
            if not rep.errors:
                _save_base_texts(cfg, peer_name, project, lp, B, lp.manifest())
    finally:
        if rpoint is not None:
            try:
                rpoint.save()
            except OSError as exc:
                log(f"{project}: punto di ripristino non salvato: {exc}", "WARN")
        rp.on_bytes = prev_on_bytes
        if locked:
            try:
                rp.lock(project, False)
            except (CBError, OSError):
                pass
            locks.release(cfg, project, lock_owner)
        if own_remote:
            rp.close()
    rep.elapsed = time.time() - rep.started
    if not dry_run and (rep.actions or rep.errors):
        journal.record(cfg, rep)
    tick("fine")
    return rep


def shared_projects(cfg: Config, peer_name: str, remote_projects: List[str]) -> List[str]:
    """Progetti da sincronizzare in automatico: comuni ai due PC e con sync attivo su entrambi."""
    want = cfg.peer(peer_name).get("projects", "*")
    local = {n for n in cfg.data["projects"] if cfg.project(n).get("auto_sync", True)}
    common = sorted(local & set(remote_projects))
    if want == "*" or not want:
        return common
    return [p for p in common if p in set(want)]


def sync_peer(cfg: Config, peer_name: str, projects: Optional[List[str]] = None,
              dry_run: bool = False, progress: Progress = None,
              allow_mass_delete: bool = False, meter: Meter = None,
              skip_paused: bool = False, cancel: Optional[Callable[[], bool]] = None,
              defer_active: bool = False) -> List[SyncReport]:
    """Sync dei progetti con un peer. skip_paused: salta i progetti in pausa (sync continuo)."""
    rp, info = connect(cfg, peer_name)
    try:
        names = projects or shared_projects(
            cfg, peer_name, info.get("sync_projects", info.get("projects", [])))
        if skip_paused:
            names = [n for n in names if not cfg.data["projects"].get(n, {}).get("paused")]
        missing = [p for p in (projects or []) if p not in info.get("projects", [])]
        if missing:
            raise CBError(f"progetti assenti sul peer {peer_name}: {', '.join(missing)} "
                          f"(usare `cbridge push-project`)")
        reports = []
        for p in names:
            try:
                reports.append(sync_project(cfg, peer_name, p, dry_run, remote=rp,
                                            progress=progress,
                                            allow_mass_delete=allow_mass_delete,
                                            meter=meter, cancel=cancel,
                                            defer_active=defer_active))
            except Interrupted as exc:
                r = SyncReport(p, peer_name, dry_run)
                r.interrupted = True
                r.errors.append(str(exc))
                reports.append(r)
                break
            except (Conflict, CBError) as exc:
                if isinstance(exc, PeerUnreachable):
                    raise
                r = SyncReport(p, peer_name, dry_run)
                r.errors.append(str(exc))
                reports.append(r)
        return reports
    finally:
        rp.close()


def push_project(cfg: Config, peer_name: str, project: str, dirname: str = "",
                 progress: Progress = None, keep_sync: bool = True,
                 reserve: bool = True, meter: Meter = None) -> SyncReport:
    """Trasferisce un progetto locale su un peer.

    keep_sync=False: trasferimento una tantum (il peer non lo sincronizza in automatico).
    reserve=True (solo con sync): prenotazione attiva, titolare questo PC.
    """
    pcfg = cfg.project(project)
    rp, _ = connect(cfg, peer_name)
    try:
        res = rp.create_project(project, dirname or Path(pcfg["path"]).name,
                                pcfg.get("components", {}), kind=pcfg.get("type", "project"),
                                include=pcfg.get("include", []), auto_sync=keep_sync)
        log(f"{project}: sul peer {peer_name} in {res.get('path')} "
            f"({'esistente' if res.get('existing') else 'creato'})")
        if keep_sync and reserve and not ownership.get(cfg, project)["owner"]:
            cur = ownership.get(cfg, project)
            ownership.apply(cfg, project, {"owner": cfg.machine, "epoch": cur["epoch"] + 1})
        rep = sync_project(cfg, peer_name, project, remote=rp, progress=progress, meter=meter)
        rep.dest_path = str(res.get("path", ""))
        return rep
    finally:
        rp.close()


def pull_project(cfg: Config, peer_name: str, project: str, local_path: str,
                 progress: Progress = None, keep_sync: bool = True,
                 reserve: bool = True, meter: Meter = None) -> SyncReport:
    """Porta su questo PC un progetto esistente sul peer, nella cartella indicata.

    keep_sync=False: copia una tantum, senza sync automatico. reserve=True (solo con sync):
    prenotazione attiva, titolare resta il PC di origine finche' non si prende in carico.
    """
    rp, info = connect(cfg, peer_name)
    try:
        if project not in info.get("projects", []):
            raise CBError(f"il peer {peer_name} non ha il progetto '{project}'. "
                          f"Disponibili: {', '.join(info.get('projects', [])) or 'nessuno'}")
        rman = rp.manifest(project)
        if project not in cfg.data["projects"]:
            # adotta la configurazione dei componenti del peer (le cartelle aggiuntive no:
            # i loro percorsi sono locali e vanno dichiarati su questo PC)
            comps = dict(rman.get("components") or {})
            comps.pop("extra", None)
            kind = rman.get("type", "project")
            entry = cfg.add_project(project, local_path, comps, kind=kind)
            if kind == "global":
                entry["include"] = list(rman.get("include") or entry["include"])
            cfg.save()
        cfg.project(project)["auto_sync"] = keep_sync
        cfg.save()
        ro = rman.get("ownership") or {}
        if keep_sync and reserve and not ro.get("owner") and \
                not ownership.get(cfg, project)["owner"]:
            new = {"owner": info.get("machine", peer_name),
                   "epoch": max(int(ro.get("epoch", 0)),
                                ownership.get(cfg, project)["epoch"]) + 1}
            rp.owner(project, new)
            ownership.apply(cfg, project, new)
        return sync_project(cfg, peer_name, project, remote=rp, progress=progress, meter=meter)
    finally:
        rp.close()


def _all_items(rep: SyncReport, items: Dict[str, Dict[str, Any]], action: str,
               detail: str) -> None:
    for k in sorted(items):
        rep.add(action, k, detail)
    size = sum(int(v.get("s", 0) or 0) for v in items.values())
    rep.plan_ops = len(items)
    if action == "PUSH":
        rep.plan_up = size
    else:
        rep.plan_down = size


def preview_sync(cfg: Config, peer_name: str, projects: Optional[List[str]] = None,
                 allow_mass_delete: bool = False) -> List[SyncReport]:
    """Anteprima del sync: cosa arriva, cosa parte, conflitti, byte. Non modifica nulla."""
    return sync_peer(cfg, peer_name, projects, dry_run=True,
                     allow_mass_delete=allow_mass_delete)


def preview_push(cfg: Config, peer_name: str, project: str) -> SyncReport:
    """Anteprima dell'invio di un progetto. Non modifica nulla su nessuno dei due PC."""
    rp, info = connect(cfg, peer_name)
    try:
        if project in info.get("projects", []):
            rep = sync_project(cfg, peer_name, project, dry_run=True, remote=rp)
            rep.preview_note = (f"il progetto esiste gia' su {peer_name}: verranno trasferite "
                                f"solo le differenze")
            return rep
        rep = SyncReport(project, peer_name, True)
        lp = LocalProject(cfg, project)
        L = lp.manifest()
        rep.skipped_local = list(lp.skipped)
        _all_items(rep, L, "PUSH", "nuovo sul PC di destinazione")
        rep.preview_note = f"progetto nuovo su {peer_name}: viene copiato per intero"
        rep.elapsed = time.time() - rep.started
        return rep
    finally:
        rp.close()


def preview_pull(cfg: Config, peer_name: str, project: str, local_path: str = ""
                 ) -> SyncReport:
    """Anteprima della ricezione di un progetto. Non modifica nulla."""
    rp, info = connect(cfg, peer_name)
    try:
        if project not in info.get("projects", []):
            raise CBError(f"il peer {peer_name} non ha il progetto '{project}'. "
                          f"Disponibili: {', '.join(info.get('projects', [])) or 'nessuno'}")
        if project in cfg.data["projects"]:
            rep = sync_project(cfg, peer_name, project, dry_run=True, remote=rp)
            rep.preview_note = "il progetto esiste gia' su questo PC: verranno trasferite " \
                               "solo le differenze"
            return rep
        rman = rp.manifest(project)
        rep = SyncReport(project, peer_name, True)
        rep.skipped_remote = list(rman.get("skipped", []))
        _all_items(rep, rman.get("items", {}), "PULL", "nuovo su questo PC")
        note = "progetto nuovo su questo PC: viene copiato per intero"
        dest = Path(local_path).expanduser() if local_path else None
        if dest is not None and dest.is_dir() and any(dest.iterdir()):
            note += (f". Attenzione: la cartella {dest} non e' vuota; i file con lo stesso "
                     f"nome e contenuto diverso diventeranno copie di conflitto")
        rep.preview_note = note
        rep.elapsed = time.time() - rep.started
        return rep
    finally:
        rp.close()


def take_ownership(cfg: Config, peer_name: str, project: str, force: bool = False,
                   progress: Progress = None) -> str:
    """Prende in carico il progetto su questo PC (passaggio di consegne)."""
    cur = ownership.get(cfg, project)
    if cur["owner"] == cfg.machine:
        return f"{project}: questo PC e' gia' titolare"
    rp = RemotePeer.from_config(cfg, peer_name)
    try:
        try:
            rep = sync_project(cfg, peer_name, project, remote=rp, progress=progress)
            if rep.errors:
                raise CBError("sync preliminare con errori: " + "; ".join(rep.errors[:3]))
            cur = ownership.get(cfg, project)
            new = {"owner": cfg.machine, "epoch": cur["epoch"] + 1}
            got = rp.owner(project, new)
            if int(got.get("epoch", 0)) != new["epoch"] or got.get("owner") != cfg.machine:
                raise CBError(f"il peer non ha ceduto la titolarita': {got}")
            ownership.apply(cfg, project, new)
            return f"{project}: preso in carico da {cfg.machine} (consegne ricevute da " \
                   f"{cur['owner'] or 'nessuno'})"
        except PeerUnreachable:
            if not force and not ownership.expired(cfg, project):
                raise CBError(f"{peer_name} non raggiungibile: per prendere in carico senza il "
                              f"passaggio di consegne usare la presa forzata. Le modifiche fatte "
                              f"nel frattempo sull'altro PC diventeranno copie di conflitto.")
            new = {"owner": cfg.machine, "epoch": cur["epoch"] + 1}
            ownership.apply(cfg, project, new)
            return f"{project}: presa in carico FORZATA da {cfg.machine}; l'altro PC si " \
                   f"allineera' al prossimo contatto"
    finally:
        rp.close()


def set_reservation(cfg: Config, peer_name: str, project: str, enabled: bool) -> str:
    """Attiva (titolare questo PC) o disattiva la prenotazione su entrambi i PC."""
    cur = ownership.get(cfg, project)
    if enabled and cur["owner"] and cur["owner"] != cfg.machine:
        return take_ownership(cfg, peer_name, project)
    new = {"owner": cfg.machine if enabled else "", "epoch": cur["epoch"] + 1}
    rp = RemotePeer.from_config(cfg, peer_name)
    try:
        rp.owner(project, new)
    finally:
        rp.close()
    ownership.apply(cfg, project, new)
    return f"{project}: prenotazione {'attiva, titolare ' + cfg.machine if enabled else 'disattivata'}"


class ChangeGate:
    """Decide quali progetti sincronizzare in un giro del sync continuo (dalla 4.0).

    Se entrambi i PC osservano le modifiche con le notifiche del sistema (Windows), si
    sincronizzano solo i progetti cambiati da una parte o dall'altra, con un giro completo
    ogni `sync.full_scan_minutes` minuti come rete di sicurezza. Altrimenti (None) si
    sincronizza tutto come prima.
    """

    def __init__(self, cfg_loader: Callable[[], Config], peer_name: str) -> None:
        from . import fswatch
        self.peer = peer_name
        self.cfg_loader = cfg_loader
        self.local = fswatch.Watcher(lambda: sorted(cfg_loader().data["projects"]),
                                     lambda n: fswatch.project_paths(cfg_loader(), n))
        self.local.start()
        self.last_local: Dict[str, int] = {}
        self.last_remote: Dict[str, int] = {}
        self.remote_started = 0.0
        self.last_full = 0.0
        self.pending: Optional[tuple] = None

    def due(self) -> Optional[List[str]]:
        cfg = self.cfg_loader()
        full_s = float(cfg.data["sync"].get("full_scan_minutes", 10)) * 60.0
        if not self.local.supported:
            return None
        try:
            rp = RemotePeer.from_config(cfg, self.peer)
            try:
                rch = rp.changes()
            finally:
                rp.close()
        except (CBError, OSError):
            return None
        if not rch.get("supported"):
            return None
        lsnap = self.local.snapshot()
        rsnap = {k: int(v) for k, v in (rch.get("gen") or {}).items()}
        started = float(rch.get("started") or 0)
        self.pending = (lsnap, rsnap, started)
        if started != self.remote_started or time.time() - self.last_full >= full_s:
            return None
        changed = {n for n, g in lsnap.items() if self.last_local.get(n) != g}
        changed |= {n for n, g in rsnap.items() if self.last_remote.get(n) != g}
        return sorted(changed)

    def done(self, full: bool) -> None:
        if self.pending is None:
            return
        self.last_local, self.last_remote, self.remote_started = self.pending
        if full:
            self.last_full = time.time()
        self.pending = None

    def close(self) -> None:
        self.local.stop()


def watch(cfg_loader: Callable[[], Config], peer_name: str, interval: Optional[float] = None,
          projects: Optional[List[str]] = None, stop: Optional[Callable[[], bool]] = None,
          progress: Progress = None, on_report: Optional[Callable[[SyncReport], None]] = None,
          meter: Meter = None) -> None:
    """Sync continuo: ripete il sync a intervalli, con attesa crescente se il peer e' giu'."""
    from . import notify, schedule
    gate = ChangeGate(cfg_loader, peer_name)
    try:
        _watch_loop(cfg_loader, peer_name, interval, projects, stop, progress, on_report,
                    meter, gate, notify, schedule)
    finally:
        gate.close()


def _watch_loop(cfg_loader, peer_name, interval, projects, stop, progress, on_report, meter,
                gate, notify, schedule) -> None:
    backoff = 0.0
    was_blocked = ""
    while not (stop and stop()):
        cfg = cfg_loader()
        every = float(interval or cfg.data["sync"].get("interval_seconds", 20))
        ok, why = schedule.allowed(cfg)
        if not ok:
            if why != was_blocked:
                log(f"sync continuo verso {peer_name} sospeso: {why}")
            was_blocked = why
        else:
            if was_blocked:
                log(f"sync continuo verso {peer_name} ripreso")
            was_blocked = ""
        try:
            if ok:
                todo = gate.due()
                if todo is None and cfg.data.get("catalog", {}).get("auto_add"):
                    # giro completo: nuovi progetti nelle cartelle del catalogo
                    from . import autoadd
                    new = autoadd.run(cfg)
                    if new:
                        notify.send(cfg, "sync", "Nuovi progetti aggiunti",
                                    ", ".join(new), key="autoadd-" + ",".join(new))
                        if cfg.data["catalog"].get("auto_share"):
                            autoadd.share_new(cfg, peer_name, new)
                        cfg = cfg_loader()
                run = projects
                if todo is not None:
                    run = [n for n in todo if not projects or n in projects]
                    if not run:
                        gate.done(False)       # niente di cambiato da nessuna delle due parti
                if todo is None or run:
                    again = False
                    for rep in sync_peer(cfg, peer_name, run, progress=progress, meter=meter,
                                         skip_paused=True, cancel=stop, defer_active=True):
                        if rep.actions or rep.errors:
                            log(rep.summary())
                        notify.report(cfg, rep)
                        if on_report:
                            on_report(rep)
                        again = again or bool(rep.deferred) or bool(rep.errors)
                    # file rimandati o errori: il progetto va riguardato al giro dopo
                    if not again:
                        gate.done(todo is None)
            backoff = 0.0
        except PeerUnreachable as exc:
            backoff = min(300.0, (backoff * 2) or every)
            log(f"{exc}; nuovo tentativo fra {int(backoff)} s", "WARN")
            if backoff >= 300:
                notify.send(cfg, "error", f"{peer_name} non raggiungibile",
                            "Il sync continuo riprova ogni 5 minuti. Cosa fare: "
                            "`cbridge doctor` o finestra > Diagnosi.", key=peer_name)
        except Conflict as exc:
            log(f"sync rinviato: {exc}", "WARN")
        except CBError as exc:
            backoff = min(300.0, (backoff * 2) or every)
            log(f"sync fallito: {exc}", "ERROR")
            notify.send(cfg, "error", f"sync con {peer_name} fallito", str(exc)[:200],
                        key=peer_name)
        wait = backoff or every
        end = time.time() + wait
        while time.time() < end:
            if stop and stop():
                return
            time.sleep(min(0.5, max(0.0, end - time.time())))
