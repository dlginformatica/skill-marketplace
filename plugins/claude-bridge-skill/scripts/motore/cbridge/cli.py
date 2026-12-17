"""Interfaccia a riga di comando di Claude Bridge (`cbridge`)."""

from __future__ import annotations

import argparse
import base64
import json
import socket
import sys
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlsplit

from . import __version__, common, launch, locks, tailnet
from .common import CBError, human_bytes, log
from .config import DEFAULT_PORT, Config, data_home, default_machine, new_secret, safe_name

PAIR_PREFIX = "CBPAIR1-"


# ---------------------------------------------------------------------- #
# Utilita'
# ---------------------------------------------------------------------- #
def _home(args: argparse.Namespace) -> Path:
    return data_home(getattr(args, "home", None))


def _cfg(args: argparse.Namespace) -> Config:
    cfg = Config.load(_home(args))
    common.set_log_file(cfg.log_path())
    return cfg


def _lan_ip(target: str = "192.0.2.1") -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect((target, 9))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def _fingerprint(cfg: Config) -> str:
    from .tlsgen import fingerprint_of_pem
    tls = cfg.data["server"]["tls"]
    if not tls.get("enabled", True):
        return ""
    p = Path(tls["cert"])
    return fingerprint_of_pem(p) if p.exists() else ""


def _advertised_url(cfg: Config, toward: str = "192.0.2.1") -> str:
    srv = cfg.data["server"]
    host = srv.get("advertise_host") or _lan_ip(toward)
    scheme = "https" if srv["tls"].get("enabled", True) else "http"
    return f"{scheme}://{host}:{srv['port']}"


def _ensure_tls(cfg: Config, use_openssl: bool = False, force: bool = False) -> str:
    from .tlsgen import write_cert
    tls = cfg.data["server"]["tls"]
    if not tls.get("enabled", True):
        return ""
    cert, key = Path(tls["cert"]), Path(tls["key"])
    if cert.exists() and key.exists() and not force:
        return _fingerprint(cfg)
    print("Generazione del certificato TLS (RSA 2048, qualche secondo)…", flush=True)
    sans = ["localhost", "127.0.0.1", _lan_ip(), socket.gethostname()]
    return write_cert(cert, key, cfg.machine, [s for s in sans if s], use_openssl)


def _print_report(rep: Any, verbose: bool) -> None:
    print(rep.summary())
    if verbose:
        for a in rep.actions[:500]:
            print(f"  {a['action']:<14} {a['key']}" + (f"  — {a['detail']}" if a["detail"] else ""))
        if len(rep.actions) > 500:
            print(f"  … altre {len(rep.actions) - 500} azioni (usare --json per l'elenco completo)")
    for e in rep.errors:
        print(f"  [avviso] {e}")
    for s in (rep.skipped_local + rep.skipped_remote)[:50]:
        print(f"  [escluso] {s}")
    for k in getattr(rep, "deferred", [])[:50]:
        print(f"  [rinviato] {k}: in scrittura proprio ora, passera' al prossimo giro")
    if rep.conflicts:
        print("  Conflitti risolti senza perdita: le versioni alternative sono accanto ai "
              "file come *.conflict-<pc>-<data>.*")
    if not rep.dry_run:
        print(f"  ↑ {human_bytes(rep.bytes_up)}  ↓ {human_bytes(rep.bytes_down)}  "
              f"in {rep.elapsed:.1f} s")


class TextMeter:
    """Barra di avanzamento testuale su stderr (solo se e' un terminale)."""

    def __init__(self, enabled: bool = True, width: int = 28) -> None:
        self.enabled = enabled and sys.stderr.isatty()
        self.width = width
        self.last = 0.0
        self.shown = False

    def __call__(self, ev: Dict[str, Any]) -> None:
        if not self.enabled:
            return
        import time as _t
        now = _t.time()
        if ev.get("phase") == "trasferimento" and now - self.last < 0.1:
            return
        self.last = now
        sys.stderr.write("\r" + meter_line(ev, self.width) + " " * 4)
        sys.stderr.flush()
        self.shown = True
        if ev.get("phase") == "fine":
            self.close()

    def close(self) -> None:
        if self.shown:
            sys.stderr.write("\n")
            sys.stderr.flush()
            self.shown = False


def meter_fraction(ev: Dict[str, Any]) -> float:
    """Frazione completata: per byte se ci sono byte da muovere, altrimenti per elementi."""
    if ev.get("phase") == "fine":
        return 1.0
    tb = int(ev.get("total_bytes") or 0)
    to = int(ev.get("total_ops") or 0)
    if tb > 0:
        return max(0.0, min(1.0, int(ev.get("done_bytes") or 0) / tb))
    if to > 0:
        return max(0.0, min(1.0, int(ev.get("done_ops") or 0) / to))
    return 0.0


def meter_line(ev: Dict[str, Any], width: int = 28) -> str:
    f = meter_fraction(ev)
    n = int(round(f * width))
    bar = "#" * n + "-" * (width - n)
    if ev.get("phase") == "inventario":
        return f"{ev.get('project')}: inventario dei due PC…"
    tail = f"{ev.get('done_ops', 0)}/{ev.get('total_ops', 0)} file"
    if ev.get("total_bytes"):
        tail += (f", {human_bytes(min(int(ev.get('done_bytes') or 0), int(ev['total_bytes'])))}"
                 f" di {human_bytes(int(ev['total_bytes']))}")
    return f"{ev.get('project')} [{bar}] {f * 100:5.1f}%  {tail}"


def _print_preview(reps: List[Any]) -> None:
    from .engine import plan_summary
    for r in reps:
        lines = plan_summary(r)
        print("ANTEPRIMA — " + lines[0])
        for ln in lines[1:]:
            print(f"  {ln}")
        for a in r.actions[:40]:
            print(f"    {a['action']:<14} {a['key']}" + (f"  — {a['detail']}" if a["detail"] else ""))
        if len(r.actions) > 40:
            print(f"    … altre {len(r.actions) - 40} voci (elenco completo con --json)")


def _confirm(question: str) -> bool:
    if not sys.stdin.isatty():
        raise CBError("conferma richiesta ma l'ingresso non e' interattivo: usare --yes")
    try:
        ans = input(f"{question} [s/N] ").strip().lower()
    except EOFError:
        return False
    return ans in ("s", "si", "sì", "y", "yes")


def _default_peer(cfg: Config, given: Optional[str]) -> str:
    if given:
        return given
    drive = cfg.data["sync"].get("drive_peer")
    if drive:
        return drive
    with_url = [n for n, p in cfg.data["peers"].items() if p.get("url")]
    if len(with_url) == 1:
        return with_url[0]
    raise CBError("indicare il peer con --peer (peer noti: " +
                  (", ".join(sorted(cfg.data["peers"])) or "nessuno") + ")")


# ---------------------------------------------------------------------- #
# Comandi
# ---------------------------------------------------------------------- #
def cmd_init(args: argparse.Namespace) -> int:
    home = _home(args)
    cfg = Config.load(home, must_exist=False)
    existed = (home / "config.json").exists()
    if args.machine:
        cfg.data["machine"] = safe_name(args.machine)
    elif not existed:
        cfg.data["machine"] = default_machine()
    if not cfg.data.get("secret"):
        cfg.data["secret"] = new_secret()
    if args.port:
        cfg.data["server"]["port"] = args.port
    if args.bind:
        cfg.data["server"]["bind"] = args.bind
    if args.no_tls:
        cfg.data["server"]["tls"]["enabled"] = False
    if args.projects_root:
        cfg.data["server"]["projects_root"] = str(Path(args.projects_root).expanduser())
    if args.advertise_host:
        cfg.data["server"]["advertise_host"] = args.advertise_host
    cfg.save()
    fp = _ensure_tls(cfg, args.openssl)
    common.set_log_file(cfg.log_path())
    print(f"Claude Bridge {__version__} {'aggiornato' if existed else 'inizializzato'} in {home}")
    print(f"  macchina      : {cfg.machine}")
    print(f"  server        : {cfg.data['server']['bind']}:{cfg.data['server']['port']} "
          f"({'TLS' if fp else 'SENZA TLS'})")
    if fp:
        print(f"  impronta TLS  : {fp}")
    print(f"  progetti nuovi: {cfg.projects_root}")
    print("Passo successivo: `cbridge pin` su questo PC (mostra IP e PIN), poi "
          "`cbridge connect <IP> --pin <PIN>` sull'altro PC; oppure la finestra: "
          + ("ClaudeBridge.exe" if launch.frozen() else "Claude Bridge.cmd"))
    return 0


def cmd_pair_code(args: argparse.Namespace) -> int:
    cfg = _cfg(args)
    url = args.url or _advertised_url(cfg)
    payload = {"m": cfg.machine, "u": url, "f": _fingerprint(cfg), "s": cfg.data["secret"]}
    code = PAIR_PREFIX + base64.urlsafe_b64encode(
        json.dumps(payload, separators=(",", ":")).encode()).decode().rstrip("=")
    print("Codice di abbinamento (contiene il SEGRETO: trattarlo come una password, "
          "trasmetterlo solo per canale fidato):\n")
    print(code)
    print(f"\nSull'altro PC: cbridge pair {code[:24]}…   (URL annunciato: {url})")
    print("Questo PC deve essere in ascolto: `cbridge serve` (o `cbridge run`).")
    return 0


def _decode_pair(code: str) -> Dict[str, str]:
    code = code.strip()
    if not code.startswith(PAIR_PREFIX):
        raise CBError("codice di abbinamento non riconosciuto")
    raw = code[len(PAIR_PREFIX):]
    raw += "=" * (-len(raw) % 4)
    try:
        d = json.loads(base64.urlsafe_b64decode(raw).decode())
    except ValueError as exc:
        raise CBError(f"codice di abbinamento illeggibile: {exc}") from exc
    for k in ("m", "u", "s"):
        if not d.get(k):
            raise CBError("codice di abbinamento incompleto")
    return d


