#!/usr/bin/env python3
"""pantheon.py — il gate sul master come procedura, non come verbalizzazione (stazione 04 e 10).

Uso:
    python scripts/pantheon.py <config.yaml> prompts <content_dir> [--round N] [--out <dir>]
        genera un file di prompt PER ESPERTO (isolato: ruolo, fuoco, soli criteri assegnati, master e
        contratto; nessun voto altrui) in <content_dir>/pantheon/round-N/<expert_id>.prompt.md e uno
        schema di risposta <expert_id>.votes.json da compilare. Ogni esperto va eseguito in un
        contesto separato (sub-agente, o conversazione distinta) e deve restituire SOLO il JSON.
    python scripts/pantheon.py <config.yaml> tally <content_dir> [--round N] [--json]
        legge i votes.json del round, applica pass_rule, la regola dei criteri core, i veti, e scrive
        il verdetto con la rotta in <content_dir>/pantheon/round-N/tally.json e la tabella Markdown
        del round in <content_dir>/pantheon/ledger-rounds.md. Esce 0 se il master passa.
    python scripts/pantheon.py <config.yaml> tuning-prompts <out_dir> [--sample file.json]
        prompt isolati per gli esperti del meta-loop (stazione 10) con il campione (da memory.py
        weights/gap) e i soli parametri tunable; le proposte restano un diff da approvare.

Perché così: un solo modello che «interpreta» tutti gli esperti in un colpo produce la media dei
ruoli. Prompt separati + conteggio meccanico rendono i round riproducibili e verificabili: il
ledger registra ciò che gli esperti hanno risposto, non ciò che il redattore ricorda.
Formato di votes.json:
    {"expert": "strategist", "round": 1,
     "votes": {"thesis": {"vote": "SI", "reason": "…cita il punto del testo…"}, "contrast": {"vote": "NO", "reason": "…"}},
     "veto": false, "veto_reason": "",
     "hook_weak": false, "hook_weak_reason": ""}   # hook_weak: solo lo stratega, se l'aggancio («perché ora») non regge
Regole del conteggio: ogni esperto vota su TUTTI i criteri assegnati (voto mancante = errore); un veto da chi non ha
diritto di veto è un errore; verdetti e rotte sono sempre valori di review.verdicts[].id e route_to dello schema;
al tetto (max_round) o senza progresso fra due round (stop_on_no_progress) la rotta la decide il criterio irrisolto:
aggancio debole → discovery; tesi/contrasto/conseguenza → contract; altro core → generate; solo non core → human_gate
(decisione al firmatario). Il ledger dei round è rigenerato a ogni tally: nessuna riga duplicata.
"""
import argparse
import datetime as dt
import json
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


def load(cfg_path):
    return yaml.safe_load(Path(cfg_path).read_text(encoding="utf-8"))


def criteria_map(cfg):
    return {c["id"]: c for c in cfg["review"]["criteria"]}


