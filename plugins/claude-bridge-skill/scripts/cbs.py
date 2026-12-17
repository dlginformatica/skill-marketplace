#!/usr/bin/env python3
"""claude-bridge-skill: le funzioni di Claude Bridge 4.0.0 senza installare l'app.

Uso:  python cbs.py <comando> [opzioni]      (sola libreria standard, Python 3.9+)

Tutti i comandi di `cbridge` 4.0.0 passano al motore incluso in `motore/cbridge`
(stessa riga di comando, stessi dati in ~/.claude-bridge, quindi interoperabile con
l'app installata). In più:

  cartella crea|abbina|stato|ambiente|pulisci   punto di scambio su cartella condivisa
                                                (OneDrive, Drive, SMB, Tailscale, USB):
                                                dopo `crea`/`abbina` la cartella è un
                                                peer come gli altri (--peer NOME)
  ambiente esporta|confronta|applica --file F   confronto e allineamento degli ambienti
                                                tramite un file, senza rete
  funzioni                                      che cosa fa la skill e che cosa richiede l'app
  versione                                      versioni di skill e motore

Comandi che richiedono l'app installata (bloccati con spiegazione): gui, tray,
service install, comandi install, mcp install, update.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "motore"))
sys.path.insert(0, str(HERE))

SKILL_VERSION = "1.0.0"

from cbridge import __version__ as MOTORE_VERSION  # noqa: E402
from cbridge.common import CBError  # noqa: E402
from cbridge.config import Config, data_home  # noqa: E402

import cbs_cartella  # noqa: E402

cbs_cartella.install_hooks()

# ---------------------------------------------------------------------- #
# Funzioni che richiedono l'app
# ---------------------------------------------------------------------- #
APP_ONLY = {
    ("gui",): "la finestra di controllo è parte dell'app (Claude Bridge.cmd o ClaudeBridge.exe)",
    ("tray",): "l'icona nell'area di notifica con sync continuo è parte dell'app",
    ("service", "install"): "l'avvio automatico all'accesso registra un percorso stabile del "
                            "programma; il percorso della skill cambia a ogni aggiornamento",
    ("comandi", "install"): "i comandi /cb-* richiamano un programma installato in un percorso "
                            "stabile; con la skill usare direttamente `cbs.py` (vedi `comandi show`)",
    ("mcp", "install"): "la registrazione del server MCP in Claude Code e Desktop punta a un "
                        "programma installato in un percorso stabile",
    ("update",): "l'aggiornamento degli eseguibili e l'invio dell'aggiornamento all'altro PC "
                 "riguardano l'app; la skill si aggiorna dal marketplace skill-dlg",
}
FOREGROUND = {"run", "watch", "serve"}

GLOBAL_WITH_VALUE = {"--home"}
GLOBAL_FLAGS = {"--verbose-log"}


def _split_globals(argv: List[str]) -> tuple:
    glob: List[str] = []
    rest: List[str] = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if not rest and a in GLOBAL_WITH_VALUE and i + 1 < len(argv):
            glob += [a, argv[i + 1]]
            i += 2
            continue
        if not rest and (a in GLOBAL_FLAGS or a.startswith("--home=")):
            glob.append(a)
            i += 1
            continue
        rest.append(a)
        i += 1
    return glob, rest


def _home_from(glob: List[str]) -> Optional[str]:
    for i, a in enumerate(glob):
        if a == "--home":
            return glob[i + 1]
        if a.startswith("--home="):
            return a.split("=", 1)[1]
    return None


def _cfg(home: Optional[str]) -> Config:
    return Config.load(data_home(home))


def _app_only(rest: List[str]) -> Optional[str]:
    words = [w for w in rest if not w.startswith("-")]
    for key, why in APP_ONLY.items():
        if tuple(words[:len(key)]) == key:
            return why
    return None


# ---------------------------------------------------------------------- #
# cartella
# ---------------------------------------------------------------------- #
def cmd_cartella(home: Optional[str], argv: List[str]) -> int:
    ap = argparse.ArgumentParser(prog="cbs.py cartella",
                                 description="Punto di scambio su cartella condivisa.")
    sub = ap.add_subparsers(dest="c", required=True)
    c1 = sub.add_parser("crea", help="crea il punto di scambio e stampa il codice da dare "
                                     "all'altro PC")
    c1.add_argument("--cartella", required=True)
    c1.add_argument("--nome", default="cartella")
    c2 = sub.add_parser("abbina", help="collega questo PC a un punto di scambio esistente")
    c2.add_argument("--cartella", required=True)
    c2.add_argument("--codice", required=True)
    c2.add_argument("--nome", default="")
    c3 = sub.add_parser("stato", help="progetti, conflitti, oggetti mancanti, ultimi accessi")
    c3.add_argument("--peer")
    c3.add_argument("--json", action="store_true")
    c4 = sub.add_parser("ambiente", help="pubblica ambiente e catalogo di questo PC")
    c4.add_argument("--peer", required=True)
    c4.add_argument("--con-segreti", action="store_true",
                    help="include le chiavi MCP (solo se anche server.share_secrets è attivo)")
    c5 = sub.add_parser("pulisci", help="sposta nel cestino della cartella gli oggetti non più "
                                        "usati")
    c5.add_argument("--peer", required=True)
    c5.add_argument("--giorni", type=float, default=30.0)
    c5.add_argument("--esegui", action="store_true", help="senza: solo anteprima")
    a = ap.parse_args(argv)
    cfg = _cfg(home)
    if a.c == "crea":
        r = cbs_cartella.create(cfg, a.cartella, a.nome)
        print(f"Punto di scambio creato: {r['root']}")
        print(f"Peer su questo PC: {r['peer']}")
        print("Codice da digitare sull'altro PC (non inviarlo per email né scriverlo nella "
              "cartella):")
        print("  " + r["code"])
        print(f"Sull'altro PC: python cbs.py cartella abbina --cartella <percorso locale della "
              f"stessa cartella> --codice <codice>")
        print(f"Poi qui: python cbs.py push-project <progetto> --to {r['peer']} --preview")
        return 0
    if a.c == "abbina":
        r = cbs_cartella.join(cfg, a.cartella, a.codice, a.nome)
        print(f"Questo PC usa il punto di scambio {r['root']} come peer '{r['peer']}'.")
        print(f"Progetti disponibili: python cbs.py pull-project <progetto> --peer {r['peer']} "
              f"--path <cartella> --preview")
        return 0
    if a.c == "stato":
        rows = cbs_cartella.status(cfg, a.peer)
        if a.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
            return 0
        if not rows:
            print("Nessun punto di scambio su cartella configurato.")
        for r in rows:
            print(f"{r['peer']}: {r['root']}")
            if r.get("error"):
                print(f"  [errore] {r['error']}")
                continue
            if not r["projects"]:
                print("  nessun progetto")
            for p in r["projects"]:
                print(f"  {p['name']}: {p['items']} elementi, {p['bytes'] / 1048576:.1f} MB"
                      + (f", titolare {p['owner']}" if p["owner"] else "")
                      + (f", {p['conflicts']} copie di conflitto" if p["conflicts"] else "")
                      + (f", {p['missing_objects']} contenuti non ancora arrivati"
                         if p["missing_objects"] else "")
                      + (f", {p['bad_lines']} righe con firma non valida" if p["bad_lines"]
                         else "")
                      + ("" if p["local"] else " (non ancora su questo PC)"))
                for m, t in sorted(p["machines"].items()):
                    print(f"      ultimo invio di {m}: {t}")
        return 0
    if a.c == "ambiente":
        for ln in cbs_cartella.publish_env(cfg, a.peer, a.con_segreti):
            print(ln)
        print(f"Sull'altro PC: python cbs.py env check --peer <nome della cartella>")
        return 0
    r = cbs_cartella.prune(cfg, a.peer, a.giorni, dry_run=not a.esegui)
    verb = "spostati" if a.esegui else "da spostare (anteprima)"
    print(f"Oggetti non usati da più di {a.giorni:g} giorni {verb}: {r['objects']} "
          f"({r['bytes'] / 1048576:.1f} MB)")
    if a.esegui and r["objects"]:
        print(f"Nel cestino della cartella: {r['trash']} (svuotarlo a mano quando opportuno)")
    return 0


# ---------------------------------------------------------------------- #
# ambiente via file
# ---------------------------------------------------------------------- #
class _FilePeer:
    def __init__(self, data: Dict[str, Any]) -> None:
        self.data = data
        self.on_bytes = None

    def env(self) -> Dict[str, Any]:
        return self.data["profile"]

    def env_config(self) -> Dict[str, Any]:
        return self.data["config"]

    def close(self) -> None:
        return None


def _read_env_file(path: str) -> Dict[str, Any]:
    import hashlib
    raw = Path(path).expanduser().read_bytes()
    data = json.loads(raw.decode("utf-8"))
    body = data.get("body")
    if not isinstance(body, dict) or data.get("format") != "cbs-ambiente/1":
        raise CBError(f"{path}: non è un file di ambiente di claude-bridge-skill")
    canon = json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")
    if hashlib.sha256(canon).hexdigest() != data.get("sha256"):
        raise CBError(f"{path}: impronta non corrispondente, file alterato o incompleto")
    return body


def cmd_ambiente(home: Optional[str], glob: List[str], argv: List[str]) -> int:
    ap = argparse.ArgumentParser(prog="cbs.py ambiente",
                                 description="Confronto e allineamento degli ambienti via file.")
    sub = ap.add_subparsers(dest="c", required=True)
    e1 = sub.add_parser("esporta")
    e1.add_argument("--file", required=True)
    e1.add_argument("--con-segreti", action="store_true")
    e2 = sub.add_parser("confronta")
    e2.add_argument("--file", required=True)
    e3 = sub.add_parser("applica")
    e3.add_argument("--file", required=True)
    a, extra = ap.parse_known_args(argv)
    if a.c == "esporta" and extra:
        ap.error("opzioni non riconosciute: " + " ".join(extra))
    if a.c == "esporta":
        import hashlib
        from cbridge import envcheck
        cfg = _cfg(home)
        allow = bool(a.con_segreti and cfg.data["server"].get("share_secrets"))
        body = {"machine": cfg.machine, "t": time.time(), "profile": envcheck.profile(cfg),
                "config": envcheck.client_config(cfg, secrets=allow)}
        canon = json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")
        out = {"format": "cbs-ambiente/1", "sha256": hashlib.sha256(canon).hexdigest(),
               "body": body}
        p = Path(a.file).expanduser()
        p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Ambiente di {cfg.machine} scritto in {p}"
              + (" (con i segreti MCP)" if allow else " (senza i segreti dei server MCP)"))
        if a.con_segreti and not allow:
            print("--con-segreti ignorato: richiede anche server.share_secrets attivo.")
        print("Sull'altro PC: python cbs.py ambiente confronta --file <file>")
        return 0
    body = _read_env_file(a.file)
    from cbridge import cli, engine
    label = "file:" + str(body.get("machine", "altro-PC"))
    orig = engine.connect

    def fake_connect(cfg: Config, peer_name: str, relocate: bool = True) -> Any:
        if peer_name == label:
            return _FilePeer(body), {"machine": body.get("machine")}
        return orig(cfg, peer_name, relocate)

    engine.connect = fake_connect  # type: ignore[assignment]
    sc = "check" if a.c == "confronta" else "apply"
    rest = [x for x in extra if x != "--"]
    return cli.main(glob + ["env", sc, "--peer", label] + rest)


# ---------------------------------------------------------------------- #
FUNZIONI = """\
claude-bridge-skill {sv} (motore Claude Bridge {mv})