def cmd_pair(args: argparse.Namespace) -> int:
    from .client import RemotePeer
    from .protocol import pair_proof
    d = _decode_pair(args.code)
    home = _home(args)
    cfg = Config.load(home, must_exist=False)
    fresh = not (home / "config.json").exists()
    if args.machine:
        cfg.data["machine"] = safe_name(args.machine)
    if not cfg.data.get("secret"):
        cfg.data["secret"] = new_secret()
    if cfg.machine == d["m"]:
        raise CBError(f"i due PC hanno lo stesso nome macchina '{cfg.machine}': "
                      f"usare --machine per assegnarne uno diverso")
    cfg.save()
    my_fp = _ensure_tls(cfg)
    common.set_log_file(cfg.log_path())
    peer_name = safe_name(args.name or d["m"])
    cfg.data["peers"][peer_name] = {"url": d["u"], "fingerprint": d.get("f", ""),
                                    "projects": "*", "secret": d["s"]}
    if not cfg.data["sync"].get("drive_peer") or args.drive:
        cfg.data["sync"]["drive_peer"] = peer_name
    cfg.save()
    rp = RemotePeer.from_config(cfg, peer_name)
    try:
        info = rp.hello()
        host = urlsplit(d["u"]).hostname or "192.0.2.1"
        my_url = "" if args.client_only else _advertised_url(cfg, host)
        rp.pair(cfg.machine, my_url, my_fp, pair_proof(rp.secret, cfg.machine, my_fp))
    finally:
        rp.close()
    print(f"Abbinato con '{info.get('machine')}' ({d['u']}), Claude Bridge {info.get('version')}.")
    print(f"  progetti sul peer: {', '.join(info.get('projects', [])) or 'nessuno'}")
    if fresh:
        print(f"  configurazione creata in {home} come macchina '{cfg.machine}'")
    if my_url:
        print(f"  il peer puo' contattare questo PC su {my_url} (avviare `cbridge serve`)")
    print("Passi successivi: `cbridge pull-project <nome> --path <cartella>` per portare qui un "
          "progetto, `cbridge push-project <nome>` per mandarne uno, `cbridge run` per il sync "
          "continuo.")
    return 0


def cmd_pin(args: argparse.Namespace) -> int:
    from .pairing import close_pin, current_pin, format_pin, open_pin
    cfg = _cfg(args)
    if args.close:
        close_pin(cfg)
        print("Finestra di abbinamento chiusa.")
        return 0
    d = current_pin(cfg) if not args.new else None
    d = d or open_pin(cfg, int(args.minutes * 60))
    print(f"PIN di abbinamento di '{cfg.machine}': {format_pin(d['pin'])}")
    print(f"Valido {max(0, int((d['expires'] - __import__('time').time()) / 60))} minuti, "
          f"monouso, massimo {cfg.data['server'].get('pin_attempts', 5)} tentativi.")
    print(f"Indirizzi di questo PC (porta {cfg.data['server']['port']}):")
    for line in _address_lines():
        print("  " + line)
    print(f"Sull'altro PC: cbridge connect <IP> --pin {format_pin(d['pin'])}")
    ts_ip, ts_name = tailnet.info()
    if ts_ip:
        print(f"Da un'altra rete, via Tailscale: cbridge connect {ts_name or ts_ip} "
              f"--pin {format_pin(d['pin'])}")
    else:
        print("Per collegare PC su reti diverse installare Tailscale su entrambi "
              "(manuale, capitolo 5.1).")
    print("Questo PC deve essere in ascolto (`cbridge run` o GUI > Avvia server).")
    return 0


def _local_ips() -> List[str]:
    ips = {_lan_ip()}
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    ts_ip, _ = tailnet.info()
    if ts_ip:
        ips.add(ts_ip)
    return sorted(i for i in ips if not i.startswith("127.")) or ["127.0.0.1"]


def _address_lines() -> List[str]:
    """Indirizzi di questo PC con l'indicazione della rete (locale o Tailscale)."""
    return [tailnet.describe(ip) for ip in _local_ips()]


def _split_address(addr: str, default_port: int) -> tuple:
    a = addr.strip()
    if "://" in a:
        u = urlsplit(a)
        return u.hostname or "", u.port or default_port
    if a.count(":") == 1:
        h, p = a.split(":")
        return h, int(p)
    return a, default_port


def cmd_connect(args: argparse.Namespace) -> int:
    from .pairing import client_pair
    home = _home(args)
    cfg = Config.load(home, must_exist=False)
    if args.machine:
        cfg.data["machine"] = safe_name(args.machine)
    if not cfg.data.get("secret"):
        cfg.data["secret"] = new_secret()
    cfg.save()
    my_fp = _ensure_tls(cfg)
    common.set_log_file(cfg.log_path())
    host, port = _split_address(args.address, DEFAULT_PORT)
    my_url = "" if args.client_only else _advertised_url(cfg, host)
    res = client_pair(cfg, host, port, args.pin, my_url, my_fp, args.name or "")
    print(f"Collegato a '{res['machine']}' su {host}:{port}; impronta {res['fingerprint'][:16]}…")
    print(f"  progetti disponibili sul peer: {', '.join(res['projects']) or 'nessuno'}")
    if my_url:
        print(f"  il peer raggiunge questo PC su {my_url}")
    return 0


def paired_name(cfg: Config, fingerprint: str) -> str:
    """Nome del partner gia' abbinato con quell'impronta, o stringa vuota."""
    fp = (fingerprint or "").replace(":", "").lower()
    if not fp:
        return ""
    for n, p in cfg.data["peers"].items():
        if (p.get("fingerprint") or "").replace(":", "").lower() == fp:
            return n
    return ""


def cmd_discover(args: argparse.Namespace) -> int:
    from .discovery import find_partners
    cfg = Config.load(_home(args), must_exist=False)
    mine = _fingerprint(cfg) if (cfg.home / "config.json").exists() else ""
    found = [d for d in find_partners(args.port or cfg.data["server"]["port"], args.timeout,
                                      tailscale=not args.no_tailscale)
             if not mine or d.get("fingerprint") != mine]
    if args.json:
        for d in found:
            d["paired_as"] = paired_name(cfg, d.get("fingerprint", ""))
        print(json.dumps(found, indent=2, ensure_ascii=False))
        return 0
    if not found:
        ts = "" if args.no_tailscale or tailnet.info()[0] else \
            " Per PC su reti diverse installare Tailscale su entrambi."
        print("Nessun PC con Claude Bridge trovato (server spento, firewall o rete diversa: "
              "inserire l'IP a mano)." + ts)
    for d in found:
        known = paired_name(cfg, d.get("fingerprint", ""))
        where = d.get("via", "")
        if d.get("ts_name"):
            where += f", {d['ts_name']}"
        print(f"- {d.get('machine')}  {d['ip']}:{d.get('port')}  [{where}]  "
              f"{'TLS' if d.get('tls') else 'senza TLS'}  impronta "
              f"{str(d.get('fingerprint', ''))[:16]}…"
              + (f"  (gia' abbinato come '{known}')" if known else ""))
    new = [d for d in found if not paired_name(cfg, d.get("fingerprint", ""))]
    if new:
        d = new[0]
        print(f"Per abbinare: aprire il PIN sull'altro PC, poi qui: cbridge connect "
              f"{d['ip']}:{d.get('port')} --pin <PIN>")
    if args.update:
        from .discovery import relocate
        for n in sorted(cfg.data["peers"]):
            url = relocate(cfg, n, found=found)
            if url:
                print(f"Indirizzo di '{n}' aggiornato: {url}")
    return 0


def cmd_peers(args: argparse.Namespace) -> int:
    cfg = _cfg(args)
    if args.set_address:
        name, addr = args.set_address
        p = cfg.peer(name)
        host, port = _split_address(addr, DEFAULT_PORT)
        scheme = urlsplit(p.get("url") or "https://x").scheme or "https"
        p["url"] = f"{scheme}://{host}:{port}"
        cfg.save()
        print(f"Indirizzo di '{name}': {p['url']}")
        return 0
    if args.locate:
        from .discovery import relocate
        url = relocate(cfg, args.locate, timeout=args.timeout)
        print(f"'{args.locate}' ritrovato: nuovo indirizzo {url}" if url else
              f"'{args.locate}' non trovato a un indirizzo diverso da {cfg.peer(args.locate).get('url')} "
              f"(spento, firewall, rete diversa senza Tailscale, oppure indirizzo gia' corretto).")
        return 0 if url else 1
    if args.check:
        from .engine import connect
        for n in sorted(cfg.data["peers"]):
            if not cfg.data["peers"][n].get("url"):
                print(f"- {n}: solo client (non accetta connessioni)")
                continue
            before = cfg.data["peers"][n].get("url")
            try:
                rp, info = connect(cfg, n)
                rp.close()
                moved = cfg.data["peers"][n].get("url")
                from .engine import version_gap
                gap = version_gap(__version__, str(info.get("version", "")))
                print(f"- {n}: in linea, versione {info.get('version')}, "
                      f"progetti {', '.join(info.get('projects', [])) or 'nessuno'}"
                      + (f" (ritrovato a {moved})" if moved != before else "")
                      + (f"\n    ATTENZIONE: {gap}" if gap else ""))
            except CBError as exc:
                print(f"- {n}: NON raggiungibile ({exc})")
        return 0
    if args.remove:
        if cfg.data["peers"].pop(args.remove, None) is None:
            raise CBError(f"peer '{args.remove}' sconosciuto")
        if cfg.data["sync"].get("drive_peer") == args.remove:
            cfg.data["sync"]["drive_peer"] = ""
        cfg.save()
        print(f"Peer '{args.remove}' rimosso.")
        return 0
    if not cfg.data["peers"]:
        print("Nessun peer abbinato.")
    for n, p in sorted(cfg.data["peers"].items()):
        drv = " [sync continuo verso questo peer]" if cfg.data["sync"].get("drive_peer") == n else ""
        print(f"- {n}: {p.get('url') or '(solo client)'}  impronta "
              f"{(p.get('fingerprint') or '-')[:16]}…{drv}")
    return 0