def cmd_prompts(cfg, a):
    cdir = Path(a.content_dir)
    rnd = a.round
    out = Path(a.out) if a.out else cdir / "pantheon" / f"round-{rnd}"
    out.mkdir(parents=True, exist_ok=True)
    master = (cdir / "master.md").read_text(encoding="utf-8")
    contract = (cdir / "contract.yaml").read_text(encoding="utf-8")
    crit = criteria_map(cfg)
    written = []
    for ex in cfg["gate_master"]["pantheon"]["experts"]:
        own = [crit[c] for c in ex.get("criteria", []) if c in crit]
        lines = [
            f"# Pantheon — round {rnd} — esperto: {ex['role']} (`{ex['id']}`)", "",
            "Sei un membro del pantheon di critica di una pipeline editoriale. Giudichi SOLO dal tuo fuoco e SOLO sui criteri elencati; ignora tutto il resto, anche se noti altri difetti (non è il tuo compito e altri esperti li vedono). Non riscrivi il testo: indichi il difetto e, al più, la direzione della correzione. Non conosci i giudizi degli altri esperti.", "",
            f"**Fuoco:** {ex['focus']}", "",
            "## Criteri su cui devi votare", "",
        ]
        if own:
            for c in own:
                lines.append(f"- `{c['id']}` — {c['label']}{' (core)' if c.get('core') else ''}: {c['test']}")
        else:
            lines.append("- nessun criterio di merito: il tuo compito è solo il veto (sotto).")
        lines += ["", "## Veto", ""]
        if ex.get("veto"):
            lines.append("Hai diritto di veto: se rilevi nel tuo fuoco un difetto che da solo impedisce la pubblicazione (es. dato personale, cifra non verificata, tesi assente), imposta `veto: true` e motiva in una frase. Il veto blocca il round anche se gli altri approvano.")
        else:
            lines.append("Non hai diritto di veto: `veto` resta `false`.")
        if "thesis" in ex.get("criteria", []):
            lines += ["", "## Aggancio", "", "Se giudichi che il «perché ora» del contratto non regga (nessun evento, dato o sviluppo che giustifichi il pezzo adesso), imposta `hook_weak: true` con una frase in `hook_weak_reason`: al tetto dei round il contenuto tornerà alla discovery, non al contratto."]
        lines += ["", "## Contratto editoriale", "", "```yaml", contract.strip(), "```", "", "## Master da giudicare", "", "```markdown", master.strip(), "```", "",
                  "## Risposta", "", "Rispondi SOLO con questo JSON, senza testo prima o dopo. Ogni `reason` cita il punto esatto del testo (una o due frasi).", "",
                  "```json", json.dumps({"expert": ex["id"], "round": rnd, "votes": {c["id"]: {"vote": "SI|NO", "reason": ""} for c in own}, "veto": False, "veto_reason": "", **({"hook_weak": False, "hook_weak_reason": ""} if "thesis" in ex.get("criteria", []) else {})}, ensure_ascii=False, indent=2), "```"]
        p = out / f"{ex['id']}.prompt.md"
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        written.append(str(p))
    return {"round": rnd, "prompts": written, "next": f"eseguire ogni prompt in un contesto separato, salvare le risposte come {out}/<expert_id>.votes.json, poi `tally`"}


