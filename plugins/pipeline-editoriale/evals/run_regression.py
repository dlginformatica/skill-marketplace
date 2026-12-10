#!/usr/bin/env python3
"""run_regression.py — esegue la tabella del test harness (references/13_test_harness.md) e confronta gli exit code.

Uso (dalla radice della skill, Windows o POSIX):
    python evals/run_regression.py            esce 0 se tutti gli esiti coincidono
    python evals/run_regression.py --keep     conserva la cartella di lavoro temporanea (stampata alla fine)

Richiede gli strumenti dichiarati nella scheda 14 (pandoc, un motore PDF, LibreOffice, poppler, tesseract con le lingue
del config). Un controllo con strumento assente FALLISCE, come nel gate: non viene saltato.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
PY = sys.executable
C = "assets/pipeline.config.template.yaml"
F = "evals/fixtures"
W = Path(tempfile.mkdtemp(prefix="pe-reg-"))
state = {"n": 0, "fail": 0, "out": ""}


def expect(want, desc, *cmd):
    """Esegue il comando, confronta l'exit code con quello atteso, conserva l'output per le asserzioni."""
    r = subprocess.run([PY, *map(str, cmd)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    state["out"] = (r.stdout or "") + (r.stderr or "")
    state["n"] += 1
    if r.returncode == want:
        print(f"ok    [{r.returncode}] {desc}")
    else:
        print(f"FAIL  [atteso {want}, ottenuto {r.returncode}] {desc}")
        print("\n".join(state["out"].splitlines()[-5:]))
        state["fail"] += 1


def assert_out(pattern, ok_msg, fail_msg, regex=False):
    hit = re.search(pattern, state["out"], flags=re.M) if regex else (pattern in state["out"])
    if hit:
        print(f"ok    {ok_msg}")
    else:
        print(f"FAIL  {fail_msg}")
        print("\n".join(state["out"].splitlines()[-5:]))
        state["fail"] += 1


def write(path, text):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(text, encoding="utf-8", newline="\n")


def edit(path, fn):
    p = Path(path)
    p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")


def jedit(path, fn):
    p = Path(path)
    v = json.loads(p.read_text(encoding="utf-8"))
    fn(v)
    p.write_text(json.dumps(v, ensure_ascii=False), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    import yaml  # dipendenza già richiesta dagli script

    S = "scripts"
    # --- script singoli sulle fixture -------------------------------------------------------------
    expect(0, "config template valido", f"{S}/validate_config.py", C)
    expect(0, "post buono: limiti canale", f"{S}/check_rendering.py", C, "linkedin_personal", f"{F}/post_buono.md")
    expect(1, "post cattivo: limiti canale", f"{S}/check_rendering.py", C, "linkedin_personal", f"{F}/post_cattivo.md")
    expect(0, "post buono: segnali AI", f"{S}/check_symmetry.py", C, f"{F}/post_buono.md")
    expect(1, "post cattivo: segnali AI", f"{S}/check_symmetry.py", C, f"{F}/post_cattivo.md")
    expect(1, "insight grezzo: anonimizzazione", f"{S}/check_anonymization.py", C, f"{F}/insight_grezzo.md", "--denylist", f"{F}/denylist.txt")
    expect(0, "insight anonimo: anonimizzazione", f"{S}/check_anonymization.py", C, f"{F}/insight_anonimo.md", "--denylist", f"{F}/denylist.txt")
    expect(1, "insight anonimo senza denylist: FAIL", f"{S}/check_anonymization.py", C, f"{F}/insight_anonimo.md")
    t = W / "t.md"
    shutil.copy(f"{F}/documento_tipografia.md", t)
    expect(1, "tipografia --fix: restano i difetti a scelta", f"{S}/check_typography.py", C, t, "--fix")
    edit(t, lambda s: re.sub(r"^## Sezione vuota\n", "", re.sub(r"il fondatore si ferma$", "il fondatore si ferma.", s, flags=re.M), flags=re.M))
    expect(0, "tipografia dopo le scelte: PASS", f"{S}/check_typography.py", C, t)
    expect(0, "render PDF", f"{S}/render_document.py", t, W / "t.pdf")
    expect(0, "verifica OCR del PDF", f"{S}/verify_pdf_ocr.py", C, t, W / "t.pdf")
    expect(0, "render PDF bilingue", f"{S}/render_document.py", f"{F}/nota_bilingue.md", W / "b.pdf")
    expect(0, "verifica OCR ita+eng", f"{S}/verify_pdf_ocr.py", C, f"{F}/nota_bilingue.md", W / "b.pdf")
    expect(0, "render DOCX bilingue", f"{S}/render_document.py", f"{F}/nota_bilingue.md", W / "b.docx")
    expect(0, "verifica DOCX (struttura, testo, resa)", f"{S}/verify_docx.py", C, f"{F}/nota_bilingue.md", W / "b.docx")
    expect(1, "verifica DOCX contro un .md diverso: FAIL", f"{S}/verify_docx.py", C, t, W / "b.docx")

    # --- cartella di contenuto completa (profilo content) ------------------------------------------
    D = W / "proj"
    (D / "c1" / "renderings").mkdir(parents=True)
    (D / "c1" / "lateral").mkdir(parents=True)
    shutil.copy(C, D / "pipeline.config.yaml")
    CC = D / "pipeline.config.yaml"
    c = yaml.safe_load(open("assets/contratto.template.yaml", encoding="utf-8"))
    c["source_ref"] = "Quotidiano economico, 2026-09-08, articolo sulle ferie non godute nelle PMI"
    c["fields"]["trigger"] = "Quasi quattro PMI su dieci non fanno smaltire le ferie ai responsabili"
    c["fields"]["format_channel"] = {"master": "linkedin_personal", "renderings": ["linkedin_personal", "substack_note"]}
    c["ledger"] = []
    yaml.safe_dump(c, open(D / "c1" / "contract.yaml", "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)
    shutil.copy(f"{F}/post_buono.md", D / "c1" / "master.md")
    shutil.copy(f"{F}/post_buono.md", D / "c1" / "renderings" / "linkedin_personal.md")
    write(D / "c1" / "renderings" / "linkedin_personal.comment.md", "Ne parlo nella newsletter: https://esempio.example/newsletter\n")
    write(D / "c1" / "renderings" / "substack_note.md", "Il titolare che non va in ferie da tre anni non è indispensabile: è insostituito. Perché la dipendenza dalle persone è debito strategico: https://esempio.example/ferie\n")
    shutil.copy(f"{F}/insight_anonimo.md", D / "c1" / "lateral" / "insight.md")
    expect(0, "run_gate --stage contract", f"{S}/run_gate.py", CC, D / "c1", "--stage", "contract")
    expect(0, "run_gate --stage master", f"{S}/run_gate.py", CC, D / "c1", "--stage", "master")
    expect(0, "run_gate full con denylist", f"{S}/run_gate.py", CC, D / "c1", "--denylist", f"{F}/denylist.txt")
    expect(1, "run_gate full senza denylist: FAIL", f"{S}/run_gate.py", CC, D / "c1")
    (D / "c1" / "renderings" / "substack_note.md").unlink()
    expect(1, "run_gate: rendering previsto mancante: FAIL", f"{S}/run_gate.py", CC, D / "c1", "--denylist", f"{F}/denylist.txt")

    # --- pantheon -----------------------------------------------------------------------------------
    expect(0, "pantheon prompts", f"{S}/pantheon.py", CC, "prompts", D / "c1", "--round", "1")
    R1 = D / "c1" / "pantheon" / "round-1"
    votes = {
        "strategist": {"thesis": {"vote": "NO", "reason": "riga 1: tesi ovvia"}, "contrast": {"vote": "SI", "reason": "r3"}, "consequence": {"vote": "SI", "reason": "r5"}},
        "voice_editor": {"hook": {"vote": "SI", "reason": "r1"}, "voice": {"vote": "SI", "reason": "r2"}, "closing": {"vote": "SI", "reason": "r9"}, "no_ai_signals": {"vote": "SI", "reason": "ok"}},
        "reader": {"friction": {"vote": "SI", "reason": "r1"}},
        "compliance": {},
    }
    for ex, v in votes.items():
        write(R1 / f"{ex}.votes.json", json.dumps({"expert": ex, "round": 1, "votes": v, "veto": False, "veto_reason": ""}, ensure_ascii=False))
    expect(1, "pantheon tally: NO su thesis → rewrite_partial", f"{S}/pantheon.py", CC, "tally", D / "c1", "--round", "1")
    jedit(R1 / "strategist.votes.json", lambda v: v["votes"].__setitem__("thesis", {"vote": "SI", "reason": "riformulata"}))
    expect(0, "pantheon tally: tutti SI → passa", f"{S}/pantheon.py", CC, "tally", D / "c1", "--round", "1")
    jedit(R1 / "reader.votes.json", lambda v: v["votes"].__setitem__("thesis", {"vote": "NO", "reason": "x"}))
    expect(2, "pantheon tally: voto fuori fuoco → errore", f"{S}/pantheon.py", CC, "tally", D / "c1", "--round", "1")

    def _veto_wrong(v):
        del v["votes"]["thesis"]; v["veto"] = True; v["veto_reason"] = "non ho diritto"
    jedit(R1 / "reader.votes.json", _veto_wrong)
    expect(2, "pantheon tally: veto da esperto senza veto → errore", f"{S}/pantheon.py", CC, "tally", D / "c1", "--round", "1")

    def _missing(v):
        v["veto"] = False; v["veto_reason"] = ""; v["votes"] = {}
    jedit(R1 / "reader.votes.json", _missing)
    expect(2, "pantheon tally: voto assegnato mancante → errore", f"{S}/pantheon.py", CC, "tally", D / "c1", "--round", "1")
    jedit(R1 / "reader.votes.json", lambda v: v.__setitem__("votes", {"friction": {"vote": "SI", "reason": "r1"}}))

    def _veto_ok(v):
        v["veto"] = True; v["veto_reason"] = "cifra non verificata"
    jedit(R1 / "compliance.votes.json", _veto_ok)
    expect(1, "pantheon tally: veto di compliance → rewrite_full", f"{S}/pantheon.py", CC, "tally", D / "c1", "--round", "1")
    assert_out('"route_to": "contract"', "veto instrada a contract", "veto: rotta attesa contract")

    def _unveto(v):
        v["veto"] = False; v["veto_reason"] = ""
    jedit(R1 / "compliance.votes.json", _unveto)
    expect(0, "pantheon tally: round ripristinato → passa", f"{S}/pantheon.py", CC, "tally", D / "c1", "--round", "1")

    # --- coda e memoria -----------------------------------------------------------------------------
    CID = "2026-09-10-debito-strategico-ferie"
    expect(0, "queue enqueue", f"{S}/queue.py", CC, "enqueue", D / "c1", "linkedin_personal", "--now", "2026-09-11T10:00")
    expect(0, "queue status oltre SLA", f"{S}/queue.py", CC, "status", "--now", "2026-09-14T12:00")
    assert_out(r'"over_sla": \[$', "over_sla elencato", "over_sla non elencato", regex=True)
    expect(1, "queue dosage: quota tool_cta esaurita nella finestra dello slot", f"{S}/queue.py", CC, "dosage", "linkedin_personal", "tool", "--now", "2026-09-14T12:00")
    expect(0, "queue dosage: finestra precedente libera", f"{S}/queue.py", CC, "dosage", "linkedin_personal", "tool", "--now", "2026-09-11T12:00")
    expect(1, "queue enqueue ripetuto: rifiutato", f"{S}/queue.py", CC, "enqueue", D / "c1", "linkedin_personal", "--now", "2026-09-11T11:00")
    expect(1, "queue schedule da awaiting_signature: transizione non ammessa", f"{S}/queue.py", CC, "schedule", CID, "linkedin_personal", "2026-09-16T08:30")
    expect(0, "queue sign", f"{S}/queue.py", CC, "sign", CID, "linkedin_personal", "--now", "2026-09-12T09:00")
    expect(0, "queue week", f"{S}/queue.py", CC, "week", "--now", "2026-09-11T12:00")
    expect(0, "memory register", f"{S}/memory.py", CC, "register", D / "c1", "linkedin_personal", "--final", D / "c1" / "renderings" / "linkedin_personal.md")
    expect(0, "memory publish", f"{S}/memory.py", CC, "publish", CID, "linkedin_personal", "2026-09-14")
    expect(0, "memory due: rilevazione scaduta", f"{S}/memory.py", CC, "due", "--today", "2026-09-30")
    assert_out(f'"content_id": "{CID}"', "rilevazione elencata", "memory due vuoto")
    expect(0, "memory perf", f"{S}/memory.py", CC, "perf", CID, "linkedin_personal", "0.071")
    assert_out('"band": "high"', "fascia high", "fascia attesa high")
    expect(0, "memory gap", f"{S}/memory.py", CC, "gap", "--today", "2026-09-30")
    expect(0, "memory suggest", f"{S}/memory.py", CC, "suggest", "--today", "2026-11-20")
    expect(0, "memory weights", f"{S}/memory.py", CC, "weights")
    assert_out("campione insufficiente", "campione insufficiente dichiarato", "campione")
    expect(0, "pantheon tuning-prompts", f"{S}/pantheon.py", CC, "tuning-prompts", W / "tuning")

    # --- profilo documentale: config, slot mensile, gate con PDF+DOCX verificati -------------------
    CD = "assets/pipeline.config.example-document.yaml"
    expect(0, "config profilo documentale valido", f"{S}/validate_config.py", CD)
    D2 = W / "doc"
    (D2 / "c2" / "renderings").mkdir(parents=True)
    (D2 / "lateral").mkdir(parents=True)
    write(D2 / "lateral" / "denylist.txt", "")
    cfg2 = yaml.safe_load(open(CD, encoding="utf-8"))
    for ch in cfg2["channels"]:
        if ch["id"] == "parere":
            ch["limits"]["words_min"] = 300  # la fixture è un parere breve: la soglia reale (1200) resta nel profilo consegnato
    CD2 = D2 / "pipeline.config.yaml"
    yaml.safe_dump(cfg2, open(CD2, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)
    c2 = yaml.safe_load(open("assets/contratto.template.yaml", encoding="utf-8"))
    c2.update({"content_id": "2026-09-11-parere-formazione", "intake_type": "quesito_cliente", "pillar": "imposte_dirette", "voice": "parere_tecnico",
               "source_ids": ["agenzia_entrate"], "source_ref": "Quesito del cliente del 2026-09-09; documenti di prassi in allegato"})
    c2["fields"].update({"trigger": "La società chiede se i costi di formazione 2026 siano deducibili per intero nell'esercizio",
                         "thesis": "I costi di formazione ordinaria sono deducibili per competenza e non capitalizzabili",
                         "contrast": "Un programma pluriennale costoso non è per ciò solo un investimento da ammortizzare",
                         "friction": "Il cliente teme una contestazione sulla competenza",
                         "consequence": {"type": "esposizione", "statement": "Capitalizzare senza un bene identificabile espone a rettifica"},
                         "hook_type": "quesito e risposta breve",
                         "format_channel": {"master": "parere", "renderings": ["parere"]},
                         "closing": "Decisione richiesta: approvazione della deduzione integrale nel bilancio 2026"})
    c2["cta"] = {"decision": "none", "justification": "parere: nessuna CTA"}
    c2["ledger"] = []
    yaml.safe_dump(c2, open(D2 / "c2" / "contract.yaml", "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)
    shutil.copy(f"{F}/parere_bilingue.md", D2 / "c2" / "master.md")
    shutil.copy(f"{F}/parere_bilingue.md", D2 / "c2" / "renderings" / "parere.md")
    expect(1, "gate parere senza PDF e DOCX: FAIL", f"{S}/run_gate.py", CD2, D2 / "c2")
    expect(0, "render parere PDF", f"{S}/render_document.py", D2 / "c2" / "renderings" / "parere.md", D2 / "c2" / "renderings" / "parere.pdf")
    expect(0, "render parere DOCX", f"{S}/render_document.py", D2 / "c2" / "renderings" / "parere.md", D2 / "c2" / "renderings" / "parere.docx")
    expect(0, "gate parere con PDF e DOCX verificati (header RISERVATO, OCR ita+eng)", f"{S}/run_gate.py", CD2, D2 / "c2")
    edit(D2 / "c2" / "renderings" / "parere.md", lambda s: s.replace("| Classificazione | RISERVATO |", "| Classificazione | USO INTERNO |"))
    expect(1, "gate parere: classificazione dell'header diversa dal canale: FAIL", f"{S}/run_gate.py", CD2, D2 / "c2")
    expect(0, "queue enqueue newsletter mensile", f"{S}/queue.py", CD2, "enqueue", D2 / "c2", "newsletter_monthly", "--now", "2026-09-11T10:00")
    assert_out('"proposed_slot": "2026-10-05T08:00"', "slot mensile (giorno 5) proposto", "slot mensile atteso 2026-10-05T08:00")
    expect(0, "validate_config --archive", f"{S}/validate_config.py", CD2, "--archive", "prova regressione")
    if glob.glob(str(D2 / "config-history" / "*-prova_regressione.yaml")):
        print("ok    config archiviato in config-history/")
    else:
        print("FAIL  archivio config assente"); state["fail"] += 1
    expect(0, "build_config_editor (pagina rigenerabile dallo schema)", f"{S}/build_config_editor.py", "--out", W / "editor.html")

    if a.keep:
        print(f"cartella di lavoro conservata: {W}")
    else:
        shutil.rmtree(W, ignore_errors=True)
    print("----")
    print(f"REGRESSIONE: {state['n']} controlli, {state['fail']} falliti")
    return 0 if state["fail"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