def cmd_project(args: argparse.Namespace) -> int:
    cfg = _cfg(args)
    if args.pcmd == "add":
        comps: Dict[str, Any] = {}
        if args.skills:
            comps["skills"] = "all" if args.skills == "all" else \
                [s.strip() for s in args.skills.split(",") if s.strip()]
        for flag, key in (("no_history", "history"), ("no_claude_json", "claude_json"),
                          ("no_todos", "todos"), ("no_file_history", "file_history")):
            if getattr(args, flag):
                comps[key] = False
        if args.extra:
            extras = []
            for e in args.extra:
                if "=" not in e:
                    raise CBError("--extra vuole NOME=PERCORSO")
                n, p = e.split("=", 1)
                extras.append({"name": safe_name(n), "path": str(Path(p).expanduser())})
            comps["extra"] = extras
        path = Path(args.path).expanduser()
        if not path.is_dir() and not args.create:
            raise CBError(f"cartella inesistente: {path} (usare --create per crearla)")
        path.mkdir(parents=True, exist_ok=True)
        entry = cfg.add_project(args.name, str(path), comps)
        if args.exclude:
            entry["exclude"] = list(args.exclude)
        cfg.save()
        print(f"Progetto '{safe_name(args.name)}' -> {entry['path']}")
        return 0
    if args.pcmd == "add-global":
        entry = cfg.add_project(args.name, "", kind="global")
        if args.include:
            entry["include"] = list(args.include)
        cfg.save()
        print(f"Ambiente globale '{safe_name(args.name)}' -> {entry['path']} "
              f"(elementi: {', '.join(entry['include'])})")
        return 0
    if args.pcmd == "set":
        p = cfg.project(args.name)
        if args.auto_sync is not None:
            p["auto_sync"] = args.auto_sync == "on"
        exc = p.setdefault("exclude", [])
        for e in args.exclude_add or []:
            if e not in exc:
                exc.append(e)
        for e in args.exclude_remove or []:
            if e not in exc:
                raise CBError(f"'{e}' non e' fra le esclusioni di '{args.name}'")
            exc.remove(e)
        for c in args.component or []:
            k, _, v = c.partition("=")
            if k not in ("files", "history", "claude_json", "todos", "file_history") or \
                    v not in ("on", "off"):
                raise CBError("--component vuole NOME=on|off con NOME fra files, history, "
                              "claude_json, todos, file_history")
            p["components"][k] = v == "on"
        if args.profile:
            from . import profiles
            profiles.apply(cfg, args.name, args.profile)
        if args.path:
            np_ = Path(args.path).expanduser()
            if not np_.is_dir():
                raise CBError(f"cartella inesistente: {np_}")
            p["path"] = str(np_.resolve())
        cfg.save()
        print(f"Progetto '{args.name}': {p['path']}, sync automatico "
              f"{'attivo' if p.get('auto_sync', True) else 'spento'}, esclusioni aggiuntive: "
              f"{', '.join(exc) or 'nessuna'}")
        return 0
    if args.pcmd == "excluded":
        from .common import human_bytes
        from .config import DEFAULT_EXCLUDES
        from .local import exclusion_preview
        p = cfg.project(args.name)
        pats = list(DEFAULT_EXCLUDES) + list(p.get("exclude", [])) + list(args.try_ or [])
        res = exclusion_preview(Path(p["path"]).expanduser(), pats)
        print(f"Esclusioni di '{args.name}': predefinite {', '.join(DEFAULT_EXCLUDES)}")
        print(f"  aggiuntive: {', '.join(p.get('exclude', [])) or 'nessuna'}"
              + (f"; in prova: {', '.join(args.try_)}" if args.try_ else ""))
        print(f"File esclusi: {res['files']} ({human_bytes(res['bytes'])})"
              + (" - conteggio parziale" if res["partial"] else ""))
        for e in res["examples"]:
            print(f"  - {e}")
        return 0
    if args.pcmd == "remove":
        if cfg.data["projects"].pop(args.name, None) is None:
            raise CBError(f"progetto '{args.name}' non configurato")
        cfg.save()
        print(f"Progetto '{args.name}' rimosso dalla configurazione (nessun file cancellato).")
        return 0
    # list
    if not cfg.data["projects"]:
        print("Nessun progetto configurato.")
    for n, p in sorted(cfg.data["projects"].items()):
        c = p.get("components", {})
        on = [k for k in ("files", "history", "claude_json", "todos", "file_history")
              if c.get(k, True)]
        sk = c.get("skills") or []
        own = (p.get("ownership") or {}).get("owner") or "-"
        print(f"- {n} [{p.get('type', 'project')}]: {p['path']}  sync automatico "
              f"{'si' if p.get('auto_sync', True) else 'no'}, titolare {own}")
        print(f"    componenti: {', '.join(on)}" + (f"; skill: {sk}" if sk else ""))
    return 0


def fmt_when(ts: float) -> str:
    if not ts:
        return "-"
    import time as _t
    return _t.strftime("%Y-%m-%d %H:%M", _t.localtime(ts))


def print_catalog(entries: List[Dict[str, Any]], title: str) -> None:
    from .catalog import describe
    print(title)
    if not entries:
        print("  (nessun progetto trovato)")
    for i, e in enumerate(entries, 1):
        print(f"{i:3}. {e['name']}  —  {e['path']}")
        print(f"     ultima attivita' {fmt_when(e['last'])}; {describe(e)}")


def cmd_catalog(args: argparse.Namespace) -> int:
    from . import catalog, engine
    cfg = _cfg(args)
    sc = args.ccmd or "list"
    if sc == "roots":
        cat = cfg.data.setdefault("catalog", {}).setdefault("roots", [])
        if args.add:
            p = str(Path(args.add).expanduser().resolve())
            if not Path(p).is_dir():
                raise CBError(f"cartella inesistente: {p}")
            if p not in cat:
                cat.append(p)
            cfg.save()
        if args.remove:
            if args.remove not in cat:
                raise CBError(f"'{args.remove}' non e' fra le cartelle da esplorare")
            cat.remove(args.remove)
            cfg.save()
        print("Cartelle da esplorare (ogni sottocartella e' un progetto candidato):")
        for r in catalog.roots(cfg):
            extra = "" if r in cat else "  (progetti ricevuti, sempre inclusa)"
            print(f"  - {r}{extra}")
        return 0
    if sc == "share":
        rp, _ = engine.connect(cfg, args.peer)
        try:
            entries = rp.catalog().get("entries", [])
            e = catalog.find(entries, args.ref)
            if e is None:
                raise CBError(f"'{args.ref}' non e' nel catalogo di {args.peer} "
                              f"(vedere `cbridge catalog list --peer {args.peer}`)")
            res = rp.share(e["path"], args.name or "")
        finally:
            rp.close()
        verb = "era gia' sincronizzato" if res.get("existing") else "ora e' condiviso"
        print(f"Su {args.peer} il progetto {res['path']} {verb} come '{res['name']}'.")
        print(f"Per riceverlo: cbridge pull-project {res['name']} --peer {args.peer} --preview")
        return 0
    if sc == "add":
        entries = catalog.scan(cfg)
        e = catalog.find(entries, args.ref)
        if e is None:
            raise CBError(f"'{args.ref}' non e' nell'elenco (vedere `cbridge catalog list`)")
        if e["configured_as"]:
            print(f"{e['path']} e' gia' sincronizzato come '{e['configured_as']}'.")
            return 0
        if not e["exists"]:
            raise CBError(f"la cartella {e['path']} non esiste piu' su questo PC")
        if e.get("home"):
            raise CBError("la cartella utente non si sincronizza come progetto: "
                          "usare `cbridge project add-global` per l'ambiente di Claude Code")
        name = catalog.unique_name(cfg, args.name or e["name"])
        cfg.add_project(name, e["path"])
        cfg.save()
        print(f"Progetto '{name}' -> {e['path']} ({catalog.describe(e)})")
        return 0
    # list
    if args.peer:
        rp, _ = engine.connect(cfg, args.peer)
        try:
            res = rp.catalog()
        finally:
            rp.close()
        entries = res.get("entries", [])
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0
        print_catalog(entries, f"Progetti Claude su {args.peer}:")
        print("\nRicevere un progetto gia' sincronizzato la': cbridge pull-project "
              f"NOME --peer {args.peer} --preview")
        if res.get("remote_share"):
            print(f"Condividerne uno nuovo: cbridge catalog share --peer {args.peer} NUMERO")
        else:
            print(f"{args.peer} non accetta richieste di condivisione: per un progetto non ancora "
                  "sincronizzato, aggiungerlo la' (cbridge catalog add NUMERO).")
        return 0
    entries = catalog.scan(cfg, include_roots=not args.no_roots)
    if args.json:
        print(json.dumps(entries, ensure_ascii=False, indent=2))
        return 0
    print_catalog(entries, "Progetti Claude su questo PC:")
    print("\nAggiungerne uno: cbridge catalog add NUMERO [--name NOME]; "
          "altre cartelle da esplorare: cbridge catalog roots --add CARTELLA")
    return 0


def cmd_pause(args: argparse.Namespace) -> int:
    from . import schedule
    cfg = _cfg(args)
    on = args.func_name == "pause"
    if args.projects:
        for n in args.projects:
            cfg.project(n)["paused"] = on
    else:
        cfg.data["sync"]["paused"] = on
    cfg.save()
    print(f"Sync continuo: {schedule.describe(cfg)}.")
    print("Un sync chiesto a mano (cbridge sync, finestra) parte comunque.")
    return 0


def cmd_hours(args: argparse.Namespace) -> int:
    from . import schedule
    cfg = _cfg(args)
    if args.clear:
        cfg.data["sync"]["hours"] = []
    elif args.ranges:
        for r in args.ranges:
            schedule.parse_range(r)
        cfg.data["sync"]["hours"] = list(args.ranges)
    cfg.save()
    ok, why = schedule.allowed(cfg)
    print(f"Sync continuo: {schedule.describe(cfg)}.")
    print("Adesso: " + ("attivo" if ok else why) + ".")
    return 0


def cmd_bandwidth(args: argparse.Namespace) -> int:
    cfg = _cfg(args)
    if args.kbps is not None:
        if args.kbps < 0:
            raise CBError("il limite non puo' essere negativo (0 = nessun limite)")
        cfg.data["sync"]["bandwidth_kbps"] = args.kbps
        cfg.save()
    v = float(cfg.data["sync"].get("bandwidth_kbps", 0) or 0)
    print("Limite di banda: " + (f"{int(v)} KB/s (circa {v * 8 / 1024:.1f} Mbit/s)" if v
                                 else "nessuno"))
    return 0