def cmd_tally(cfg, a):
    cdir = Path(a.content_dir)
    rnd = a.round
    rdir = cdir / "pantheon" / f"round-{rnd}"
    pan = cfg["gate_master"]["pantheon"]
    crit = criteria_map(cfg)
    experts = {e["id"]: e for e in pan["experts"]}
    votes_files = sorted(rdir.glob("*.votes.json")) if rdir.exists() else []
    missing = [e for e in experts if not (rdir / f"{e}.votes.json").exists()]
    if missing:
        return {"error": f"mancano i voti di: {', '.join(missing)} — il round non si chiude senza tutti gli esperti"}, 2
    per_criterion = {cid: [] for cid in crit}
    vetoes, rows, hook_weak = [], [], False
    for vf in votes_files:
        v = json.loads(vf.read_text(encoding="utf-8"))
        ex = experts.get(v.get("expert"))
        if not ex:
            return {"error": f"{vf.name}: esperto sconosciuto"}, 2
        if v.get("round") != rnd:
            return {"error": f"{vf.name}: round {v.get('round')} nel file, atteso {rnd}"}, 2
        allowed = list(ex.get("criteria", []))
        missing_votes = [c for c in allowed if c not in (v.get("votes") or {})]
        if missing_votes:
            return {"error": f"{vf.name}: voti mancanti sui criteri assegnati {missing_votes} — un esperto vota su tutti i suoi criteri"}, 2
        for cid, vote in (v.get("votes") or {}).items():
            if cid not in allowed:
                return {"error": f"{vf.name}: voto su '{cid}' non assegnato a questo esperto (fuoco violato)"}, 2
            val = str(vote.get("vote", "")).upper().replace("Ì", "I")
            if val not in ("SI", "NO"):
                return {"error": f"{vf.name}: voto '{vote.get('vote')}' su '{cid}' non è SI/NO"}, 2
            if not (vote.get("reason") or "").strip():
                return {"error": f"{vf.name}: motivazione vuota su '{cid}'"}, 2
            per_criterion[cid].append((v["expert"], val == "SI", vote["reason"]))
            rows.append((rnd, v["expert"], cid, val, vote["reason"]))
        if v.get("veto") and not ex.get("veto"):
            return {"error": f"{vf.name}: veto espresso da un esperto senza diritto di veto (fuoco violato)"}, 2
        if v.get("veto"):
            if not (v.get("veto_reason") or "").strip():
                return {"error": f"{vf.name}: veto senza motivazione"}, 2
            vetoes.append((v["expert"], v["veto_reason"]))
            rows.append((rnd, v["expert"], "VETO", "NO", v["veto_reason"]))
        elif ex.get("veto"):
            rows.append((rnd, v["expert"], "VETO", "SI", "nessun veto"))
        if v.get("hook_weak"):
            hook_weak = True
            rows.append((rnd, v["expert"], "AGGANCIO", "NO", v.get("hook_weak_reason") or "aggancio debole segnalato"))
    rule = pan.get("pass_rule", "all_criteria")
    failed, unvoted = [], []
    for cid, votes in per_criterion.items():
        if not votes:
            unvoted.append(cid)
            continue
        yes = sum(1 for _, ok, _ in votes if ok)
        if crit[cid].get("core") or rule == "all_criteria":
            ok = yes == len(votes)
        else:  # majority / weighted (weighted senza pesi nello schema = majority)
            ok = yes * 2 > len(votes)
        if not ok:
            failed.append(cid)
    core_failed = [c for c in failed if crit[c].get("core")]
    passed = not failed and not vetoes
    # verdetti e rotte: sempre valori di review.verdicts[].id e route_to dello schema
    routes = {x["id"]: x["route_to"] for x in cfg["review"]["verdicts"]}
    min_core = cfg["review"]["thresholds"]["missing_core_min_verdict"]
    if passed:
        verdict, route = "approve_ready", "render"   # al gate 04 «pronto» significa: si passa al rendering
    elif vetoes:
        verdict, route = "rewrite_full", "contract"   # il veto rimanda al contratto; se il dato viene dal laterale, la scheda 04 manda a 09
    elif core_failed:
        verdict, route = min_core, routes.get(min_core, "generate")
    else:
        verdict, route = "polish", "render"
    # tetto e assenza di progresso
    prev = rdir.parent / f"round-{rnd - 1}" / "tally.json"
    prev_failed = json.loads(prev.read_text(encoding="utf-8")).get("failed_criteria") if prev.exists() else None
    no_progress = bool(pan.get("stop_on_no_progress", True)) and prev_failed is not None and not passed and set(prev_failed) == set(failed)
    at_cap = (rnd >= pan["max_round"] or no_progress) and not passed
    blocker = False
    if at_cap:
        if hook_weak:
            verdict, route = "rewrite_full", "discovery"
        elif any(c in core_failed for c in ("thesis", "contrast", "consequence")):
            verdict, route = "rewrite_full", "contract"
        elif core_failed:
            verdict, route = "rewrite_partial", "generate"
        else:
            blocker = True  # solo criteri non core irrisolti al tetto: decide il firmatario
            verdict, route = "polish", "human_gate"
    result = {"round": rnd, "passed": passed, "status": "gate_master_passed" if passed else "returned", "verdict": verdict, "route_to": route,
              "failed_criteria": failed, "core_failed": core_failed, "unvoted_criteria": unvoted, "vetoes": vetoes, "hook_weak": hook_weak,
              "at_max_round": rnd >= pan["max_round"], "no_progress": no_progress, "blocker_for_signatory": blocker, "pass_rule": rule,
              "note": "i criteri non assegnati ad alcun esperto (unvoted) sono giudicati in 06/07" if unvoted else ""}
    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / "tally.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (rdir / "rows.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    # il ledger dei round è rigenerato da tutti i round: rilanciare tally non duplica righe
    ledger = cdir / "pantheon" / "ledger-rounds.md"
    out = ["# Ledger dei round del gate sul master", "", "| Round | Esperto | Criterio | Voto | Motivazione |", "|---|---|---|---|---|"]
    for rd in sorted(cdir.glob("pantheon/round-*"), key=lambda p: int(p.name.split("-")[1])):
        rj, tj = rd / "rows.json", rd / "tally.json"
        if not tj.exists():
            continue
        t = json.loads(tj.read_text(encoding="utf-8"))
        for r in (json.loads(rj.read_text(encoding="utf-8")) if rj.exists() else []):
            out.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {str(r[4]).replace('|', '/')} |")
        out.append(f"| {t['round']} | — | ESITO | {'PASSA' if t['passed'] else t['verdict']} | rotta {t['route_to']}; criteri falliti: {', '.join(t['failed_criteria']) or 'nessuno'}{'; tetto raggiunto' if t.get('at_max_round') and not t['passed'] else ''}{'; nessun progresso' if t.get('no_progress') else ''}{'; decisione al firmatario' if t.get('blocker_for_signatory') else ''} |")
    ledger.write_text("\n".join(out) + "\n", encoding="utf-8")
    return result, (0 if passed else 1)


