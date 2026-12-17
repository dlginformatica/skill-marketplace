"""Prova automatica fra due PC reali (`cbridge selftest --peer <pc>`, dalla 4.0).

Crea su questo PC un progetto di prova usa e getta (`cb-selftest-<data>`), lo invia al PC
abbinato e verifica, passo per passo, le funzioni che contano davvero fra due macchine:
collegamento e latenza, invio e velocita', modifica da una parte e dall'altra, unione a
tre vie di due modifiche diverse allo stesso testo, prenotazione, verifica completa delle
impronte. Alla fine toglie il progetto da entrambi i PC (il PC remoto accetta di
cancellare solo i progetti creati da selftest, dentro la sua cartella dei progetti) e
restituisce un rapporto. E' anche la prova end-to-end di Tailscale, se il partner e'
raggiunto attraverso la rete privata.
"""

from __future__ import annotations

import os
import shutil
import time
from typing import Any, Callable, Dict, List, Optional

from .common import CBError, human_bytes, sha256_bytes, stamp
from .config import Config

SELFTEST_PREFIX = "cb-selftest-"
Step = Dict[str, Any]


def run(cfg_loader: Callable[[], Config], peer: str, size_mb: float = 2.0,
        progress: Optional[Callable[[str], None]] = None, keep: bool = False) -> List[Step]:
    from . import engine, ownership
    from .client import RemotePeer
    say = progress or (lambda m: None)
    steps: List[Step] = []
    name = SELFTEST_PREFIX + stamp()
    cfg = cfg_loader()
    root = cfg.home / "selftest" / name
    created_remote = False

    def step(title: str, fn: Callable[[], str]) -> bool:
        say(title)
        t0 = time.time()
        try:
            detail = fn()
            steps.append({"passo": title, "esito": "ok", "dettaglio": detail,
                          "secondi": round(time.time() - t0, 2)})
            return True
        except Exception as exc:  # noqa: BLE001 - ogni passo riporta il proprio errore
            steps.append({"passo": title, "esito": "errore", "dettaglio": str(exc)[:300],
                          "secondi": round(time.time() - t0, 2)})
            return False

    def c() -> Config:
        return cfg_loader()

    def s_connect() -> str:
        t0 = time.time()
        rp, info = engine.connect(c(), peer, relocate=True)
        rp.close()
        ms = (time.time() - t0) * 1000
        return (f"{info.get('machine', peer)}, Claude Bridge {info.get('version', '?')}, "
                f"risposta in {ms:.0f} ms")

    def s_create() -> str:
        root.mkdir(parents=True, exist_ok=True)
        (root / "CLAUDE.md").write_text("# Progetto di prova\n\nriga 1\nriga 2\nriga 3\n"
                                        "riga 4\nriga 5\n", encoding="utf-8")
        (root / "note.md").write_text("nota iniziale\n", encoding="utf-8")
        blob = os.urandom(int(size_mb * 1024 * 1024))
        (root / "dati.bin").write_bytes(blob)
        cc = c()
        cc.add_project(name, str(root), {"files": True, "history": False, "claude_json": False,
                                         "todos": False, "file_history": False, "skills": []})
        cc.project(name)["auto_sync"] = False
        cc.project(name)["selftest"] = True
        cc.save()
        return f"cartella {root}, {human_bytes(len(blob))} di dati casuali"

    def s_push() -> str:
        nonlocal created_remote
        cc = c()
        rp, _ = engine.connect(cc, peer)
        try:
            rp.create_project(name, name, cc.project(name)["components"], auto_sync=False,
                              selftest=True)
            created_remote = True
        finally:
            rp.close()
        t0 = time.time()
        rep = engine.push_project(cc, peer, name, dirname=name, keep_sync=True, reserve=False)
        if rep.errors:
            raise CBError("; ".join(rep.errors[:2]))
        dt = max(0.001, time.time() - t0)
        return f"{human_bytes(rep.bytes_up)} in {dt:.1f} s ({human_bytes(rep.bytes_up / dt)}/s)"

    def s_local_change() -> str:
        (root / "note.md").write_text("nota modificata su questo PC\n", encoding="utf-8")
        rep = engine.sync_project(c(), peer, name)
        if "PUSH" not in rep.counts():
            raise CBError(f"atteso un invio, ottenuto: {rep.summary()}")
        return rep.summary()

    def s_remote_change() -> str:
        cc = c()
        rp = RemotePeer.from_config(cc, peer)
        try:
            data = b"file creato sul PC remoto\n"
            import io
            rp.lock(name, True)
            try:
                rp.put(name, "f/remoto.md", io.BytesIO(data), len(data), sha256_bytes(data),
                       time.time(), None)
            finally:
                rp.lock(name, False)
        finally:
            rp.close()
        rep = engine.sync_project(cc, peer, name)
        if not (root / "remoto.md").is_file():
            raise CBError(f"il file remoto non e' arrivato: {rep.summary()}")
        return rep.summary()

    def s_merge3() -> str:
        cc = c()
        from .local import LocalProject
        lp = LocalProject(cc, name)
        base = (root / "CLAUDE.md").read_text(encoding="utf-8")
        cur_h = lp.manifest()["f/CLAUDE.md"]["h"]
        # modifica remota in testa, modifica locale in coda: un'unione pulita e' possibile
        theirs = base.replace("# Progetto di prova", "# Progetto di prova (titolo remoto)")
        rp = RemotePeer.from_config(cc, peer)
        try:
            import io
            b = theirs.encode("utf-8")
            rp.lock(name, True)
            try:
                rp.put(name, "f/CLAUDE.md", io.BytesIO(b), len(b), sha256_bytes(b),
                       time.time(), cur_h)
            finally:
                rp.lock(name, False)
        finally:
            rp.close()
        (root / "CLAUDE.md").write_text(base + "riga aggiunta qui\n", encoding="utf-8")
        rep = engine.sync_project(cc, peer, name)
        got = (root / "CLAUDE.md").read_text(encoding="utf-8")
        if "titolo remoto" not in got or "riga aggiunta qui" not in got:
            raise CBError(f"unione a tre vie non riuscita: {rep.summary()}")
        return rep.summary()

    def s_ownership() -> str:
        cc = c()
        msg = engine.set_reservation(cc, peer, name, True)
        o = ownership.get(c(), name)
        if o["owner"] != cc.machine:
            raise CBError(f"titolare inatteso: {o}")
        engine.set_reservation(c(), peer, name, False)
        return msg

    def s_verify() -> str:
        cc = c()
        from .local import LocalProject
        L = LocalProject(cc, name).manifest()
        rp = RemotePeer.from_config(cc, peer)
        try:
            R = rp.manifest(name, full=True).get("items", {})
        finally:
            rp.close()
        diff = sorted(k for k in set(L) | set(R) if L.get(k, {}).get("h") != R.get(k, {}).get("h"))
        if diff:
            raise CBError("impronte diverse: " + ", ".join(diff[:5]))
        return f"{len(L)} elementi identici sui due PC"

    ok = step("collegamento con il partner", s_connect)
    if ok:
        ok = step("creazione del progetto di prova", s_create)
    if ok:
        ok = step("invio al partner e velocita'", s_push)
    if ok:
        step("modifica su questo PC", s_local_change)
        step("modifica sul partner", s_remote_change)
        step("unione a tre vie di due modifiche diverse", s_merge3)
        step("prenotazione", s_ownership)
        step("verifica completa delle impronte", s_verify)
    if not keep:
        def s_clean() -> str:
            out = []
            if created_remote:
                rp = RemotePeer.from_config(c(), peer)
                try:
                    rp.selftest_cleanup(name)
                    out.append("rimosso dal partner")
                finally:
                    rp.close()
            cc = c()
            if name in cc.data["projects"]:
                del cc.data["projects"][name]
                cc.save()
            if root.exists():
                for f in root.rglob("*"):
                    ownership.make_writable(f)
                shutil.rmtree(root, ignore_errors=True)
            out.append("rimosso da questo PC")
            return ", ".join(out)
        step("pulizia", s_clean)
    return steps


def lines(steps: List[Step]) -> List[str]:
    out = []
    for s in steps:
        mark = "[ok]  " if s["esito"] == "ok" else "[ERR] "
        out.append(f"{mark}{s['passo']} ({s['secondi']} s): {s['dettaglio']}")
    bad = sum(1 for s in steps if s["esito"] != "ok")
    out.append("Esito: tutte le prove superate." if not bad else f"Esito: {bad} prove fallite.")
    return out


def stale(cfg: Config) -> List[str]:
    """Progetti di prova rimasti (selftest interrotto): da togliere con `selftest --clean`."""
    return sorted(n for n, p in cfg.data["projects"].items()
                  if n.startswith(SELFTEST_PREFIX) and p.get("selftest"))