def cmd_notify(args: argparse.Namespace) -> int:
    from . import notify
    cfg = _cfg(args)
    n = cfg.data.setdefault("notify", {})
    if args.state:
        n["enabled"] = args.state == "on"
    for spec in args.kind or []:
        if "=" not in spec:
            raise CBError("--kind vuole TIPO=on|off (tipi: sync, conflict, owner, error)")
        k, v = spec.split("=", 1)
        if k not in notify.KINDS or v not in ("on", "off"):
            raise CBError("--kind vuole TIPO=on|off (tipi: sync, conflict, owner, error)")
        n[k] = v == "on"
    cfg.save()
    labels = {"sync": "fine sync", "conflict": "conflitti", "owner": "presa in carico",
              "error": "errori"}
    print("Notifiche: " + ("attive" if n.get("enabled", True) else "spente") + "; " +
          ", ".join(f"{labels[k]} {'si' if n.get(k, True) else 'no'}" for k in notify.KINDS))
    if args.test:
        notify._last.clear()
        sent = notify.send(cfg, "sync", "prova", "Le notifiche di Claude Bridge funzionano.")
        print("Notifica di prova inviata." if sent else "Notifiche spente: nessun invio.")
    return 0


def cmd_inventory(args: argparse.Namespace) -> int:
    from .local import LocalProject
    cfg = _cfg(args)
    lp = LocalProject(cfg, args.project)
    man = lp.manifest()
    if args.json:
        print(json.dumps({"items": man, "skipped": lp.skipped}, indent=2, ensure_ascii=False))
        return 0
    names = {"f": "file di progetto", "h": "storia e memoria Claude Code",
             "c": "voce ~/.claude.json", "t": "todo di sessione", "fh": "file-history",
             "s": "skill utente", "x": "cartelle aggiuntive"}
    agg: Dict[str, List[int]] = {}
    for k, v in man.items():
        a = agg.setdefault(k.split("/")[0], [0, 0])
        a[0] += 1
        a[1] += int(v["s"])
    print(f"Inventario di '{args.project}' su {cfg.machine}")
    print(f"  cartella        : {lp.root}")
    if lp.kind == "project":
        print(f"  storia          : {lp.history_dir}"
              f"{'' if lp.history_dir.is_dir() else '  (assente)'}")
        print(f"  sessioni        : {len(lp.session_ids())}")
    for sp in ("f", "h", "c", "t", "fh", "s", "x"):
        if sp in agg:
            print(f"  {names[sp]:<30} {agg[sp][0]:>6} elementi  {human_bytes(agg[sp][1]):>10}")
    print(f"  totale: {len(man)} elementi, {human_bytes(sum(int(v['s']) for v in man.values()))}")
    for s in lp.skipped[:100]:
        print(f"  [escluso] {s}")
    return 0


def cmd_conflicts(args: argparse.Namespace) -> int:
    from . import recovery
    from .local import LocalProject
    cfg = _cfg(args)
    total = 0
    names = [args.project] if args.project else sorted(cfg.data["projects"])
    for name in names:
        found = recovery.list_conflicts(LocalProject(cfg, name))
        total += len(found)
        if found:
            print(f"Copie di conflitto in '{name}' ({len(found)}):")
        for i, c in enumerate(found, 1):
            print(f"{i:3}. {c['original']}  <-  copia di {c['machine']} del {c['when']}")
            print(f"     {c['path']}")
            if args.diff == i and args.project:
                d = recovery.diff(LocalProject(cfg, name), c["key"])
                if d["same"]:
                    print("     (contenuto identico all'originale)")
                elif d["text"]:
                    for ln in d["lines"]:
                        print("     " + ln)
                    if d.get("truncated"):
                        print("     ... (confronto troncato: aprire i due file)")
                else:
                    print(f"     (file non di testo: originale {d['original_size']} byte, "
                          f"copia {d['copy_size']} byte)")
    if not total:
        print("Nessuna copia di conflitto.")
        return 0
    print("Confronto: cbridge conflicts PROGETTO --diff NUMERO. Scelta: cbridge resolve "
          "PROGETTO NUMERO --keep original|copy|both. La scelta arriva all'altro PC con il "
          "sync successivo.")
    return 0


def cmd_resolve(args: argparse.Namespace) -> int:
    from . import recovery
    from .local import LocalProject
    cfg = _cfg(args)
    found = recovery.list_conflicts(LocalProject(cfg, args.project))
    ref = args.ref
    c = found[int(ref) - 1] if ref.isdigit() and 0 < int(ref) <= len(found) else \
        next((x for x in found if ref in (x["key"], x["path"])), None)
    if c is None:
        raise CBError(f"copia di conflitto '{ref}' non trovata (vedere `cbridge conflicts "
                      f"{args.project}`)")
    print(recovery.resolve(cfg, args.project, c["key"], args.keep))
    return 0


def cmd_versions(args: argparse.Namespace) -> int:
    from . import recovery
    cfg = _cfg(args)
    cfg.project(args.project)
    items = recovery.list_history(cfg, args.project, args.file or "")
    if not items:
        print("Nessuna versione precedente e nessun file nel cestino"
              + (f" per '{args.file}'." if args.file else "."))
        return 0
    print(f"Versioni precedenti e cestino di '{args.project}' (piu' recenti per prime):")
    for i, e in enumerate(items[:args.limit], 1):
        print(f"{i:4}. [{e['kind']}] {e['when']}  {e['key']}  ({human_bytes(e['size'])})")
    if len(items) > args.limit:
        print(f"     ... altre {len(items) - args.limit} voci (usare --file o --limit)")
    print("Ripristino: cbridge restore PROGETTO NUMERO [--to FILE] (stessi filtri)")
    return 0


def cmd_restore(args: argparse.Namespace) -> int:
    from . import recovery
    cfg = _cfg(args)
    items = recovery.list_history(cfg, args.project, args.file or "")
    if not (args.number.isdigit() and 0 < int(args.number) <= len(items)):
        raise CBError(f"voce {args.number} inesistente (vedere `cbridge versions "
                      f"{args.project}`" + (f" --file {args.file}" if args.file else "") + ")")
    print(recovery.restore(cfg, args.project, items[int(args.number) - 1], args.to))
    return 0


def cmd_sync(args: argparse.Namespace) -> int:
    from .engine import preview_sync, sync_peer
    cfg = _cfg(args)
    peer = _default_peer(cfg, args.peer)
    if args.preview or args.ask:
        prev = preview_sync(cfg, peer, args.project or None,
                            allow_mass_delete=args.allow_mass_delete)
        if args.json and args.preview:
            print(json.dumps([r.to_dict() for r in prev], indent=2, ensure_ascii=False))
            return 0
        _print_preview(prev)
        if args.preview:
            return 0
        if not any(r.actions for r in prev):
            print("Niente da fare.")
            return 0
        if not args.yes and not _confirm("Procedere con il sync?"):
            print("Annullato: nessuna modifica.")
            return 0
    bar = TextMeter(not args.no_progress and not args.json and not args.dry_run)
    reports = sync_peer(cfg, peer, args.project or None, dry_run=args.dry_run,
                        allow_mass_delete=args.allow_mass_delete,
                        progress=(lambda m: print(f"  … {m}", flush=True)) if args.verbose
                        else None, meter=bar)
    bar.close()
    if args.json:
        print(json.dumps([r.to_dict() for r in reports], indent=2, ensure_ascii=False))
    else:
        if not reports:
            print(f"Nessun progetto in comune con '{peer}'. Usare push-project o pull-project.")
        for r in reports:
            _print_report(r, verbose=args.verbose or args.dry_run)
    return 1 if any(r.errors for r in reports) else 0


def _preview_gate(args: argparse.Namespace, reps: List[Any], what: str) -> bool:
    """Mostra un'unica anteprima per tutti i progetti; True se si deve procedere."""
    if args.json:
        out = [r.to_dict() for r in reps]
        print(json.dumps(out[0] if len(out) == 1 else out, indent=2, ensure_ascii=False))
    else:
        _print_preview(reps)
    if args.preview:
        return False
    if args.yes or _confirm(f"Procedere con {what}?"):
        return True
    print("Annullato: nessuna modifica.")
    return False


def cmd_push_project(args: argparse.Namespace) -> int:
    from .engine import preview_push, push_project
    cfg = _cfg(args)
    peer = _default_peer(cfg, args.to)
    names = list(dict.fromkeys(args.project))
    if args.dirname and len(names) > 1:
        raise CBError("--dirname vale per un solo progetto")
    for n in names:
        cfg.project(n)  # errore chiaro prima di iniziare, se un nome e' sbagliato
    what = "l'invio" if len(names) == 1 else f"l'invio di {len(names)} progetti"
    if (args.preview or args.ask) and not _preview_gate(
            args, [preview_push(cfg, peer, n) for n in names], what):
        return 0
    rc = 0
    for n in names:
        bar = TextMeter(not args.no_progress)
        try:
            rep = push_project(cfg, peer, n, args.dirname or "", keep_sync=not args.once,
                               reserve=not args.no_reserve, meter=bar)
        except CBError as exc:
            bar.close()
            if len(names) == 1:
                raise
            print(f"[errore] {n}: {exc}", file=sys.stderr)
            rc = 1
            continue
        bar.close()
        _print_report(rep, args.verbose)
        print(f"Sul peer: {rep.dest_path}. " + ("Trasferimento una tantum: nessun sync "
                                                 "automatico." if args.once else "Sync attivo."))
        rc = rc or (1 if rep.errors else 0)
    return rc


def cmd_pull_project(args: argparse.Namespace) -> int:
    from .engine import preview_pull, pull_project
    cfg = _cfg(args)
    peer = _default_peer(cfg, args.peer)
    names = list(dict.fromkeys(args.project))
    if args.path and len(names) > 1:
        raise CBError("--path vale per un solo progetto: con piu' progetti ognuno va nella "
                      "cartella dei progetti ricevuti")
    paths = {n: (args.path or str(cfg.projects_root / n)) for n in names}
    what = "la ricezione" if len(names) == 1 else f"la ricezione di {len(names)} progetti"
    if (args.preview or args.ask) and not _preview_gate(
            args, [preview_pull(cfg, peer, n, paths[n]) for n in names], what):
        return 0
    rc = 0
    for n in names:
        bar = TextMeter(not args.no_progress)
        try:
            rep = pull_project(cfg, peer, n, paths[n], keep_sync=not args.once,
                               reserve=not args.no_reserve, meter=bar)
        except CBError as exc:
            bar.close()
            if len(names) == 1:
                raise
            print(f"[errore] {n}: {exc}", file=sys.stderr)
            rc = 1
            continue
        bar.close()
        _print_report(rep, args.verbose)
        print(f"Progetto disponibile in {cfg.data['projects'][n]['path']}. "
              f"Per ricostruire le librerie: cbridge deps restore {n} --apply")
        rc = rc or (1 if rep.errors else 0)
    return rc