def cmd_tuning_prompts(cfg, a):
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    sample = Path(a.sample).read_text(encoding="utf-8") if a.sample else "(nessun campione fornito: eseguire `memory.py weights` e `memory.py gap` e passare il file con --sample)"
    pl = cfg["parameters_loop"]
    written = []
    for ex in pl["experts"]:
        lines = [f"# Meta-loop dei parametri — esperto: {ex['role']} (`{ex['id']}`)", "",
                 f"**Fuoco:** {ex['focus']}", "",
                 f"Vincoli: puoi proporre modifiche SOLO ai percorsi tunable elencati; ogni variazione numerica ≤ {pl.get('max_change_per_round', 0.2) * 100:.0f}% del valore attuale; nessuna proposta con meno di {pl.get('min_sample', 5)} casi a supporto; le proposte sono un diff da approvare, non un nuovo config; non conosci le proposte degli altri esperti.", "",
                 "## Percorsi tunable", ""] + [f"- `{t}`" for t in pl["tunable"]] + ["", "## Campione", "", "```json", sample.strip(), "```", "",
                 "## Risposta", "", "Solo JSON: `{\"expert\": \"" + ex["id"] + "\", \"observations\": [{\"path\": \"…\", \"current\": …, \"proposed\": …, \"n\": …, \"reason\": \"…\"}], \"objections\": [\"…\"], \"veto_on\": [\"path…\"]}`"]
        p = out / f"{ex['id']}.prompt.md"
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        written.append(str(p))
    return {"prompts": written, "next": "eseguire ogni prompt in contesto separato; unire le osservazioni; applicare il diff a una copia del config; validate_config.py; approvazione umana; tuning-log.md"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prompts"); p.add_argument("content_dir"); p.add_argument("--round", type=int, default=1); p.add_argument("--out")
    p = sub.add_parser("tally"); p.add_argument("content_dir"); p.add_argument("--round", type=int, default=1); p.add_argument("--json", action="store_true")
    p = sub.add_parser("tuning-prompts"); p.add_argument("out_dir"); p.add_argument("--sample")
    a = ap.parse_args()
    cfg = load(a.config)
    if a.cmd == "prompts":
        out, code = cmd_prompts(cfg, a), 0
    elif a.cmd == "tally":
        out, code = cmd_tally(cfg, a)
    else:
        out, code = cmd_tuning_prompts(cfg, a), 0
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
