"""Simulazione di un trasferimento (dalla 4.0): `cbridge simulate <operazione> ...`.

Prima di qualunque trasferimento si puo' sapere, senza modificare nulla:
  - che cosa arriva IDENTICO (stessi byte),
  - che cosa arriva ADATTATO (percorsi riscritti, formato convertito, unione),
  - che cosa NON arriva o si PERDE, con la causa,
  - come mitigare ogni perdita (comando o impostazione), con l'indice di fedelta'
    (identico 1, adattato 0,6, perso 0, sulla media degli elementi).

Operazioni:
  sync    <progetto> [--peer]   sync con il PC abbinato (anteprima reale del piano)
  push    <progetto> [--peer]   invio del progetto al PC abbinato
  pull    <progetto> [--peer]   ricezione del progetto dal PC abbinato
  harness <progetto> --verso H  esportazione verso un altro harness
  account <progetto|*> --da A --a B   passaggio fra account Claude sullo stesso PC
  chats   <export.zip>          archivio delle chat di claude.ai

`--mitiga` applica le sole mitigazioni automatiche sicure e reversibili (attivare un
componente spento su questo PC, preparare il file .env.example delle chiavi da
completare); le altre restano consigli con il comando da eseguire.
Uscita: testo, `--json`, oppure `--md FILE` (rapporto Markdown).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from .common import CBError, human_bytes
from .config import Config

IDENTICO, ADATTATO, PERSO = "IDENTICO", "ADATTATO", "PERSO"
WEIGHT = {IDENTICO: 1.0, ADATTATO: 0.6, PERSO: 0.0}

COMP_NAMES = {"f": ("files", "file della cartella del progetto"),
              "h": ("history", "conversazioni e memoria"),
              "c": ("claude_json", "voce del progetto in ~/.claude.json"),
              "t": ("todos", "elenchi di attivita' (todo)"),
              "fh": ("file_history", "cronologia dei file (annullamento modifiche)")}


class Result:
    def __init__(self, op: str, project: str, target: str = "") -> None:
        self.op, self.project, self.target = op, project, target
        self.rows: List[Dict[str, Any]] = []
        self.mitigations: List[Dict[str, Any]] = []
        self.notes: List[str] = []
        self.applied: List[str] = []

    def add(self, esito: str, cosa: str, n: int = 1, causa: str = "", size: int = 0) -> None:
        self.rows.append({"esito": esito, "cosa": cosa, "n": n, "causa": causa, "byte": size})

    def mitigate(self, per: str, testo: str, comando: str = "", auto: Optional[str] = None
                 ) -> None:
        self.mitigations.append({"per": per, "testo": testo, "comando": comando,
                                 "auto": auto or ""})

    def fidelity(self) -> float:
        tot = sum(r["n"] for r in self.rows)
        if not tot:
            return 1.0
        return round(sum(WEIGHT[r["esito"]] * r["n"] for r in self.rows) / tot, 3)

    def to_dict(self) -> Dict[str, Any]:
        return {"operazione": self.op, "progetto": self.project, "destinazione": self.target,
                "fedelta": self.fidelity(), "righe": self.rows,
                "mitigazioni": self.mitigations, "note": self.notes,
                "applicate": self.applied}


# ---------------------------------------------------------------------- #
def _from_report(res: Result, rep: Any, rewrite_keys: set) -> None:
    acts: Dict[str, List[Dict[str, Any]]] = {}
    for a in rep.actions:
        acts.setdefault(a["action"], []).append(a)
    moving = acts.get("PUSH", []) + acts.get("PULL", [])
    ident = [a for a in moving if a["key"] not in rewrite_keys]
    adapt = [a for a in moving if a["key"] in rewrite_keys]
    if ident:
        res.add(IDENTICO, "file trasferiti byte per byte", len(ident))
    if adapt:
        res.add(ADATTATO, "testi con percorsi assoluti (CLAUDE.md, conversazioni, todo, "
                          "configurazione)", len(adapt),
                "i percorsi della cartella del progetto e della cartella utente vengono "
                "riscritti per l'altro PC")
    for k, label in (("DELETE-LOCAL", "cancellati su questo PC (nel cestino)"),
                     ("DELETE-REMOTE", "cancellati sull'altro PC (nel suo cestino)")):
        if acts.get(k):
            res.add(ADATTATO, label, len(acts[k]), "cancellazione propagata; recuperabile dal "
                                                    "cestino di Claude Bridge")
    for k, label, why in (("UNIONE-3", "testi modificati su entrambi i PC",
                           "unione a tre vie riuscita"),
                          ("MERGE?", "conversazioni continuate su entrambi i PC",
                           "avanzamento rapido o copia di conflitto")):
        if acts.get(k):
            res.add(ADATTATO, label, len(acts[k]), why)
    if acts.get("CONFLICT"):
        res.add(ADATTATO, "file modificati su entrambi i PC", len(acts["CONFLICT"]),
                "vince la versione piu' recente; l'altra resta come *.conflict-<PC>-<data>*")
        res.mitigate("conflitti", "risolvere le copie di conflitto dopo il sync",
                     "cbridge conflicts")
    if acts.get("RIPRISTINO"):
        res.add(ADATTATO, "modifiche fatte sul PC non titolare", len(acts["RIPRISTINO"]),
                "salvate come copie di conflitto; vale la versione del titolare")
        res.mitigate("prenotazione", "prendere in carico il progetto sul PC dove si lavora",
                     f"cbridge own take {res.project}")
    if acts.get("NON-AMMESSO"):
        res.add(PERSO, "nomi non validi su Windows", len(acts["NON-AMMESSO"]),
                "nomi riservati, caratteri vietati o differenze solo di maiuscole")
        res.mitigate("nomi", "rinominare i file sull'altro PC: " +
                     ", ".join(a["key"] for a in acts["NON-AMMESSO"][:5]))
    sk = list(getattr(rep, "skipped_local", [])) + list(getattr(rep, "skipped_remote", []))
    big = [s for s in sk if "oltre il limite" in s]
    other = [s for s in sk if s not in big]
    if big:
        res.add(PERSO, "file oltre la dimensione massima", len(big), big[0])
        res.mitigate("dimensione", "alzare il limite (sync.max_file_mb) o spostare i file "
                     "pesanti fuori dal progetto", "cbridge project set <progetto> ...")
    if other:
        res.add(PERSO, "file illeggibili o con nome non portabile", len(other), other[0])
    if getattr(rep, "deferred", None):
        res.add(ADATTATO, "file in scrittura proprio ora", len(rep.deferred),
                "rimandati al giro successivo")
    for e in rep.errors:
        res.notes.append(f"avviso del piano: {e}")
    res.notes.append(f"byte da trasferire: in uscita {human_bytes(rep.plan_up)}, in arrivo "
                     f"{human_bytes(rep.plan_down)}")


def _rewrite_keys(cfg: Config, project: str, keys: List[str]) -> set:
    from .local import LocalProject
    try:
        lp = LocalProject(cfg, project)
    except CBError:
        return {k for k in keys if not k.startswith("f/") or k.endswith("CLAUDE.md")}
    out = set()
    for k in keys:
        try:
            _p, mode = lp.resolve(k)
        except CBError:
            continue
        if mode in ("rewrite", "virtual"):
            out.add(k)
    return out


def _scope_gaps(res: Result, cfg: Config, rp: Any, project: str) -> None:
    from .local import LocalProject
    if project not in cfg.data["projects"]:
        return
    try:
        rman = rp.manifest(project)
    except CBError:
        return
    ls = LocalProject(cfg, project).scope()
    rs = rman.get("scope") or {}
    for sp, (comp, label) in COMP_NAMES.items():
        a, b = sp in ls.get("spaces", []), sp in rs.get("spaces", [])
        if a == b:
            continue
        where = "su questo PC" if not a else "sull'altro PC"
        res.add(PERSO, label, 1, f"componente spento {where}: non viene sincronizzato")
        if not a:
            res.mitigate(label, f"attivare il componente '{comp}' su questo PC",
                         f"cbridge project set {project} --component {comp}=on",
                         auto=f"component:{comp}")
        else:
            res.mitigate(label, f"attivare il componente '{comp}' sull'altro PC "
                         "(Opzioni del progetto)")
    for side, sc in (("questo PC", ls), ("l'altro PC", rs)):
        if isinstance(sc.get("sessions"), list):
            res.add(PERSO, "conversazioni non selezionate", 1,
                    f"sessioni selettive attive su {side}: passano solo "
                    f"{len(sc['sessions'])} conversazioni")
            res.mitigate("sessioni", "togliere la selezione delle sessioni",
                         f"cbridge sessions {project} --tutte")


def _env_gaps(res: Result, cfg: Config, rp: Any, project: str) -> None:
    from . import envcheck
    try:
        remote = rp.env()
    except CBError as exc:
        res.notes.append(f"ambiente dell'altro PC non leggibile: {exc}")
        return
    rows = envcheck.compare(envcheck.profile(cfg), remote, projects=[project])
    miss = [r for r in rows if r["esito"] in (envcheck.MISS_HERE, envcheck.MISS_THERE)
            and r["area"] not in ("formati", "Claude Bridge", "sistema",
                                  "opzioni Claude Bridge", "impostazioni")]
    for r in miss:
        res.add(PERSO, f"{r['area']}: {r['voce']}", 1,
                f"{r['esito']}: il progetto potrebbe non funzionare allo stesso modo")
    if miss:
        res.mitigate("ambiente", "allineare plugin, server MCP e impostazioni del client",
                     "cbridge env apply --preview  (poi senza --preview)")


def _always_notes(res: Result) -> None:
    res.add(PERSO, "credenziali e accesso a Claude", 1,
            "mai trasferiti per sicurezza (.credentials.json, token)")
    res.mitigate("credenziali", "accedere a Claude Code sull'altro PC/account con `claude`")
    res.notes.append("le chat di claude.ai (sito e app) non sono sul PC: si portano con "
                     "l'esportazione dei dati, vedi `cbridge simulate chats <export.zip>`")


def sim_peer(cfg: Config, op: str, project: str, peer: str) -> Result:
    from . import engine
    res = Result(op, project, peer)
    if op == "sync":
        reps = engine.preview_sync(cfg, peer, [project])
        rep = reps[0] if reps else None
    elif op == "push":
        rep = engine.preview_push(cfg, peer, project)
    else:
        rep = engine.preview_pull(cfg, peer, project, "")
    if rep is None:
        raise CBError(f"{project}: nessun progetto in comune con {peer}")
    keys = [a["key"] for a in rep.actions]
    _from_report(res, rep, _rewrite_keys(cfg, project, keys))
    if not rep.actions:
        res.add(IDENTICO, "progetto gia' allineato", 1)
    rp, _ = engine.connect(cfg, peer)
    try:
        _scope_gaps(res, cfg, rp, project)
        _env_gaps(res, cfg, rp, project)
    finally:
        rp.close()
    res.add(PERSO, "librerie installate (node_modules, .venv, ...)", 1,
            "escluse dal sync per scelta: sono ricostruibili")
    res.mitigate("librerie", "ricostruirle sull'altro PC dalla loro istantanea",
                 f"cbridge deps restore {project} --apply")
    _always_notes(res)
    return res


def sim_harness(cfg: Config, project: str, target: str) -> Result:
    from . import harness
    if not target:
        raise CBError("indicare l'harness con --verso (" + ", ".join(harness.TARGETS) + ")")
    r = harness.export(cfg, project, target, dry_run=True)
    res = Result("harness", project, target)
    for row in r["rows"]:
        if row["tipo"] in ("nota",):
            res.notes.append(row["come"] + (" [DA VERIFICARE]" if row["elemento"] ==
                                            "[DA VERIFICARE]" else ""))
            continue
        if row["tipo"] == "segreti":
            res.mitigate("segreti", row["rimedio"], "", auto="env-example")
            continue
        res.add(row["esito"], f"{row['tipo']}: {row['elemento']}", 1,
                row["come"] if row["esito"] != IDENTICO else "")
        if row["rimedio"]:
            res.mitigate(f"{row['tipo']}: {row['elemento']}", row["rimedio"])
    res.notes.append(f"file che verrebbero prodotti: {len(r['files'])}")
    res._harness = r  # type: ignore[attr-defined]
    _always_notes(res)
    return res


def sim_account(cfg: Config, project: str, src: str, dst: str) -> Result:
    from . import accounts
    plan = accounts.plan_migration(cfg, src, dst, None if project in ("*", "") else [project])
    res = Result("account", project, f"{src} -> {dst}")
    c = plan.counts()
    if c.get("COPIA"):
        res.add(IDENTICO, "file copiati nel nuovo account", c["COPIA"])
    if c.get("UGUALE"):
        res.add(IDENTICO, "file gia' presenti e uguali", c["UGUALE"])
    if c.get("ESTENSIONE"):
        res.add(ADATTATO, "conversazioni continuate (estese)", c["ESTENSIONE"])
    if c.get("UNIONE"):
        res.add(ADATTATO, "impostazioni e configurazione unite", c["UNIONE"],
                "chiavi mancanti aggiunte, valori della destinazione invariati; chiavi e "
                "token svuotati")
    if c.get("CONFLITTO"):
        res.add(ADATTATO, "file diversi gia' presenti", c["CONFLITTO"],
                "la versione d'origine va accanto come copia di conflitto")
    for i in plan.items:
        if i["azione"] == "ESCLUSO":
            res.add(PERSO, i["elemento"], 1, i["motivo"])
    res.mitigate("accesso", f"avviare Claude Code con l'account '{dst}' e accedere",
                 f"claude-{dst}  (lanciatore in <dati Claude Bridge>/bin)")
    res.mitigate("chiavi MCP", "reinserire chiavi e token dei server MCP nel nuovo account, "
                 "oppure ripetere con --con-segreti (stesso PC, stesso utente)")
    pol = accounts.policy()
    _sd, sj = accounts.paths(cfg, src)
    try:
        mcp_names = list((json.loads(sj.read_text(encoding="utf-8")) or {})
                         .get("mcpServers", {}))
    except (OSError, ValueError):
        mcp_names = []
    for eff in accounts.policy_effects(pol, mcp_names, ["x"]):
        res.add(PERSO, "vincolo della policy", 1, eff)
    res.notes.append("policy dell'organizzazione lette da " + pol["dir"] + ": " +
                     (", ".join(pol["keys"]) or "nessuna chiave rilevante") + "; " + pol["note"])
    res.notes.append("privacy: le conversazioni passano sotto le regole dell'account di "
                     "destinazione (conservazione, accesso dell'organizzazione)")
    res.add(PERSO, "chat di claude.ai", 1, "non stanno nella cartella di Claude Code e "
            "claude.ai non consente di importarle in un altro account personale")
    res.mitigate("chat di claude.ai", "esportare i dati da claude.ai e creare l'archivio "
                 "consultabile", "cbridge account chats import <export.zip>")
    return res


def sim_chats(path: str) -> Result:
    from .claudeai import _read_sources, _msg_text
    data = _read_sources(path)
    convs = [c for c in data["conversations.json"] if isinstance(c, dict)]
    res = Result("chats", Path(path).name, "archivio Markdown")
    msgs = sum(len(c.get("chat_messages") or []) for c in convs)
    atts = sum(len(m.get("attachments") or []) + len(m.get("files") or [])
               for c in convs for m in c.get("chat_messages") or [])
    empty = sum(1 for c in convs for m in c.get("chat_messages") or [] if not _msg_text(m))
    res.add(ADATTATO, "conversazioni di claude.ai", len(convs),
            f"{msgs} messaggi resi come pagine Markdown consultabili e ricercabili")
    if isinstance(data.get("projects.json"), list):
        res.add(ADATTATO, "progetti di claude.ai (istruzioni e documenti)",
                len(data["projects.json"]), "una cartella per progetto")
    if atts:
        res.add(PERSO, "contenuto di file caricati", atts,
                "l'esportazione di claude.ai include solo i nomi")
        res.mitigate("allegati", "recuperare gli originali dalle proprie cartelle e metterli "
                     "nel progetto")
    if empty:
        res.add(PERSO, "messaggi senza testo (solo artefatti o strumenti)", empty,
                "il contenuto degli artefatti non e' nell'esportazione")
    res.add(PERSO, "possibilita' di continuare la chat", len(convs),
            "una chat di claude.ai non si riprende in Claude Code ne' in un altro account")
    res.mitigate("continuita'", "collegare l'archivio al progetto, cosi' Claude Code lo "
                 "consulta", "cbridge account chats import <zip> --collega <progetto>")
    return res


def run(cfg: Config, op: str, project: str, peer: str = "", target: str = "",
        src_account: str = "", dst_account: str = "") -> Result:
    if op in ("sync", "push", "pull"):
        if not peer:
            raise CBError("indicare il PC abbinato (--peer)")
        return sim_peer(cfg, op, project, peer)
    if op == "harness":
        return sim_harness(cfg, project, target)
    if op == "account":
        if not (src_account and dst_account):
            raise CBError("indicare --da e --a (account d'origine e di destinazione)")
        return sim_account(cfg, project, src_account, dst_account)
    if op == "chats":
        return sim_chats(project)
    raise CBError(f"operazione sconosciuta '{op}': sync, push, pull, harness, account, chats")


def apply_mitigations(cfg: Config, res: Result) -> List[str]:
    """Solo mitigazioni locali, sicure e reversibili."""
    done = []
    for m in res.mitigations:
        a = m.get("auto") or ""
        if a.startswith("component:") and res.project in cfg.data["projects"]:
            comp = a.split(":", 1)[1]
            cfg.project(res.project)["components"][comp] = True
            cfg.save()
            done.append(f"attivato il componente '{comp}' di {res.project} su questo PC")
        elif a == "env-example" and getattr(res, "_harness", None):
            secrets = res._harness.get("secrets") or []  # type: ignore[attr-defined]
            if secrets:
                out = Path(res._harness["out"])  # type: ignore[attr-defined]
                out.mkdir(parents=True, exist_ok=True)
                lines = ["# Chiavi da completare (Claude Bridge, simulazione harness)"]
                for s in secrets:
                    var = s.rsplit("${", 1)[-1].rstrip("}")
                    lines.append(f"{var}=")
                (out / ".env.example").write_text("\n".join(lines) + "\n", encoding="utf-8")
                done.append(f"scritto {out / '.env.example'}")
    res.applied = done
    return done


def lines(res: Any) -> List[str]:
    d = res.to_dict() if isinstance(res, Result) else res
    out = [f"SIMULAZIONE {d['operazione']} di {d['progetto']}"
           + (f" verso {d['destinazione']}" if d["destinazione"] else "")
           + f": indice di fedelta' {d['fedelta']:.0%} (nessuna modifica eseguita)"]
    for e, title in ((IDENTICO, "Arriva identico"), (ADATTATO, "Arriva adattato"),
                     (PERSO, "Non arriva / si perde")):
        rs = [r for r in d["righe"] if r["esito"] == e]
        if rs:
            out.append(f"  {title}:")
            for r in rs:
                out.append(f"    - {r['cosa']}" + (f" ({r['n']})" if r["n"] > 1 else "") +
                           (f": {r['causa']}" if r["causa"] else ""))
    if d["mitigazioni"]:
        out.append("  Come mitigare:")
        for m in d["mitigazioni"]:
            out.append(f"    - [{m['per']}] {m['testo']}" + (f"  -> {m['comando']}"
                                                           if m["comando"] else "") +
                       ("  (automatica con --mitiga)" if m.get("auto") else ""))
    for n in d["note"]:
        out.append(f"  nota: {n}")
    for a in d.get("applicate") or []:
        out.append(f"  applicato: {a}")
    return out


def markdown(res: Result) -> str:
    d = res.to_dict()
    md = [f"# Simulazione: {d['operazione']} di {d['progetto']}", "",
          f"- destinazione: {d['destinazione'] or '-'}",
          f"- indice di fedelta': {d['fedelta']:.0%}", "",
          "| Esito | Elemento | Quanti | Causa |", "|---|---|---|---|"]
    for r in d["righe"]:
        md.append(f"| {r['esito']} | {r['cosa']} | {r['n']} | {r['causa']} |")
    md += ["", "## Mitigazioni", ""]
    md += [f"- **{m['per']}**: {m['testo']}" + (f" (`{m['comando']}`)" if m["comando"] else "")
           for m in d["mitigazioni"]] or ["- nessuna"]
    md += ["", "## Note", ""] + [f"- {n}" for n in d["note"]] + [""]
    return "\r\n".join(md)