def cmd_own(args: argparse.Namespace) -> int:
    from . import ownership
    from .engine import set_reservation, take_ownership
    cfg = _cfg(args)
    if args.ocmd == "status":
        for n in ([args.project] if args.project else sorted(cfg.data["projects"])):
            o = ownership.get(cfg, n)
            print(f"- {n}: {ownership.describe(cfg, n)} (epoca {o['epoch']})")
        return 0
    peer = _default_peer(cfg, args.peer)
    if args.ocmd == "take":
        print(take_ownership(cfg, peer, args.project, force=args.force))
    elif args.ocmd == "enable":
        print(set_reservation(cfg, peer, args.project, True))
    elif args.ocmd == "disable":
        print(set_reservation(cfg, peer, args.project, False))
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    from . import tools
    cfg = _cfg(args)
    peer = _default_peer(cfg, args.peer)
    names = args.project or sorted(cfg.data["projects"])
    if not names:
        raise CBError("nessun progetto configurato")
    rc = 0
    for n in names:
        print(f"Verifica completa di '{n}' con {peer}: rilettura di tutti i file sui due PC…",
              flush=True)
        res = tools.verify(cfg, peer, n)
        if args.json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            for line in tools.verify_lines(res)[1:]:
                print(f"  {line}")
            print(f"  Rapporto: {res['report']}")
        rc = rc or (0 if res["ok"] else 1)
    return rc


def cmd_export(args: argparse.Namespace) -> int:
    from . import tools
    from .common import human_bytes
    cfg = _cfg(args)
    res = tools.export_project(cfg, args.project, args.out)
    print(f"Esportato '{args.project}': {res['items']} elementi, {human_bytes(res['bytes'])} "
          f"(archivio {human_bytes(res['size'])})")
    print(f"  {res['path']}")
    if res["skipped"]:
        print(f"  Esclusi (troppo grandi o illeggibili): {len(res['skipped'])}")
    print("Sull'altro PC: cbridge import ARCHIVIO --path CARTELLA")
    return 0


def cmd_import(args: argparse.Namespace) -> int:
    from . import tools
    cfg = _cfg(args)
    meta = tools.read_export(args.archive)
    name = args.name or meta["project"]
    dest = args.path or str(cfg.projects_root / name)
    if args.info:
        print(f"Archivio di '{meta['project']}' esportato da {meta.get('machine')} il "
              f"{meta.get('time')} (Claude Bridge {meta.get('version')}): "
              f"{len(meta['items'])} elementi")
        return 0
    res = tools.import_project(cfg, args.archive, dest, args.name)
    print(f"Importato '{res['project']}' in {res['path']}: {res['written']} file scritti, "
          "impronte verificate.")
    if res["conflicts"]:
        print(f"  {res['conflicts']} file esistenti erano diversi: le versioni dell'archivio "
              "sono state salvate come copie di conflitto (`cbridge conflicts`).")
    return 0


def cmd_open(args: argparse.Namespace) -> int:
    from . import tools
    cfg = _cfg(args)
    path = Path(cfg.project(args.project)["path"]).expanduser()
    if args.claude:
        print(tools.open_claude(path))
    else:
        tools.open_folder(path)
        print(f"Aperta la cartella {path}")
    return 0


def cmd_env(args: argparse.Namespace) -> int:
    """Verifica degli ambienti dei due PC e allineamento della configurazione."""
    from . import engine, envcheck
    cfg = _cfg(args)
    sc = args.ecmd or "check"
    if sc == "show":
        prof = envcheck.profile(cfg)
        if args.json:
            print(json.dumps(prof, ensure_ascii=False, indent=2))
            return 0
        print(f"Ambiente di {cfg.machine}")
        print(f"  sistema: {prof['system']['os']} ({prof['system']['arch']}), "
              f"Python {prof['system']['python']}, Claude Bridge {prof['bridge_version']}")
        print("  strumenti: " + ", ".join(f"{k} {v}" for k, v in prof["tools"].items() if v)
              + ("; mancano: " + ", ".join(k for k, v in prof["tools"].items() if not v)
                 if any(not v for v in prof["tools"].values()) else ""))
        pl = prof["plugins"]
        print(f"  plugin: {sum(1 for v in pl['enabled'].values() if v)} attivi, "
              f"{len(pl['installed'])} installati, marketplace: "
              + (", ".join(pl["marketplaces"]) or "nessuno"))
        print("  server MCP dell'utente: " + (", ".join(prof["mcp_user"]) or "nessuno"))
        d = prof["desktop"]
        print("  Claude Desktop: " + ("non configurato" if d is None else
                                      "server MCP " + (", ".join(d["mcp"]) or "nessuno")))
        print(f"  skill: {len(prof['skills'])}, comandi: {len(prof['commands'])}, "
              f"agenti: {len(prof['agents'])}, impostazioni: {len(prof['settings'])}")
        for n, req in prof["projects"].items():
            if req and (req.get("tools") or req.get("plugins")):
                print(f"  progetto {n}: richiede " + ", ".join(
                    list(req.get("tools", {})) + [f"plugin {x}" for x in req.get("plugins", [])]))
        return 0
    if sc == "secrets":
        rows = envcheck.secret_preview(cfg)
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
            return 0
        if not rows:
            print("Nessun valore riconosciuto come segreto nei server MCP di questo PC.")
        for r in rows:
            print("  " + "  ".join(f"{k}: {v}" for k, v in r.items()))
        print("Questi valori non vengono mai trasmessi al PC abbinato salvo "
              "server.share_secrets; i server in server.never_share_mcp non vengono "
              "trasmessi affatto.")
        return 0
    peer = _default_peer(cfg, args.peer)
    rp, _ = engine.connect(cfg, peer)
    try:
        if sc == "check":
            remote = rp.env()
            rows = envcheck.compare(envcheck.profile(cfg), remote,
                                    projects=args.project or None)
            if args.json:
                print(json.dumps({"here": cfg.machine, "peer": peer, "rows": rows,
                                  "summary": envcheck.summary(rows)},
                                 ensure_ascii=False, indent=2))
            else:
                for ln in envcheck.lines(rows, cfg.machine, peer, show_equal=args.all):
                    print(ln)
            bad = {envcheck.DIFF, envcheck.MISS_HERE, envcheck.MISS_THERE, envcheck.WARN}
            return 1 if any(r["esito"] in bad for r in rows) else 0
        # apply
        only = [x.strip() for x in (args.only or "").split(",") if x.strip()] or None
        for x in only or []:
            if x not in envcheck.SECTIONS:
                raise CBError(f"sezione sconosciuta '{x}': valori ammessi "
                              + ", ".join(envcheck.SECTIONS))
        remote = rp.env_config()
    finally:
        rp.close()
    prefer = args.prefer == "partner"
    plan = envcheck.plan_apply(cfg, remote, only=only, prefer_partner=prefer)
    print(f"Allineamento della configurazione da {peer} a questo PC "
          f"({'vince il partner' if prefer else 'vince questo PC'}; nulla viene tolto):")
    changes = 0
    for e in plan:
        name = envcheck.SECTION_NAMES[e["section"]]
        if e.get("note"):
            print(f"  {name}: {e['note']}")
            continue
        changes += len(e["added"]) + len(e["replaced"])
        label = name if e["key"] in ("*", "mcpServers") else f"{name} ({e['key']})"
        print(f"  {label}: da aggiungere {len(e['added'])}, da sostituire {len(e['replaced'])}"
              + (f", diversi ma tenuti come sono qui {len(e['kept'])}" if e["kept"] else ""))
        for k in e["added"][:30]:
            print(f"      + {k}")
        for k in e["replaced"][:30]:
            print(f"      ~ {k}")
        for k in e["kept"][:30]:
            print(f"      = {k} (tenuto; --prefer partner per prendere quello del partner)")
        if e.get("complete"):
            print("      chiavi o token da completare a mano: " + ", ".join(e["complete"]))
    if not remote.get("secrets"):
        print("  Nota: le chiavi e i token dei server MCP non viaggiano (opzione "
              "server.share_secrets spenta sul partner); dove questo PC non li ha restano vuoti.")
    if args.preview:
        return 0
    if changes == 0 and not args.install:
        print("Nessuna differenza da portare su questo PC.")
        return 0
    if not args.yes and not _confirm("Applicare su questo PC?"):
        print("Annullato.")
        return 1
    for ln in envcheck.apply(cfg, remote, only=only, prefer_partner=prefer,
                             install=args.install):
        print("  " + ln)
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    from . import doctor
    cfg = _cfg(args)
    checks = doctor.run(cfg, skip=tuple(args.skip or ()))
    if args.json:
        print(json.dumps(checks, indent=2, ensure_ascii=False))
    else:
        for line in doctor.lines(checks):
            print(line)
    return 1 if any(c["esito"] == doctor.ERR for c in checks) else 0


def cmd_update(args: argparse.Namespace) -> int:
    from . import update
    cfg = _cfg(args)
    if args.pending or args.install_pending or args.discard_pending:
        items = update.pending(cfg)
        if args.discard_pending:
            update.clear_pending(cfg)
            print("Aggiornamenti ricevuti eliminati.")
            return 0
        if not items:
            print("Nessun aggiornamento ricevuto.")
            return 0
        print("Aggiornamenti ricevuti: " + update.describe_pending(items))
        if args.pending:
            return 0
        if not args.yes and not _confirm("Installarli ora?"):
            print("Annullato.")
            return 0
        for m in update.install_pending(cfg):
            print(m)
        return 0
    if not args.files:
        raise CBError("indicare i file dell'aggiornamento (ClaudeBridge.exe, cbridge.exe o "
                      "ClaudeBridge-<versione>-setup.py), oppure --pending")
    items = update.check_files([Path(f).expanduser() for f in args.files],
                               Path(args.sums).expanduser() if args.sums else None)
    for i in items:
        state = "verificato con " + Path(args.sums).name if i["verified"] else "NON verificato"
        print(f"- {i['name']}: SHA-256 {i['sha']} ({state})")
    if not args.sums and not args.yes:
        print("Senza SHA256SUMS.txt l'impronta va confrontata a mano con quella pubblicata.")
        if not _confirm("Le impronte corrispondono?"):
            print("Annullato.")
            return 0
    if args.send:
        for m in update.send(cfg, args.send, items):
            print(m)
        if not args.also_here:
            return 0
    for m in update.install(items, Path(args.target).expanduser() if args.target else None):
        print(m)
    return 0


