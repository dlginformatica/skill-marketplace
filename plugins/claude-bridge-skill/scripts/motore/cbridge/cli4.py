"""Comandi della versione 4.0 di `cbridge` (registrati da cli.build_parser)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, List

from .common import CBError, human_bytes


def _c(args: argparse.Namespace) -> Any:
    from .cli import _cfg
    return _cfg(args)


def _peer(cfg: Any, given: Any) -> str:
    from .cli import _default_peer
    return _default_peer(cfg, given)


def _confirm(q: str) -> bool:
    from .cli import _confirm as c
    return c(q)


def _out(args: argparse.Namespace, obj: Any, text: List[str]) -> None:
    if getattr(args, "json", False):
        print(json.dumps(obj, ensure_ascii=False, indent=2, default=str))
    else:
        for ln in text:
            print(ln)


# ---------------------------------------------------------------------- #
def cmd_selftest(args: argparse.Namespace) -> int:
    from . import selftest
    from .cli import _cfg
    cfg = _cfg(args)
    if args.clean:
        names = selftest.stale(cfg)
        print("Progetti di collaudo rimasti: " + (", ".join(names) or "nessuno"))
        return 0
    peer = _peer(cfg, args.peer)
    steps = selftest.run(lambda: _cfg(args), peer, size_mb=args.size_mb, keep=args.keep,
                         progress=lambda m: print(f"  … {m}", flush=True))
    for ln in selftest.lines(steps):
        print(ln)
    return 0 if all(s.get("esito") == "ok" for s in steps) else 1


def cmd_rollback(args: argparse.Namespace) -> int:
    from . import restorepoints as rpts
    cfg = _c(args)
    cfg.project(args.project)
    pts = rpts.points(cfg, args.project)
    if args.elenco or not pts:
        if not pts:
            print(f"{args.project}: nessun punto di ripristino.")
            return 0
        print(f"Punti di ripristino di {args.project} (dal piu' vecchio):")
        for p in pts:
            print("  " + rpts.describe(p))
        return 0
    res = rpts.rollback(cfg, args.project, args.a or "", dry_run=args.anteprima)
    _out(args, res, [f"{'ANTEPRIMA ' if args.anteprima else ''}Rollback di {args.project} "
                     f"al punto {res['id']}: {len(res['restored'])} ripristinati, "
                     f"{len(res['removed'])} tolti (nel cestino), {len(res['same'])} gia' "
                     f"uguali, {len(res['errors'])} errori"]
         + [f"  ~ {k}" for k in res["restored"][:50]] + [f"  - {k}" for k in res["removed"][:50]]
         + [f"  [errore] {e}" for e in res["errors"]]
         + ([f"  per annullare questo rollback: cbridge rollback {args.project} --a "
             f"{res['undo']}"] if res.get("undo") else []))
    return 1 if res["errors"] else 0


def cmd_handoff(args: argparse.Namespace) -> int:
    from . import handoff
    cfg = _c(args)
    res = handoff.handoff(cfg, _peer(cfg, args.peer), args.project, args.messaggio or "",
                          keep_owner=args.resta_titolare)
    _out(args, res, handoff.lines(res))
    return 1 if res["errors"] else 0


def cmd_mcp(args: argparse.Namespace) -> int:
    from . import mcpserver
    from .cli import _cfg
    if args.mcmd == "serve":
        mcpserver.serve(lambda: _cfg(args))
        return 0
    cfg = _cfg(args)
    if args.mcmd == "install":
        done = mcpserver.install(cfg, desktop=not args.solo_code, home=args.home)
        print("Server MCP 'claude-bridge' registrato in: " + ("; ".join(done) or
                                                             "gia' presente ovunque"))
        print("Riavviare Claude Code / Claude Desktop per vederlo (in Claude Code: /mcp).")
        return 0
    if args.mcmd == "uninstall":
        done = mcpserver.uninstall(cfg)
        print("Voce 'claude-bridge' tolta da: " + ("; ".join(done) or "nessun file"))
        return 0
    print(json.dumps(mcpserver.server_entry(args.home), indent=2))
    return 0


def cmd_capsule(args: argparse.Namespace) -> int:
    from . import capsule
    cfg = _c(args)
    if args.kcmd == "export":
        res = capsule.export(cfg, args.project, args.out, conversations=not args.senza_chat,
                             skills=not args.senza_skill)
        _out(args, res, [f"Capsula: {res['path']} ({human_bytes(res['bytes'])}; {res['files']}"
                         f" file, {res['components']} componenti)",
                         f"  SHA-256 {res['sha256']} (sidecar .sha256 accanto)"])
        return 0
    if args.kcmd == "info":
        man = capsule.read_manifest(args.capsula)
        print(f"{man['schema']}: {man['source']['project_name']}, creata "
              f"{man.get('created_local')}, {man['knowledge']['file_count']} file, "
              f"{len(man.get('components') or [])} componenti; manifest integro")
        return 0
    res = capsule.import_capsule(cfg, args.capsula, args.dest, args.name,
                                 install_skills=args.installa_skill)
    _out(args, res, [f"Progetto '{res['project']}' creato in {res['path']}: {res['files']} file"
                     f", {res['history']} elementi di storia"
                     + (f", {res['conflicts']} copie di conflitto" if res["conflicts"] else ""),
                     *( [f"  skill installate: {', '.join(res['skills'])}"]
                        if res["skills"] else []),
                     *( [f"  skill gia' presenti e diverse, non toccate: "
                         f"{', '.join(res['skills_skipped'])}"] if res["skills_skipped"]
                        else []),
                     *( [f"  componenti estratti in components/: "
                         f"{', '.join(res['components_left'])}"] if res["components_left"]
                        else [])])
    return 0


def cmd_chats(args: argparse.Namespace) -> int:
    from . import chatsearch, engine
    cfg = _c(args)
    projs = args.project or None
    if args.peer:
        peer = _peer(cfg, args.peer)
        rp, _ = engine.connect(cfg, peer)
        try:
            hits = rp.search(args.testo, projs, tools=args.strumenti).get("hits", [])
        finally:
            rp.close()
        _out(args, hits, chatsearch.lines(hits, peer))
        return 0
    hits = chatsearch.search(cfg, args.testo, projs, everything=args.tutte,
                             tools=args.strumenti)
    _out(args, hits, chatsearch.lines(hits))
    return 0


def cmd_sessions(args: argparse.Namespace) -> int:
    from .local import LocalProject
    cfg = _c(args)
    p = cfg.project(args.project)
    lp = LocalProject(cfg, args.project)
    sids = lp.session_ids()
    comps = p["components"]
    if args.tutte:
        comps.pop("sessions", None)
        cfg.save()
        print(f"{args.project}: si sincronizzano tutte le conversazioni.")
        return 0
    if args.solo is not None or args.aggiungi or args.togli:
        cur = list(comps.get("sessions") or []) if args.solo is None else []
        for s in (args.solo or []) + (args.aggiungi or []):
            s = s.lower()
            full = [x for x in sids if x.lower().startswith(s)]
            if len(full) > 1:
                raise CBError(f"'{s}' e' ambiguo: {', '.join(full)}")
            v = full[0].lower() if full else s
            if v not in cur:
                cur.append(v)
        for s in args.togli or []:
            cur = [x for x in cur if not x.startswith(s.lower())]
        comps["sessions"] = cur
        cfg.save()
        print(f"{args.project}: si sincronizzano solo {len(cur)} conversazioni "
              f"(le altre restano su questo PC). Per tornare a tutte: --tutte")
        return 0
    sel = comps.get("sessions")
    print(f"Conversazioni di {args.project} ({len(sids)}): "
          + ("tutte sincronizzate" if not isinstance(sel, list) else
             f"selezione attiva, {len(sel)} sincronizzate"))
    hd = lp.history_dir
    for s in sids:
        f = hd / f"{s}.jsonl"
        try:
            size = f.stat().st_size
        except OSError:
            size = 0
        mark = "*" if not isinstance(sel, list) or s.lower() in sel else " "
        print(f"  [{mark}] {s}  {human_bytes(size)}")
    return 0


def cmd_mailbox(args: argparse.Namespace) -> int:
    from . import mailbox
    cfg = _c(args)
    if args.bcmd == "set":
        p = Path(args.cartella).expanduser()
        if not p.is_dir():
            raise CBError(f"cartella inesistente: {p}")
        cfg.data["mailbox"] = {"folder": str(p), "peer": args.peer or ""}
        cfg.save()
        print(f"Casella: {p}. Attenzione: i pacchetti sono firmati ma non cifrati; chi vede "
              "la cartella (e il fornitore del cloud) puo' leggerne il contenuto.")
        return 0
    if args.bcmd == "send":
        peer = _peer(cfg, args.peer or cfg.data.get("mailbox", {}).get("peer"))
        env = mailbox.send(cfg, args.project, peer, args.cartella)
        print(f"Depositato {env['file']} ({human_bytes(env['bytes'])}, {env['items']} "
              f"elementi) per {env['to']}. Sull'altro PC: cbridge mailbox receive")
        return 0
    inc = mailbox.incoming(cfg, args.cartella)
    if args.bcmd == "list":
        if not inc:
            print("Nessun pacchetto in arrivo per questo PC.")
        for e in inc:
            print(f"  {e['file']}: {e['project']} da {e['from']} ({e['time']}), "
                  f"{human_bytes(int(e.get('bytes', 0)))} - {e['_status']}")
        return 0
    rc = 0
    for e in inc:
        if e["_status"] != "ok":
            print(f"  [saltato] {e['file']}: {e['_status']}")
            rc = 1
            continue
        res = mailbox.receive(cfg, e, keep=args.tieni)
        print(f"  {e['file']}: {res['project']} ({res['mode']}) in {res['path']}, "
              f"{res['written']} elementi" + (f", {res['conflicts']} copie di conflitto"
                                               if res["conflicts"] else ""))
    if not inc:
        print("Nessun pacchetto in arrivo per questo PC.")
    return rc


def cmd_autoadd(args: argparse.Namespace) -> int:
    from . import autoadd
    cfg = _c(args)
    if args.attiva is not None:
        cfg.data["catalog"]["auto_add"] = args.attiva == "on"
        if args.condividi is not None:
            cfg.data["catalog"]["auto_share"] = args.condividi == "on"
        if args.profilo:
            cfg.data["catalog"]["auto_profile"] = args.profilo
        cfg.save()
    if args.ignora:
        ig = cfg.data["catalog"].setdefault("ignored", [])
        if args.ignora not in ig:
            ig.append(args.ignora)
        cfg.save()
        print(f"'{args.ignora}' non verra' piu' proposto.")
        return 0
    cat = cfg.data["catalog"]
    names = autoadd.run(cfg, dry_run=not args.ora)
    print(f"Aggiunta automatica: {'attiva' if cat.get('auto_add') else 'spenta'}, profilo "
          f"{cat.get('auto_profile')}, condivisione {'attiva' if cat.get('auto_share') else 'spenta'}")
    if args.ora:
        print("Aggiunti: " + (", ".join(names) or "nessun progetto nuovo"))
        if names and cat.get("auto_share"):
            done = autoadd.share_new(cfg, _peer(cfg, args.peer), names)
            print("Inviati al PC abbinato: " + (", ".join(done) or "nessuno"))
    else:
        print("Verrebbero aggiunti: " + (", ".join(names) or "nessun progetto nuovo")
              + ("  (eseguire con --ora)" if names else ""))
    return 0


def cmd_tray(args: argparse.Namespace) -> int:
    from . import tray
    from .cli import _cfg
    cfg = _cfg(args)
    return tray.run(lambda: _cfg(args), _peer(cfg, args.peer), with_server=not args.senza_server)


def cmd_account(args: argparse.Namespace) -> int:
    from . import accounts, claudeai
    cfg = _c(args)
    a = args.acmd
    if a == "list":
        rows = [accounts.info(cfg, n) for n in sorted(accounts.accounts(cfg))]
        _out(args, rows, ["Account Claude su questo PC:"] + [
            f"  {r['name']}: {r['config_dir']}" + ("" if r["exists"] else " (cartella assente)")
            + f"; accesso {r['login']}" + (f", organizzazione {r['organization']}"
                                          if r["organization"] else "")
            + f"; {r['history_folders']} progetti con storia, {r['sessions']} sessioni, "
              f"{r['skills']} skill" for r in rows])
        return 0
    if a in ("new", "add"):
        res = accounts.register(cfg, args.nome, args.dir, create=(a == "new"))
        print(f"Account '{res['name']}' -> {res['config_dir']}")
        print(f"  lanciatore: {res['launcher']} (avvia Claude Code con CLAUDE_CONFIG_DIR "
              f"impostata; al primo avvio accedere con l'account desiderato)")
        return 0
    if a == "policy":
        pol = accounts.policy()
        _out(args, pol, [f"Impostazioni gestite in {pol['dir']}: " +
                         (", ".join(pol["files"]) or "nessun file"),
                         *[f"  {k}: {json.dumps(v, ensure_ascii=False)}"
                           for k, v in pol["keys"].items()],
                         f"  nota: {pol['note']}"])
        return 0
    if a == "migrate":
        plan = accounts.plan_migration(cfg, args.da, args.a, args.project or None,
                                       secrets=args.con_segreti,
                                       global_items=not args.solo_progetti)
        for ln in accounts.plan_lines(plan, args.verbose):
            print(ln)
        pol = accounts.policy()
        for eff in accounts.policy_effects(pol, [], []):
            print(f"  [policy] {eff}")
        if args.anteprima:
            return 0
        print("Privacy: le conversazioni copiate passano sotto le regole dell'account di "
              f"destinazione '{args.a}' (conservazione dei dati, accesso dell'organizzazione).")
        if not args.si and not _confirm("Procedere con la migrazione?"):
            print("Annullato: nessuna modifica.")
            return 1
        done = accounts.apply_migration(cfg, plan)
        print(f"Copiati {done['files']} file, aggiornati {done['json']} file di "
              f"configurazione; valori segreti svuotati: {done['secrets_blanked']}.")
        for e in done["errors"]:
            print(f"  [errore] {e}")
        print(f"Ora: avviare `claude-{args.a}` (o impostare CLAUDE_CONFIG_DIR) e accedere.")
        return 1 if done["errors"] else 0
    if a == "chats":
        out = args.out or str(cfg.home / "claude-ai-chat")
        if args.ccmd == "import":
            res = claudeai.build_archive(args.export, out)
            print(f"Archivio: {res['out']} ({res['conversations']} conversazioni, "
                  f"{res['projects']} progetti di claude.ai); indice: {res['out']}/index.md")
            if args.collega:
                p = cfg.project(args.collega)
                lk = claudeai.link_to_project(res["out"], Path(p["path"]).expanduser(),
                                              add_claude_md=not args.senza_claude_md)
                print(f"Collegato al progetto {args.collega}: {lk['path']}"
                      + ("; CLAUDE.md aggiornato" if lk["claude_md"] else ""))
            return 0
        hits = claudeai.search(out, args.testo)
        _out(args, hits, claudeai.lines_search(hits))
        return 0
    raise CBError("sottocomando sconosciuto")


def cmd_harness(args: argparse.Namespace) -> int:
    from . import harness
    if args.hcmd == "list":
        for k, t in harness.TARGETS.items():
            print(f"  {k:<9} {t['title']}  (istruzioni: {', '.join(t['instructions'])}; "
                  f"skill: {t['skills']})")
        return 0
    cfg = _c(args)
    targets = list(harness.TARGETS) if args.verso == "tutti" else [args.verso]
    rc = 0
    for t in targets:
        res = harness.export(cfg, args.project, t, out=args.out if len(targets) == 1 else
                             (str(Path(args.out) / t) if args.out else None),
                             in_project=args.nel_progetto, dry_run=args.anteprima,
                             skills=args.skill or None, user_md=args.utente,
                             plugins=args.plugin or None)
        _out(args, res, harness.lines(res))
        rc = rc or (0 if res["fidelity"] > 0 else 1)
    return rc


def cmd_simulate(args: argparse.Namespace) -> int:
    from . import simulate
    cfg = _c(args)
    peer = ""
    if args.operazione in ("sync", "push", "pull"):
        peer = _peer(cfg, args.peer)
    res = simulate.run(cfg, args.operazione, args.oggetto, peer=peer, target=args.verso or "",
                       src_account=args.da or "", dst_account=args.a or "")
    if args.mitiga:
        simulate.apply_mitigations(cfg, res)
    if args.md:
        Path(args.md).expanduser().write_bytes(simulate.markdown(res).encode("utf-8"))
    _out(args, res.to_dict(), simulate.lines(res) +
         ([f"Rapporto scritto in {args.md}"] if args.md else []))
    return 0


# ---------------------------------------------------------------------- #
def register(sub: Any) -> None:
    p = sub.add_parser("selftest", help="collaudo completo con il PC abbinato su un progetto "
                                        "di prova (creato e poi tolto)")
    p.add_argument("--peer")
    p.add_argument("--size-mb", type=float, default=2.0)
    p.add_argument("--keep", action="store_true", help="non togliere il progetto di prova")
    p.add_argument("--clean", action="store_true", help="elenca i progetti di prova rimasti")
    p.set_defaults(func=cmd_selftest)

    p = sub.add_parser("rollback", help="annulla l'ultimo sync, ricezione o unione di un "
                                        "progetto (punti di ripristino)")
    p.add_argument("project")
    p.add_argument("--elenco", action="store_true", help="elenca i punti di ripristino")
    p.add_argument("--a", metavar="ID", help="punto a cui tornare (predefinito: l'ultimo)")
    p.add_argument("--anteprima", action="store_true")
    p.add_argument("--si", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_rollback)

    p = sub.add_parser("handoff", help="passaggio di consegne: sync, nota, titolarita' "
                                       "all'altro PC, comando per riprendere la sessione")
    p.add_argument("project")
    p.add_argument("--peer")
    p.add_argument("--messaggio", "-m")
    p.add_argument("--resta-titolare", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_handoff)

    p = sub.add_parser("mcp", help="server MCP di Claude Bridge per Claude Code e Desktop")
    ms = p.add_subparsers(dest="mcmd", required=True)
    ms.add_parser("serve", help="avvia il server su stdio (lo usa Claude, non l'utente)")
    mi = ms.add_parser("install", help="registra il server in Claude Code e Claude Desktop")
    mi.add_argument("--solo-code", action="store_true")
    ms.add_parser("uninstall", help="toglie la registrazione")
    ms.add_parser("show", help="mostra la voce di configurazione")
    p.set_defaults(func=cmd_mcp)

    p = sub.add_parser("capsule", help="capsule project-capsule (schema 2.1): esporta e importa")
    ks = p.add_subparsers(dest="kcmd", required=True)
    k1 = ks.add_parser("export")
    k1.add_argument("project")
    k1.add_argument("--out")
    k1.add_argument("--senza-chat", action="store_true")
    k1.add_argument("--senza-skill", action="store_true")
    k1.add_argument("--json", action="store_true")
    k2 = ks.add_parser("import")
    k2.add_argument("capsula")
    k2.add_argument("--dest", required=True)
    k2.add_argument("--name")
    k2.add_argument("--installa-skill", action="store_true")
    k2.add_argument("--json", action="store_true")
    k3 = ks.add_parser("info")
    k3.add_argument("capsula")
    p.set_defaults(func=cmd_capsule)

    p = sub.add_parser("chats", help="cerca nelle conversazioni di Claude Code")
    cs = p.add_subparsers(dest="chcmd", required=True)
    c1 = cs.add_parser("search")
    c1.add_argument("testo")
    c1.add_argument("--project", action="append")
    c1.add_argument("--peer", help="cerca sul PC abbinato")
    c1.add_argument("--tutte", action="store_true", help="tutte le storie di Claude Code")
    c1.add_argument("--strumenti", action="store_true", help="anche nei risultati degli strumenti")
    c1.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_chats)

    p = sub.add_parser("sessions", help="sessioni selettive: quali conversazioni sincronizzare")
    p.add_argument("project")
    p.add_argument("--solo", nargs="+", metavar="ID")
    p.add_argument("--aggiungi", nargs="+", metavar="ID")
    p.add_argument("--togli", nargs="+", metavar="ID")
    p.add_argument("--tutte", action="store_true")
    p.set_defaults(func=cmd_sessions)

    p = sub.add_parser("mailbox", help="scambio tramite cartella condivisa (cloud, USB, rete)")
    bs = p.add_subparsers(dest="bcmd", required=True)
    b1 = bs.add_parser("set")
    b1.add_argument("cartella")
    b1.add_argument("--peer")
    b2 = bs.add_parser("send")
    b2.add_argument("project")
    b2.add_argument("--peer")
    b2.add_argument("--cartella")
    b3 = bs.add_parser("list")
    b3.add_argument("--cartella")
    b4 = bs.add_parser("receive")
    b4.add_argument("--cartella")
    b4.add_argument("--tieni", action="store_true", help="lascia i pacchetti nella cartella")
    p.set_defaults(func=cmd_mailbox)

    p = sub.add_parser("auto-add", help="aggiunta automatica dei nuovi progetti del catalogo")
    p.add_argument("--attiva", choices=["on", "off"])
    p.add_argument("--condividi", choices=["on", "off"])
    p.add_argument("--profilo", choices=["tutto", "solo-codice", "solo-conversazioni",
                                         "leggero"])
    p.add_argument("--ora", action="store_true", help="aggiunge subito i progetti nuovi")
    p.add_argument("--ignora", metavar="CARTELLA|NOME")
    p.add_argument("--peer")
    p.set_defaults(func=cmd_autoadd)

    p = sub.add_parser("tray", help="icona nell'area di notifica di Windows con sync continuo")
    p.add_argument("--peer")
    p.add_argument("--senza-server", action="store_true")
    p.set_defaults(func=cmd_tray)

    p = sub.add_parser("account", help="account Claude su questo PC: elenco, nuovo, "
                                       "migrazione, chat di claude.ai")
    acs = p.add_subparsers(dest="acmd", required=True)
    a1 = acs.add_parser("list")
    a1.add_argument("--json", action="store_true")
    a2 = acs.add_parser("new")
    a2.add_argument("nome")
    a2.add_argument("--dir")
    a3 = acs.add_parser("add")
    a3.add_argument("nome")
    a3.add_argument("--dir", required=True)
    a4 = acs.add_parser("policy")
    a4.add_argument("--json", action="store_true")
    a5 = acs.add_parser("migrate")
    a5.add_argument("--da", required=True)
    a5.add_argument("--a", required=True)
    a5.add_argument("--project", action="append", help="percorso del progetto (ripetibile); "
                                                       "senza: tutti")
    a5.add_argument("--solo-progetti", action="store_true",
                    help="non copiare skill, comandi, agenti, impostazioni, plugin")
    a5.add_argument("--con-segreti", action="store_true")
    a5.add_argument("--anteprima", action="store_true")
    a5.add_argument("--si", action="store_true")
    a5.add_argument("--verbose", "-v", action="store_true")
    a6 = acs.add_parser("chats", help="archivio delle chat di claude.ai")
    a6s = a6.add_subparsers(dest="ccmd", required=True)
    a61 = a6s.add_parser("import")
    a61.add_argument("export", help="zip dell'esportazione di claude.ai o cartella estratta")
    a61.add_argument("--out")
    a61.add_argument("--collega", metavar="PROGETTO")
    a61.add_argument("--senza-claude-md", action="store_true")
    a62 = a6s.add_parser("search")
    a62.add_argument("testo")
    a62.add_argument("--out")
    a62.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_account)

    p = sub.add_parser("harness", help="esporta il progetto verso altri harness (Codex, "
                                       "Gemini, Copilot, Kimi, OpenCode, Cursor, Devin, "
                                       "Agent Skills)")
    hs = p.add_subparsers(dest="hcmd", required=True)
    hs.add_parser("list")
    h1 = hs.add_parser("export")
    h1.add_argument("project")
    h1.add_argument("--verso", required=True,
                    choices=["codex", "gemini", "copilot", "kimi", "opencode", "cursor",
                             "devin", "agents", "tutti"])
    h1.add_argument("--out")
    h1.add_argument("--nel-progetto", action="store_true")
    h1.add_argument("--anteprima", action="store_true")
    h1.add_argument("--skill", action="append")
    h1.add_argument("--plugin", action="append")
    h1.add_argument("--utente", action="store_true", help="includi il CLAUDE.md dell'utente")
    h1.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_harness)

    p = sub.add_parser("simulate", help="simulazione: cosa arriva, cosa si perde, come "
                                        "mitigare (nessuna modifica)")
    p.add_argument("operazione", choices=["sync", "push", "pull", "harness", "account",
                                          "chats"])
    p.add_argument("oggetto", help="progetto (o zip dell'esportazione per chats; '*' per "
                                   "tutti gli account)")
    p.add_argument("--peer")
    p.add_argument("--verso")
    p.add_argument("--da")
    p.add_argument("--a")
    p.add_argument("--mitiga", action="store_true")
    p.add_argument("--md", metavar="FILE")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_simulate)