Funziona con la sola skill (Python 3.9+, nessuna installazione):
  - sfoglia progetti (catalog), inventario, profili, sessioni selettive
  - trasferimento e sync bidirezionale fra due PC:
      * cartella condivisa (OneDrive, Drive, SMB, Tailscale, USB): cartella crea/abbina,
        poi push-project / pull-project / sync / own / verify / merge con --peer <cartella>
      * rete locale o Tailscale: init, pin/connect, serve (in primo piano, sull'altro PC),
        poi gli stessi comandi con --peer <PC>
      * casella (mailbox) per invii una tantum su cartella
  - merge di progetti sullo stesso PC e fra PC (PC:progetto), con anteprima
  - conflitti, versioni, cestino, punti di ripristino (rollback), passaggio di consegne
  - confronto e allineamento degli ambienti: env check/apply via rete o cartella,
    `ambiente esporta/confronta/applica --file` senza rete
  - account Claude sullo stesso PC (account list/new/add/policy/migrate), mai credenziali
  - archivio delle chat di claude.ai (account chats import/search) e ricerca nelle chat
  - esportazione verso 8 harness (harness list/export) e capsula project-capsule
  - simulazione preventiva di ogni operazione (simulate) con indice di fedeltà
  - diagnosi (doctor), collaudo (selftest), sync continuo in primo piano (run, watch)

Richiede l'app Claude Bridge installata:
  - gui, tray, service install (avvio automatico), comandi install (/cb-*),
    mcp install (server MCP registrato), update (aggiornamento degli eseguibili)
  - sync continuo che sopravvive alla chiusura della sessione
"""


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
        except (ValueError, OSError):
            pass
    argv = list(sys.argv[1:] if argv is None else argv)
    glob, rest = _split_globals(argv)
    home = _home_from(glob)
    if not rest or rest[0] in ("-h", "--help", "aiuto"):
        print(__doc__)
        print("Comandi del motore: python cbs.py --help-motore")
        return 0
    try:
        if rest[0] == "--help-motore":
            from cbridge import cli
            return cli.main(["--help"])
        if rest[0] in ("versione", "--version"):
            print(f"claude-bridge-skill {SKILL_VERSION}, motore cbridge {MOTORE_VERSION}")
            return 0
        if rest[0] == "funzioni":
            print(FUNZIONI.format(sv=SKILL_VERSION, mv=MOTORE_VERSION))
            return 0
        why = _app_only(rest)
        if why:
            print(f"[richiede l'app] «{' '.join(rest[:2])}»: {why}.", file=sys.stderr)
            print("Installare Claude Bridge 4.0.0 (repository dlginformatica/claude-bridge) "
                  "oppure usare l'equivalente della skill indicato da `cbs.py funzioni`.",
                  file=sys.stderr)
            return 4
        if rest[0] == "cartella":
            return cmd_cartella(home, rest[1:])
        if rest[0] == "ambiente":
            return cmd_ambiente(home, glob, rest[1:])
        if rest[0] in FOREGROUND:
            print(f"[skill] «{rest[0]}» resta attivo solo finché questo processo è in "
                  f"esecuzione (Ctrl+C per fermarlo); per il funzionamento permanente serve "
                  f"l'app.", file=sys.stderr)
    except CBError as exc:
        print(f"[errore] {exc}", file=sys.stderr)
        return 2
    from cbridge import cli
    return cli.main(glob + rest)


if __name__ == "__main__":
    sys.exit(main())