def print_merge_plan(plan: Any, verbose: bool) -> None:
    for line in plan.summary():
        print(line)
    show = plan.actions if verbose else [a for a in plan.actions if a["action"] != "UGUALE"]
    for a in show[:400]:
        extra = f" -> {a['copy']}" if a.get("copy") else ""
        print(f"  {a['action']:<14} {a['key']}  {a['detail']}{extra}")
    if len(show) > 400:
        print(f"  ... altre {len(show) - 400} voci (rapporto completo con --json)")
    for e in plan.errors:
        print(f"  [errore] {e}")


def cmd_merge(args: argparse.Namespace) -> int:
    from . import merge as mg
    cfg = _cfg(args)
    spaces = [x.strip() for x in args.only.split(",")] if args.only else None
    kw = dict(peer=args.peer, into=args.into, into_path=args.path, prefer=args.prefer,
              code=args.code, similar=not args.no_similar,
              keep_duplicates=args.keep_duplicates, spaces=spaces)
    plan = mg.merge(cfg, args.source, args.target, dry_run=True, **kw)
    if args.json and args.preview:
        print(json.dumps(plan.to_dict(), indent=2, ensure_ascii=False))
        return 0
    print_merge_plan(plan, args.verbose)
    if args.preview:
        return 0
    if not plan.changes() and not args.into:
        print("Niente da unire: la destinazione contiene gia' tutto.")
        return 0
    if not args.yes and not _confirm("Procedere con l'unione?"):
        print("Annullato: nessuna modifica.")
        return 0
    bar = TextMeter(not args.no_progress)

    def prog(n: int, tot: int, key: str) -> None:
        bar({"project": args.into or args.target, "phase": "unione", "key": key,
             "done_ops": n, "total_ops": tot, "done_bytes": 0, "total_bytes": 0})
    plan = mg.merge(cfg, args.source, args.target, progress=prog, **kw)
    bar.close()
    if args.json:
        print(json.dumps(plan.to_dict(), indent=2, ensure_ascii=False))
    else:
        c = plan.counts()
        print("Unione completata: " + ", ".join(f"{k} {v}" for k, v in c.items()))
        print(f"Rapporto: {plan.report_path}")
        if c.get("COPIA") or c.get("SOSTITUZIONE"):
            print("Le copie .merge-* si risolvono come i conflitti: cbridge conflicts PROGETTO")
    return 1 if plan.errors else 0


def cmd_serve(args: argparse.Namespace) -> int:
    from .server import serve_forever
    cfg = _cfg(args)
    _ensure_tls(cfg)
    serve_forever(cfg.home, args.bind, args.port)
    return 0


def cmd_watch(args: argparse.Namespace) -> int:
    from .engine import watch
    cfg = _cfg(args)
    peer = _default_peer(cfg, args.peer)
    log(f"sync continuo verso '{peer}' ogni "
        f"{args.interval or cfg.data['sync']['interval_seconds']} s (Ctrl+C per fermare)")
    try:
        watch(lambda: Config.load(cfg.home), peer, args.interval, args.project or None)
    except KeyboardInterrupt:
        log("sync continuo fermato")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    """Server + sync continuo nello stesso processo (modalita' consigliata)."""
    from .engine import watch
    from .server import make_server
    cfg = _cfg(args)
    _ensure_tls(cfg)
    httpd = make_server(cfg.home)
    t = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.5}, daemon=True)
    t.start()
    host, port = httpd.server_address[:2]
    log(f"Claude Bridge {__version__} '{cfg.machine}' in ascolto su {host}:{port}")
    peer = args.peer or cfg.data["sync"].get("drive_peer") or ""
    try:
        if peer and not args.serve_only:
            log(f"sync continuo verso '{peer}'")
            watch(lambda: Config.load(cfg.home), peer, args.interval)
        else:
            log("solo server: il sync e' guidato dall'altro PC")
            t.join()
    except KeyboardInterrupt:
        log("arresto richiesto")
    finally:
        httpd.shutdown()
        httpd.server_close()
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    from .engine import load_base
    cfg = _cfg(args)
    print(f"Claude Bridge {__version__} — macchina '{cfg.machine}' — dati in {cfg.home}")
    srv = cfg.data["server"]
    fp = _fingerprint(cfg)
    print(f"Server: {srv['bind']}:{srv['port']} {'TLS' if fp else 'SENZA TLS'}"
          + (f", impronta {fp[:16]}…" if fp else ""))
    print(f"Claude Code: {cfg.claude_dir}  |  ~/.claude.json: {cfg.claude_json}")
    print(f"Sync continuo verso: {cfg.data['sync'].get('drive_peer') or '(nessuno: solo server)'}"
          f", ogni {cfg.data['sync']['interval_seconds']} s")
    print("Peer:")
    for n, p in sorted(cfg.data["peers"].items()):
        print(f"  - {n}: {p.get('url') or '(solo client)'}")
    print("Progetti:")
    for n, p in sorted(cfg.data["projects"].items()):
        print(f"  - {n}: {p['path']}")
        h = locks.holder(cfg, n)
        if h:
            print(f"      in sync ora: {h}")
        for peer in sorted(cfg.data["peers"]):
            st = load_base(cfg, peer, n)
            if st.get("last_sync"):
                print(f"      ultimo sync con {peer}: {st['last_sync']} "
                      f"({len(st.get('base', {}))} elementi allineati)")
    return 0


def cmd_deps(args: argparse.Namespace) -> int:
    from .deps import restore, snapshot
    cfg = _cfg(args)
    root = Path(cfg.project(args.project)["path"])
    if args.dcmd == "snapshot":
        res = snapshot(root)
        print(json.dumps(res["info"], indent=2, ensure_ascii=False))
        for w in res["written"]:
            print(f"scritto: {w}")
        if not res["written"]:
            print("Nessuna variazione: istantanea gia' aggiornata.")
        return 0
    return restore(root, args.apply)


def cmd_service(args: argparse.Namespace) -> int:
    from . import service
    if args.scmd == "install":
        return service.install(args.peer, getattr(args, "home", None))
    if args.scmd == "uninstall":
        return service.uninstall()
    return service.status()


def cmd_tls(args: argparse.Namespace) -> int:
    cfg = _cfg(args)
    fp = _ensure_tls(cfg, args.openssl, force=args.regenerate)
    print(f"Impronta TLS di '{cfg.machine}': {fp or '(TLS disattivato)'}")
    if args.regenerate:
        print("Certificato rigenerato: ripetere l'abbinamento sugli altri PC "
              "(cbridge pair-code / cbridge pair).")
    return 0


def cmd_comandi(args: argparse.Namespace) -> int:
    from . import slashcmds
    cfg = Config.load(_home(args), must_exist=False)
    home = getattr(args, "home", None)
    if args.ccmd == "install":
        for p in slashcmds.install(cfg.claude_dir, home):
            print(f"scritto {p}")
        print("In Claude Code digitare /cb-menu (oppure /cb-stato, /cb-sync, /cb-prendi, "
              "/cb-invia, /cb-ricevi, /cb-consegna, /cb-simula, /cb-ripristina, "
              "/cb-finestra).")
    elif args.ccmd == "uninstall":
        gone = slashcmds.uninstall(cfg.claude_dir)
        print(f"rimossi {len(gone)} comandi" if gone else "nessun comando da rimuovere")
    else:
        print(slashcmds.render("cb-menu", slashcmds.launcher_cmd(home)))
    return 0


def cmd_gui(args: argparse.Namespace) -> int:
    from .gui import main as gui_main
    return gui_main(_home(args))


# ---------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="cbridge",
        description="Claude Bridge: trasferimento e sync bidirezionale di progetti Claude fra PC.")
    ap.add_argument("--home", help="cartella dati (predefinita ~/.claude-bridge o $CBRIDGE_HOME)")
    ap.add_argument("--verbose-log", action="store_true", help="log di debug su stderr")
    ap.add_argument("--version", action="version", version=f"cbridge {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="COMANDO")

    p = sub.add_parser("init", help="inizializza questo PC (segreto, certificato TLS)")
    p.add_argument("--machine", help="nome univoco del PC")
    p.add_argument("--port", type=int, help=f"porta del server (predefinita {DEFAULT_PORT})")
    p.add_argument("--bind", help="indirizzo di ascolto (predefinito 0.0.0.0)")
    p.add_argument("--advertise-host", help="host/IP da comunicare all'altro PC")
    p.add_argument("--projects-root", help="dove creare i progetti ricevuti")
    p.add_argument("--no-tls", action="store_true", help="disattiva TLS (sconsigliato)")
    p.add_argument("--openssl", action="store_true", help="genera il certificato con openssl")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("pair-code", help="stampa il codice di abbinamento di questo PC")
    p.add_argument("--url", help="URL da annunciare (predefinito: IP LAN e porta)")
    p.set_defaults(func=cmd_pair_code)

    p = sub.add_parser("pair", help="abbina questo PC a un altro con il suo codice")
    p.add_argument("code")
    p.add_argument("--name", help="nome locale del peer (predefinito: nome del PC remoto)")
    p.add_argument("--machine", help="nome di questo PC (se non ancora inizializzato)")
    p.add_argument("--client-only", action="store_true",
                   help="non annunciare questo PC come server")
    p.add_argument("--drive", action="store_true", help="usa questo peer per il sync continuo")
    p.add_argument("--force", action="store_true", help="adotta il nuovo segreto")
    p.set_defaults(func=cmd_pair)

    p = sub.add_parser("pin", help="apre una finestra di abbinamento con PIN (questo PC)")
    p.add_argument("--minutes", type=float, default=10)
    p.add_argument("--new", action="store_true", help="genera un nuovo PIN")
    p.add_argument("--close", action="store_true", help="chiude la finestra di abbinamento")
    p.set_defaults(func=cmd_pin)

    p = sub.add_parser("connect", help="abbina questo PC a un altro tramite IP e PIN")
    p.add_argument("address", help="IP o nome dell'altro PC, con :porta facoltativa")
    p.add_argument("--pin", required=True)
    p.add_argument("--name", help="nome locale del peer")
    p.add_argument("--machine", help="nome di questo PC (se non ancora inizializzato)")
    p.add_argument("--client-only", action="store_true")
    p.set_defaults(func=cmd_connect)

    p = sub.add_parser("discover", help="cerca i PC con Claude Bridge (rete locale e Tailscale)")
    p.add_argument("--port", type=int)
    p.add_argument("--timeout", type=float, default=2.0)
    p.add_argument("--no-tailscale", action="store_true", help="solo rete locale")
    p.add_argument("--update", action="store_true",
                   help="aggiorna l'indirizzo dei partner gia' abbinati ritrovati")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_discover)

    p = sub.add_parser("peers", help="elenca e verifica i peer, ne cambia l'indirizzo o li rimuove")
    p.add_argument("--remove", metavar="PEER")
    p.add_argument("--set-address", nargs=2, metavar=("PEER", "IP[:PORTA]"))
    p.add_argument("--check", action="store_true",
                   help="verifica chi e' in linea (e ritrova chi ha cambiato indirizzo)")
    p.add_argument("--locate", metavar="PEER",
                   help="cerca in rete un partner che ha cambiato indirizzo")
    p.add_argument("--timeout", type=float, default=2.0)
    p.set_defaults(func=cmd_peers)

    p = sub.add_parser("project", help="gestisce i progetti sincronizzati")
    ps = p.add_subparsers(dest="pcmd", required=True)
    pa = ps.add_parser("add", help="aggiunge un progetto")
    pa.add_argument("name", help="nome logico, uguale su tutti i PC")
    pa.add_argument("path", help="cartella del progetto su questo PC")
    pa.add_argument("--skills", help="skill utente da includere: nomi separati da virgola o 'all'")
    pa.add_argument("--no-history", action="store_true", help="escludi storia e memoria")
    pa.add_argument("--no-claude-json", action="store_true", help="escludi voce di ~/.claude.json")
    pa.add_argument("--no-todos", action="store_true")
    pa.add_argument("--no-file-history", action="store_true")
    pa.add_argument("--extra", action="append", metavar="NOME=PERCORSO",
                    help="cartella aggiuntiva da sincronizzare (ripetibile)")
    pa.add_argument("--exclude", action="append", metavar="MODELLO",
                    help="esclusione aggiuntiva, es. 'output/' o '*.bak' (ripetibile)")
    pa.add_argument("--create", action="store_true", help="crea la cartella se assente")
    pg = ps.add_parser("add-global", help="sincronizza l'ambiente globale di Claude Code")
    pg.add_argument("name", nargs="?", default="_global")
    pg.add_argument("--include", action="append", metavar="ELEMENTO",
                    help="elementi di ~/.claude da includere (predefiniti: CLAUDE.md, agents/, "
                         "commands/, output-styles/, settings.json, keybindings.json)")
    pset = ps.add_parser("set", help="modifica un progetto")
    pset.add_argument("name")
    pset.add_argument("--auto-sync", choices=["on", "off"])
    pset.add_argument("--exclude-add", action="append", metavar="MODELLO",
                      help="aggiunge un'esclusione, es. 'output/' o '*.bak' (ripetibile)")
    pset.add_argument("--exclude-remove", action="append", metavar="MODELLO",
                      help="toglie un'esclusione aggiuntiva (ripetibile)")
    pset.add_argument("--path", help="nuova cartella del progetto su questo PC")
    pset.add_argument("--component", action="append", metavar="NOME=on|off",
                      help="attiva o spegne un componente (files, history, claude_json, "
                           "todos, file_history)")
    pset.add_argument("--profile", choices=["tutto", "solo-codice", "solo-conversazioni",
                                            "leggero"],
                      help="applica un profilo di sync (dalla 4.0)")
    pex = ps.add_parser("excluded", help="mostra quanti file e MB sono esclusi dal sync")
    pex.add_argument("name")
    pex.add_argument("--try", dest="try_", action="append", metavar="MODELLO",
                     help="prova un'esclusione senza salvarla (ripetibile)")
    pr = ps.add_parser("remove", help="rimuove un progetto dalla configurazione")
    pr.add_argument("name")
    ps.add_parser("list", help="elenca i progetti")
    p.set_defaults(func=cmd_project)

    for nm, hp in (("pause", "mette in pausa il sync continuo (tutto o i progetti indicati)"),
                   ("resume", "riprende il sync continuo (tutto o i progetti indicati)")):
        p = sub.add_parser(nm, help=hp)
        p.add_argument("projects", nargs="*", metavar="PROGETTO")
        p.set_defaults(func=cmd_pause, func_name=nm)
    p = sub.add_parser("hours", help="fasce orarie del sync continuo, es. 08:00-19:00")
    p.add_argument("ranges", nargs="*", metavar="HH:MM-HH:MM")
    p.add_argument("--clear", action="store_true", help="sync continuo a qualunque ora")
    p.set_defaults(func=cmd_hours)
    p = sub.add_parser("bandwidth", help="limite di banda dei trasferimenti in KB/s (0 = nessuno)")
    p.add_argument("kbps", nargs="?", type=float)
    p.set_defaults(func=cmd_bandwidth)
    p = sub.add_parser("notify", help="notifiche di Windows: attivazione e prova")
    p.add_argument("state", nargs="?", choices=["on", "off"])
    p.add_argument("--kind", action="append", metavar="TIPO=on|off",
                   help="sync, conflict, owner, error")
    p.add_argument("--test", action="store_true", help="invia una notifica di prova")
    p.set_defaults(func=cmd_notify)

    p = sub.add_parser("catalog", help="sfoglia i progetti Claude presenti (qui o sull'altro PC)")
    cs_ = p.add_subparsers(dest="ccmd")
    cl_ = cs_.add_parser("list", help="elenca i progetti trovati")
    cl_.add_argument("--peer", help="elenca i progetti del PC abbinato indicato")
    cl_.add_argument("--json", action="store_true")
    cl_.add_argument("--no-roots", action="store_true",
                     help="solo progetti noti a Claude Code, senza le cartelle da esplorare")
    ca_ = cs_.add_parser("add", help="sincronizza un progetto dell'elenco")
    ca_.add_argument("ref", help="numero nell'elenco o percorso")
    ca_.add_argument("--name", help="nome logico (predefinito: nome della cartella)")
    cr_ = cs_.add_parser("roots", help="cartelle da esplorare in cerca di progetti")
    cr_.add_argument("--add", metavar="CARTELLA")
    cr_.add_argument("--remove", metavar="CARTELLA")
    csh = cs_.add_parser("share", help="chiede al PC abbinato di condividere un suo progetto")
    csh.add_argument("ref", help="numero nell'elenco del peer o percorso sul peer")
    csh.add_argument("--peer", required=True)
    csh.add_argument("--name", help="nome logico (predefinito: nome della cartella)")
    p.set_defaults(func=cmd_catalog, ccmd=None, peer=None, json=False, no_roots=False)

    p = sub.add_parser("inventory", help="mostra cosa verrebbe sincronizzato")
    p.add_argument("project")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_inventory)

    p = sub.add_parser("conflicts", help="elenca le copie di conflitto (tutti i progetti)")
    p.add_argument("project", nargs="?")
    p.add_argument("--diff", type=int, metavar="NUMERO",
                   help="mostra le differenze fra originale e copia (con PROGETTO)")
    p.set_defaults(func=cmd_conflicts)
    p = sub.add_parser("resolve", help="risolve una copia di conflitto")
    p.add_argument("project")
    p.add_argument("ref", help="numero (da `cbridge conflicts PROGETTO`) o chiave della copia")
    p.add_argument("--keep", required=True, choices=["original", "copy", "both"],
                   help="original: tieni l'originale; copy: la copia sostituisce l'originale; "
                        "both: tieni entrambi")
    p.set_defaults(func=cmd_resolve)
    p = sub.add_parser("versions", help="versioni precedenti e cestino di un progetto")
    p.add_argument("project")
    p.add_argument("--file", help="solo i file il cui nome contiene questo testo")
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(func=cmd_versions)
    p = sub.add_parser("restore", help="ripristina una versione precedente o un file cancellato")
    p.add_argument("project")
    p.add_argument("number", help="numero da `cbridge versions PROGETTO` (stessi filtri)")
    p.add_argument("--file", help="stesso filtro usato con `cbridge versions`")
    p.add_argument("--to", help="ripristina in questo file invece che al posto originale")
    p.set_defaults(func=cmd_restore)

    p = sub.add_parser("sync", help="sincronizza ora con un peer")
    p.add_argument("--peer")
    p.add_argument("--project", action="append", help="limita a un progetto (ripetibile)")
    p.add_argument("--dry-run", action="store_true", help="mostra il piano senza modificare nulla")
    p.add_argument("--preview", action="store_true",
                   help="anteprima: cosa arriva, cosa parte, conflitti, byte (non modifica nulla)")
    p.add_argument("--ask", action="store_true", help="mostra l'anteprima e chiede conferma")
    p.add_argument("--yes", action="store_true", help="con --ask: procede senza chiedere")
    p.add_argument("--no-progress", action="store_true", help="senza barra di avanzamento")
    p.add_argument("--allow-mass-delete", action="store_true",
                   help="consente di propagare molte cancellazioni in un solo sync")
    p.add_argument("--json", action="store_true")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(func=cmd_sync)

    p = sub.add_parser("push-project", help="trasferisce uno o piu' progetti locali su un peer")
    p.add_argument("project", nargs="+")
    p.add_argument("--to", help="peer di destinazione")
    p.add_argument("--dirname", help="nome della cartella sul peer (predefinito: come qui)")
    p.add_argument("--preview", action="store_true",
                   help="anteprima: cosa arriva, cosa parte, conflitti, byte (non modifica nulla)")
    p.add_argument("--ask", action="store_true", help="mostra l'anteprima e chiede conferma")
    p.add_argument("--yes", action="store_true", help="con --ask: procede senza chiedere")
    p.add_argument("--no-progress", action="store_true", help="senza barra di avanzamento")
    p.add_argument("--json", action="store_true", help="con --preview: anteprima in JSON")
    p.add_argument("--once", action="store_true",
                   help="trasferimento una tantum, senza sync automatico")
    p.add_argument("--no-reserve", action="store_true", help="sync senza prenotazione")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(func=cmd_push_project)

    p = sub.add_parser("pull-project", help="porta qui uno o piu' progetti di un peer")
    p.add_argument("project", nargs="+")
    p.add_argument("--peer")
    p.add_argument("--path", help="cartella locale di destinazione")
    p.add_argument("--preview", action="store_true",
                   help="anteprima: cosa arriva, cosa parte, conflitti, byte (non modifica nulla)")
    p.add_argument("--ask", action="store_true", help="mostra l'anteprima e chiede conferma")
    p.add_argument("--yes", action="store_true", help="con --ask: procede senza chiedere")
    p.add_argument("--no-progress", action="store_true", help="senza barra di avanzamento")
    p.add_argument("--json", action="store_true", help="con --preview: anteprima in JSON")
    p.add_argument("--once", action="store_true",
                   help="copia una tantum, senza sync automatico")
    p.add_argument("--no-reserve", action="store_true", help="sync senza prenotazione")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(func=cmd_pull_project)

    p = sub.add_parser("own", help="prenotazione: chi lavora sul progetto")
    os_ = p.add_subparsers(dest="ocmd", required=True)
    o1 = os_.add_parser("status")
    o1.add_argument("project", nargs="?")
    o2 = os_.add_parser("take", help="prende in carico il progetto su questo PC")
    o2.add_argument("project")
    o2.add_argument("--peer")
    o2.add_argument("--force", action="store_true", help="anche se l'altro PC e' spento")
    o3 = os_.add_parser("enable", help="attiva la prenotazione (titolare questo PC)")
    o3.add_argument("project")
    o3.add_argument("--peer")
    o4 = os_.add_parser("disable", help="disattiva la prenotazione su entrambi i PC")
    o4.add_argument("project")
    o4.add_argument("--peer")
    p.set_defaults(func=cmd_own)

    p = sub.add_parser("verify", help="verifica completa: confronta le impronte SHA-256 di "
                                      "tutti i file sui due PC")
    p.add_argument("project", nargs="*")
    p.add_argument("--peer")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("export", help="esporta un progetto in un archivio zip verificabile")
    p.add_argument("project")
    p.add_argument("--out", help="file o cartella di destinazione")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("import", help="importa un archivio creato con `cbridge export`")
    p.add_argument("archive")
    p.add_argument("--path", help="cartella di destinazione")
    p.add_argument("--name", help="nome del progetto (predefinito: quello dell'archivio)")
    p.add_argument("--info", action="store_true", help="mostra solo il contenuto")
    p.set_defaults(func=cmd_import)

    p = sub.add_parser("open", help="apre la cartella di un progetto o Claude Code in essa")
    p.add_argument("project")
    p.add_argument("--claude", action="store_true", help="apre Claude Code nella cartella")
    p.set_defaults(func=cmd_open)

    p = sub.add_parser("env", help="verifica gli ambienti dei due PC e allinea la configurazione "
                                    "di plugin, MCP, Claude Code, Claude Desktop e Claude Bridge")
    es_ = p.add_subparsers(dest="ecmd")
    e1 = es_.add_parser("show", help="descrive l'ambiente di questo PC")
    e1.add_argument("--json", action="store_true")
    e2 = es_.add_parser("check", help="confronta l'ambiente di questo PC con quello del partner")
    e2.add_argument("--peer")
    e2.add_argument("--project", action="append",
                    help="limita i requisiti a questo progetto (ripetibile)")
    e2.add_argument("--all", action="store_true", help="mostra anche le voci uguali")
    e2.add_argument("--json", action="store_true")
    es_.add_parser("secrets", help="mostra quali valori dei server MCP sarebbero "
                                   "considerati segreti (e quindi non trasmessi)")
    e3 = es_.add_parser("apply", help="porta su questo PC la configurazione del partner "
                                      "(unione: aggiunge, non toglie)")
    e3.add_argument("--peer")
    e3.add_argument("--only", help="sezioni separate da virgola: "
                                   + ",".join(("plugins", "mcp", "desktop", "settings", "bridge")))
    e3.add_argument("--prefer", choices=["here", "partner"], default="here",
                    help="voci presenti su entrambi ma diverse: tiene quella di questo PC "
                         "(here, predefinito) o prende quella del partner")
    e3.add_argument("--install", action="store_true",
                    help="installa subito i plugin mancanti con `claude plugin install`")
    e3.add_argument("--preview", action="store_true", help="mostra le modifiche senza scrivere")
    e3.add_argument("--yes", action="store_true", help="non chiedere conferma")
    p.set_defaults(func=cmd_env, ecmd=None, peer=None, json=False, project=None, all=False)

    p = sub.add_parser("doctor", help="diagnosi: rete, firewall, certificato, PC abbinati, "
                                      "orologio, disco")
    p.add_argument("--json", action="store_true")
    p.add_argument("--skip", action="append", metavar="CONTROLLO",
                   help="salta un controllo (config, tls, server, firewall, network, "
                        "autostart, peers, disk, claude, projects)")
    p.set_defaults(func=cmd_doctor)

    p = sub.add_parser("update", help="aggiorna Claude Bridge da file (con verifica) e invia "
                                      "l'aggiornamento all'altro PC")
    p.add_argument("files", nargs="*", metavar="FILE")
    p.add_argument("--sums", help="SHA256SUMS.txt con cui verificare i file")
    p.add_argument("--send", metavar="PEER", help="invia i file al PC abbinato (li proporra' "
                                                  "all'avvio)")
    p.add_argument("--also-here", action="store_true", help="con --send: installa anche qui")
    p.add_argument("--target", help="cartella degli eseguibili da aggiornare")
    p.add_argument("--pending", action="store_true", help="mostra gli aggiornamenti ricevuti")
    p.add_argument("--install-pending", action="store_true",
                   help="installa gli aggiornamenti ricevuti")
    p.add_argument("--discard-pending", action="store_true",
                   help="elimina gli aggiornamenti ricevuti")
    p.add_argument("--yes", action="store_true")
    p.set_defaults(func=cmd_update)

    p = sub.add_parser("merge", help="unisce un progetto (di questo PC, una cartella o di un "
                                     "altro PC) in un altro, senza perdere informazioni")
    p.add_argument("source", help="origine: progetto di questo PC, cartella, oppure PC:progetto")
    p.add_argument("target", help="destinazione: progetto di questo PC")
    p.add_argument("--peer", help="l'origine e' un progetto di questo PC abbinato")
    p.add_argument("--into", metavar="NOME", help="crea un progetto nuovo con l'unione delle "
                                                  "due, lasciando intatte origine e destinazione")
    p.add_argument("--path", help="con --into: cartella del nuovo progetto")
    p.add_argument("--prefer", choices=["target", "source", "newer"], default="target",
                   help="per i file non unibili: chi resta con il nome originale (l'altro "
                        "diventa copia .merge-)")
    p.add_argument("--code", choices=["copy", "markers"], default="copy",
                   help="file di codice diversi: copia accanto (predefinito) o unione con "
                        "segni di conflitto")
    p.add_argument("--only", metavar="SPAZI", help="solo alcune parti: f (file), h (storia e "
                                                   "memoria), c (~/.claude.json), t, fh, s")
    p.add_argument("--no-similar", action="store_true", help="non cercare file simili")
    p.add_argument("--keep-duplicates", action="store_true",
                   help="copia anche i file gia' presenti con un altro nome")
    p.add_argument("--preview", action="store_true", help="solo anteprima, nessuna modifica")
    p.add_argument("--yes", action="store_true", help="procede senza chiedere")
    p.add_argument("--json", action="store_true")
    p.add_argument("--no-progress", action="store_true")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(func=cmd_merge)

    p = sub.add_parser("serve", help="avvia solo il server")
    p.add_argument("--bind")
    p.add_argument("--port", type=int)
    p.set_defaults(func=cmd_serve)

    p = sub.add_parser("watch", help="sync continuo (solo client)")
    p.add_argument("--peer")
    p.add_argument("--interval", type=float)
    p.add_argument("--project", action="append")
    p.set_defaults(func=cmd_watch)

    p = sub.add_parser("run", help="server + sync continuo (modalita' consigliata)")
    p.add_argument("--peer")
    p.add_argument("--interval", type=float)
    p.add_argument("--serve-only", action="store_true")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("status", help="stato di configurazione e ultimi sync")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("deps", help="librerie del progetto: istantanea e ricostruzione")
    ds = p.add_subparsers(dest="dcmd", required=True)
    d1 = ds.add_parser("snapshot")
    d1.add_argument("project")
    d2 = ds.add_parser("restore")
    d2.add_argument("project")
    d2.add_argument("--apply", action="store_true")
    p.set_defaults(func=cmd_deps)

    p = sub.add_parser("service", help="avvio automatico all'accesso")
    ss = p.add_subparsers(dest="scmd", required=True)
    s1 = ss.add_parser("install")
    s1.add_argument("--peer")
    ss.add_parser("uninstall")
    ss.add_parser("status")
    p.set_defaults(func=cmd_service)

    p = sub.add_parser("tls", help="mostra o rigenera il certificato TLS")
    p.add_argument("--regenerate", action="store_true")
    p.add_argument("--openssl", action="store_true")
    p.set_defaults(func=cmd_tls)

    p = sub.add_parser("comandi", help="menu di sync in Claude Code: comandi /cb-*")
    cs = p.add_subparsers(dest="ccmd", required=True)
    cs.add_parser("install", help="scrive i comandi /cb-* in ~/.claude/commands")
    cs.add_parser("uninstall", help="toglie i comandi /cb-*")
    cs.add_parser("show", help="mostra il comando /cb-menu senza installarlo")
    p.set_defaults(func=cmd_comandi)

    p = sub.add_parser("gui", help="finestra di controllo")
    p.set_defaults(func=cmd_gui)
    from . import cli4
    cli4.register(sub)
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
        except (ValueError, OSError):
            pass
    args = build_parser().parse_args(argv)
    common.VERBOSE = bool(args.verbose_log)
    try:
        return int(args.func(args) or 0)
    except CBError as exc:
        from .errors import explain
        print(f"[errore] {exc}", file=sys.stderr)
        ex = explain(str(exc))
        if ex:
            print(f"  causa probabile: {ex[0]}", file=sys.stderr)
            print(f"  cosa fare: {ex[1]}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 - errori attesi del sync, senza traceback
        from .local import Conflict
        if not isinstance(exc, Conflict):
            raise
        print(f"[errore] {exc}. Riprovare fra poco.", file=sys.stderr)
        return 3
    except KeyboardInterrupt:
        return 130
