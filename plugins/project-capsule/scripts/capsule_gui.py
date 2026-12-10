# -*- coding: utf-8 -*-
"""
capsule_gui.py — GUI desktop della skill project-capsule — v. file VERSION.

Interfaccia grafica per tutte le attivita' della skill, in tkinter (libreria
standard di Python su Windows, macOS e Linux: nessuna dipendenza esterna).

Una scheda per attivita': Cattura, Ripristino, Migrazione, Merge, Ambiente
(inventory / backup / restore), Sync. Ogni scheda espone i campi del
rispettivo comando con selettori di file e cartelle; i pulsanti «Prova a
secco» e «Applica» (o «Esegui» dove il dry-run non esiste) lanciano gli
script ufficiali in un processo separato e ne mostrano l'output live nel
pannello di log, con l'exit code finale. La GUI non aggira mai i dry-run:
«Applica» aggiunge esattamente il flag --apply documentato.

Barra strumenti: apertura nel browser del Configuratore, del viewer di una
capsula scelta (estrazione temporanea di CAPSULE_VIEWER.html) e del Manuale.

Avvio:
    python capsule_gui.py

La costruzione dei comandi e' separata dalla grafica (build_command) ed e'
testabile senza display. Se tkinter manca (Linux minimale: installare
python3-tk), la GUI termina con un messaggio chiaro, exit 2.
"""

from __future__ import annotations

import json
import os
import queue
import re
import socket
import subprocess
import sys
import tempfile
import threading
import webbrowser
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS = SCRIPT_DIR.parent / "assets"
MANUAL = SCRIPT_DIR.parent / "MANUALE.md"

# Modelli Claude noti per i menu' della migrazione (elenco indicativo alla
# data della release: i campi restano editabili per i modelli futuri).
KNOWN_MODELS = [
    "claude-fable-5", "claude-opus-4-8", "claude-opus-4-1",
    "claude-sonnet-4-6", "claude-sonnet-4-5", "claude-haiku-4-5",
]

# --------------------------------------------------------------------------- #
# Definizione dichiarativa delle schede.
# Tipi di campo: dir, file, savedir, text, choice:<a|b|c>, check, int
# req=True -> obbligatorio. flag: nome del flag CLI ('' = posizionale n/a).
# --------------------------------------------------------------------------- #
TABS: List[Dict[str, Any]] = [
    {
        "id": "capture", "title": "Cattura", "script": "capture.py",
        "dry": None, "run_label": "Esegui cattura",
        "help": "Fotografa un progetto in una capsula .zip verificabile.",
        "fields": [
            ("project", "Cartella del progetto", "dir", True, "--project"),
            ("out", "Cartella di destinazione della capsula", "dir", True, "--out"),
            ("profile", "Profilo", "choice:backup-completo|trasporto-leggero|solo-governo|inventario", False, "--profile"),
            ("config", "capsule.config.json (facoltativo)", "file", False, "--config"),
            ("context", "Contesto di sessione context.json (facoltativo)", "file", False, "--context"),
            ("components", "Componenti components.json (facoltativo)", "file", False, "--components"),
            ("name", "Nome simbolico (facoltativo)", "text", False, "--name"),
            ("no_viewer", "Escludi il viewer HTML dal bundle", "check", False, "--no-viewer"),
        ],
    },
    {
        "id": "restore", "title": "Ripristino", "script": "restore.py",
        "dry": "--apply", "run_label": None,
        "help": "Riporta una capsula in una cartella, con verifica hash e backup.",
        "fields": [
            ("capsule", "Capsula .zip", "file", True, "--capsule"),
            ("target", "Cartella di destinazione", "dir", True, "--target"),
            ("select", "Ripristino selettivo: glob separati da spazio (facolt.)", "text", False, "--select*"),
            ("role", "Solo ruoli (es. governance code) (facolt.)", "text", False, "--role*"),
            ("install_skills", "Installa le skill incorporate in… (cartella skill)", "dir", False, "--install-skills"),
            ("overwrite", "Sovrascrivi i file diversi (con backup)", "check", False, "--overwrite"),
            ("no_components", "Non estrarre i componenti", "check", False, "--no-components"),
            ("no_backup", "Disattiva il backup (sconsigliato)", "check", False, "--no-backup"),
        ],
    },
    {
        "id": "migrate", "title": "Migrazione modello", "script": "migrate.py",
        "dry": "--apply", "run_label": None,
        "help": "Rigenera un progetto con un altro modello: rinomina a suffissi "
                "nome.modello e protocollo di rigenerazione.",
        "fields": [
            ("project", "Cartella del progetto", "dir", True, "--project"),
            ("old_model", "Modello d'origine", "model", True, "--old-model"),
            ("new_model", "Modello di destinazione", "model", True, "--new-model"),
            ("transcript", "Trascrizione integrale transcript.md", "file", False, "--transcript"),
            ("elements", "Elementi conversazione elements.json", "file", False, "--elements"),
            ("context", "Contesto di sessione (facoltativo)", "file", False, "--context"),
            ("profile", "Profilo capsula", "choice:backup-completo|trasporto-leggero|solo-governo|inventario", False, "--profile"),
        ],
    },
    {
        "id": "merge", "title": "Merge", "script": "merge.py",
        "dry": "--apply", "run_label": None,
        "help": "Fonde 2-3 progetti o capsule in un progetto unico; i conflitti "
                "si risolvono con merge-resolutions.json.",
        "fields": [
            ("source1", "Sorgente 1 (cartella o capsula .zip)", "file_or_dir", True, "--source"),
            ("source2", "Sorgente 2 (cartella o capsula .zip)", "file_or_dir", True, "--source"),
            ("source3", "Sorgente 3 (facoltativa)", "file_or_dir", False, "--source"),
            ("target", "Cartella del progetto unito (nuova o vuota)", "dir", True, "--target"),
            ("strategy", "Strategia conflitti", "choice:manual|newest|priority", False, "--strategy"),
            ("resolve", "merge-resolutions.json (per strategia manual)", "file", False, "--resolve"),
            ("plan_out", "Salva merge-conflicts.json in… (dry-run)", "savefile", False, "--plan-out"),
            ("archive_sources", "Archivia le sorgenti in capsule", "check", False, "--archive-sources"),
            ("delete_sources", "ELIMINA le sorgenti (prima archiviate)", "check", False, "--delete-sources"),
        ],
    },
    {
        "id": "preflight", "title": "Preflight", "script": "preflight.py",
        "dry": None, "run_label": "Esegui preflight",
        "help": "Verifica preventiva PRIMA del ripristino: integrita', hash, "
                "spazio disco, conflitti, percorsi. Verdetto GO / NO-GO.",
        "fields": [
            ("capsule", "Capsula .zip (progetto o ambiente)", "file", True, "--capsule"),
            ("target", "Destinazione prevista", "dir", True, "--target"),
            ("report", "Salva rapporto in… (facoltativo)", "savefile", False, "--report"),
        ],
    },
    {
        "id": "export", "title": "Esporta skill/plugin", "script": "export_skill.py",
        "dry": None, "run_label": "Valida ed esporta", "skill_picker": "export",
        "help": "Valida skill o plugin e li impacchetta in zip installabili "
                "dalla GUI di Cowork. Rileva le skill installate e spunta "
                "quelle da esportare, oppure indica una cartella a mano.",
        "fields": [
            ("source", "Cartella di una skill/plugin (in aggiunta alle spuntate)", "dir", False, "--source"),
            ("out", "Cartella di destinazione del pacchetto", "dir", True, "--out"),
            ("name", "Nome pacchetto (default: dal frontmatter)", "text", False, "--name"),
            ("kind", "Tipo", "choice:auto|skill|plugin", False, "--kind"),
            ("also_skill", "Produci anche il gemello .skill", "check", False, "--also-skill"),
        ],
    },
    {
        "id": "env_backup", "title": "Ambiente: backup", "script": "claude_env.py",
        "dry": None, "run_label": "Esegui backup ambiente", "subcmd": "backup",
        "skill_picker": "backup",
        "help": "Capsula RISERVATA dell'ambiente Claude (config, skill, progetti "
                "dichiarati). Prima di sigillare, usare Inventario.",
        "fields": [
            ("out", "Cartella di destinazione", "dir", True, "--out"),
            ("roots_file", "roots.json (radici di progetto)", "file", False, "--roots-file"),
            ("map", "Mappa d'ambiente alternativa (facolt.)", "file", False, "--map"),
            ("name", "Nome macchina (default: hostname)", "text", False, "--name"),
        ],
        "extra_buttons": [("Inventario (anteprima)", "inventory")],
    },
    {
        "id": "env_restore", "title": "Ambiente: restore", "script": "claude_env.py",
        "dry": "--apply", "run_label": None, "subcmd": "restore",
        "help": "Ricrea l'ambiente su questo computer; genera la checklist dei "
                "passi manuali (app, login, ri-approvazioni).",
        "fields": [
            ("env_capsule", "Capsula d'ambiente ENV_CAPSULE_*.zip", "file", True, "--env-capsule"),
            ("projects_dir", "Cartella base per i progetti", "dir", False, "--projects-dir"),
            ("map", "Mappa d'ambiente alternativa (facolt.)", "file", False, "--map"),
            ("overwrite", "Sovrascrivi i file diversi (con backup)", "check", False, "--overwrite"),
        ],
    },
    {
        "id": "sync", "title": "Sync", "script": "claude_env.py",
        "dry": "--apply", "run_label": None, "subcmd": "sync",
        "help": "Sincronizza le radici dichiarate fra piu' computer via cartella "
                "di trasporto. Conflitti senza perdita (.__conflict-*).",
        "fields": [
            ("transport", "Cartella di trasporto", "dir", True, "--transport"),
            ("machine", "Nome di questo computer", "text", True, "--machine"),
            ("roots_file", "roots.json (radici da sincronizzare)", "file", True, "--roots-file"),
            ("set", "Nome del set (default: default)", "text", False, "--set"),
        ],
    },
]


# --------------------------------------------------------------------------- #
# Costruzione comandi (pura, testabile senza display)
# --------------------------------------------------------------------------- #
def build_command(tab: Dict[str, Any], values: Dict[str, Any],
                  apply_flag: bool, subcmd_override: Optional[str] = None
                  ) -> Tuple[List[str], List[str]]:
    """
    Ritorna (argv, errori). argv NON include l'interprete: parte dallo script.
    I flag '--x*' sono multi-valore (split su spazio). I check aggiungono il
    flag solo se spuntati. Campi obbligatori vuoti -> errori.
    """
    errors: List[str] = []
    argv: List[str] = [tab["script"]]
    sub = subcmd_override or tab.get("subcmd")
    if sub:
        argv.append(sub)
    for key, label, ftype, required, flag in tab["fields"]:
        raw = values.get(key)
        val = ("" if raw is None else str(raw)).strip()
        if ftype == "check":
            if raw in (True, "1", 1, "true"):
                argv.append(flag)
            continue
        if not val:
            if required and not (subcmd_override == "inventory"):
                errors.append(f"campo obbligatorio mancante: {label}")
            continue
        if subcmd_override == "inventory" and flag not in ("--roots-file", "--map"):
            continue  # l'anteprima inventario usa solo mappa e radici
        if flag.endswith("*"):
            argv.append(flag[:-1])
            argv.extend(val.split())
        else:
            argv.extend([flag, val])
    if apply_flag and tab.get("dry"):
        argv.append(tab["dry"])
    return argv, errors


def autofill(tab_id: str, key: str, values: Dict[str, Any]) -> Dict[str, str]:
    """
    Auto-compilazione dei campi VUOTI quando l'utente sceglie una cartella o
    una capsula. Pura e testabile senza display; non sovrascrive mai cio'
    che l'utente ha gia' inserito.
    """
    upd: Dict[str, str] = {}

    def empty(k: str) -> bool:
        return not str(values.get(k) or "").strip()

    try:
        if tab_id == "capture" and key == "project":
            p = Path(str(values.get("project") or ""))
            if p.is_dir():
                if empty("out"):
                    upd["out"] = str(p.parent)
                if empty("name"):
                    upd["name"] = p.name
                for k, fn in (("config", "capsule.config.json"),
                              ("context", "context.json"),
                              ("components", "components.json")):
                    if empty(k) and (p / fn).is_file():
                        upd[k] = str(p / fn)

        elif tab_id == "migrate" and key == "project":
            p = Path(str(values.get("project") or ""))
            if p.is_dir():
                for k, fn in (("transcript", "transcript.md"),
                              ("elements", "elements.json"),
                              ("context", "context.json")):
                    if empty(k):
                        for cand in (p / fn, p.parent / fn):
                            if cand.is_file():
                                upd[k] = str(cand)
                                break
                if empty("old_model"):
                    rep = p / "MIGRATION_REPORT.md"
                    if rep.is_file():
                        m = re.search(r"Modello di destinazione:\s*(\S+)",
                                      rep.read_text(encoding="utf-8",
                                                    errors="replace"))
                        if m:
                            upd["old_model"] = m.group(1)
                    if "old_model" not in upd:
                        sibs = {d.name[len(p.name) + 1:]
                                for d in p.parent.iterdir()
                                if d.is_dir() and d.name.startswith(p.name + ".")}
                        if len(sibs) == 1:
                            upd["old_model"] = next(iter(sibs))

        elif tab_id in ("restore", "preflight") and key == "capsule":
            z = Path(str(values.get("capsule") or ""))
            if z.is_file() and empty("target"):
                with zipfile.ZipFile(z) as zf:
                    names = set(zf.namelist())
                    if "CAPSULE_MANIFEST.json" in names:
                        man = json.loads(zf.read("CAPSULE_MANIFEST.json"))
                        nm = (man.get("source") or {}).get("project_name")
                        if nm:
                            safe = "".join(ch if ch.isalnum() or ch in "-_."
                                           else "_" for ch in nm)
                            upd["target"] = str(z.parent / safe)
    except (OSError, ValueError, zipfile.BadZipFile):
        pass
    return upd


# --------------------------------------------------------------------------- #
# GUI
# --------------------------------------------------------------------------- #
def run_gui() -> int:  # pragma: no cover - richiede display
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
    except ImportError:
        print("[errore] tkinter non disponibile. Su Linux: installare il "
              "pacchetto python3-tk (es. sudo apt install python3-tk).",
              file=sys.stderr)
        return 2

    root = tk.Tk()
    root.title("project-capsule — cabina di comando")
    root.geometry("980x720")
    root.minsize(840, 600)

    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")

    # --- barra strumenti -----------------------------------------------------
    toolbar = ttk.Frame(root, padding=(8, 6))
    toolbar.pack(fill="x")

    def open_configurator() -> None:
        page = ASSETS / "configurator.html"
        if page.is_file():
            webbrowser.open(page.as_uri())
        else:
            messagebox.showerror("project-capsule", f"Non trovato: {page}")

    def open_viewer() -> None:
        zpath = filedialog.askopenfilename(
            title="Scegli una capsula .zip", filetypes=[("Capsule", "*.zip")])
        if not zpath:
            return
        try:
            with zipfile.ZipFile(zpath) as zf:
                if "CAPSULE_VIEWER.html" not in zf.namelist():
                    messagebox.showwarning(
                        "project-capsule",
                        "Questa capsula non incorpora il viewer "
                        "(creata con viewer disattivato o capsula d'ambiente).")
                    return
                tmp = Path(tempfile.mkdtemp(prefix="pc-viewer-"))
                zf.extract("CAPSULE_VIEWER.html", tmp)
            webbrowser.open((tmp / "CAPSULE_VIEWER.html").as_uri())
        except zipfile.BadZipFile:
            messagebox.showerror("project-capsule", "File .zip non valido.")

    def open_manual() -> None:
        if MANUAL.is_file():
            webbrowser.open(MANUAL.as_uri())
        else:
            messagebox.showerror("project-capsule", f"Non trovato: {MANUAL}")

    def do_upgrade() -> None:
        try:
            proc = subprocess.run(
                [sys.executable, str(SCRIPT_DIR / "upgrade.py")],
                capture_output=True, text=True, encoding="utf-8",
                errors="replace", cwd=str(SCRIPT_DIR), timeout=30)
        except (OSError, subprocess.SubprocessError) as e:
            messagebox.showerror("Aggiornamento", f"Controllo fallito: {e}")
            return
        info = dict(re.findall(r"^([A-Z_]+)=(.*)$", proc.stdout, re.M))
        cur, latest = info.get("CURRENT", "?"), info.get("LATEST", "?")
        if proc.returncode == 0:
            messagebox.showinfo("Aggiornamento",
                                f"Sei gia' alla release piu' recente ({cur}).")
            return
        if proc.returncode != 10:
            messagebox.showerror("Aggiornamento",
                                 proc.stdout + "\n" + proc.stderr)
            return
        if not messagebox.askyesno(
                "Aggiornamento disponibile",
                f"Versione in esecuzione: {cur}\nRelease piu' recente: {latest}\n\n"
                "Aprire la cartella della nuova release (zip pronto per\n"
                "Impostazioni → Capabilities) e riavviare la cabina di\n"
                "comando dalla versione nuova?"):
            return
        subprocess.run([sys.executable, str(SCRIPT_DIR / "upgrade.py"),
                        "--apply"], capture_output=True, cwd=str(SCRIPT_DIR))
        new_gui = info.get("LATEST_GUI", "")
        if new_gui and Path(new_gui).is_file():
            subprocess.Popen([sys.executable, new_gui],
                             cwd=str(Path(new_gui).parent))
            root.destroy()
        else:
            messagebox.showwarning(
                "Aggiornamento",
                "Cartella aperta. GUI della nuova release non trovata: "
                "riavviarla manualmente dopo l'installazione.")

    ttk.Button(toolbar, text="Aggiorna…", command=do_upgrade).pack(side="left", padx=(0, 6))
    ttk.Button(toolbar, text="Configuratore", command=open_configurator).pack(side="left")
    ttk.Button(toolbar, text="Apri viewer di una capsula…", command=open_viewer).pack(side="left", padx=6)
    ttk.Button(toolbar, text="Manuale", command=open_manual).pack(side="left")
    ttk.Label(toolbar, text="Le esecuzioni partono in prova a secco dove previsto: "
                            "«Applica» aggiunge --apply.",
              foreground="#777").pack(side="right")

    # --- notebook ------------------------------------------------------------
    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True, padx=8, pady=(0, 4))

    # --- log -----------------------------------------------------------------
    log_frame = ttk.LabelFrame(root, text="Log", padding=4)
    log_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
    log = tk.Text(log_frame, height=12, wrap="word", state="disabled",
                  font=("Consolas", 9))
    log_scroll = ttk.Scrollbar(log_frame, command=log.yview)
    log.configure(yscrollcommand=log_scroll.set)
    log_scroll.pack(side="right", fill="y")
    log.pack(fill="both", expand=True)

    out_q: "queue.Queue[str]" = queue.Queue()

    def log_write(text: str) -> None:
        log.configure(state="normal")
        log.insert("end", text)
        log.see("end")
        log.configure(state="disabled")

    def pump() -> None:
        try:
            while True:
                log_write(out_q.get_nowait())
        except queue.Empty:
            pass
        root.after(120, pump)

    running = {"busy": False}

    def execute(argv: List[str]) -> None:
        if running["busy"]:
            messagebox.showwarning("project-capsule",
                                   "Un'esecuzione e' gia' in corso: attendere.")
            return
        running["busy"] = True
        cmd = [sys.executable, *argv]
        out_q.put("\n$ " + " ".join(f'"{a}"' if " " in a else a for a in cmd) + "\n")

        def worker() -> None:
            try:
                proc = subprocess.Popen(
                    cmd, cwd=str(SCRIPT_DIR), stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                    errors="replace", bufsize=1)
                assert proc.stdout is not None
                for line in proc.stdout:
                    out_q.put(line)
                rc = proc.wait()
                out_q.put(f"[exit {rc}] "
                          f"{'OK' if rc == 0 else 'ATTENZIONE: vedere sopra'}\n")
            except OSError as e:
                out_q.put(f"[errore di esecuzione] {e}\n")
            finally:
                running["busy"] = False

        threading.Thread(target=worker, daemon=True).start()

    # --- schede --------------------------------------------------------------
    for tab in TABS:
        frame = ttk.Frame(nb, padding=10)
        nb.add(frame, text=tab["title"])
        ttk.Label(frame, text=tab["help"], wraplength=900,
                  foreground="#555").grid(row=0, column=0, columnspan=3,
                                          sticky="w", pady=(0, 8))
        vars_: Dict[str, Any] = {}
        r = 1
        for key, label, ftype, required, _flag in tab["fields"]:
            if ftype == "check":
                v = tk.BooleanVar(value=False)
                vars_[key] = v
                ttk.Checkbutton(frame, text=label, variable=v).grid(
                    row=r, column=0, columnspan=3, sticky="w", pady=2)
                r += 1
                continue
            ttk.Label(frame, text=label + (" *" if required else "")).grid(
                row=r, column=0, sticky="w", pady=2)
            v = tk.StringVar()
            vars_[key] = v
            if ftype == "model":
                box = ttk.Combobox(frame, textvariable=v, values=KNOWN_MODELS,
                                   width=42)  # editabile: modelli futuri a mano
                box.grid(row=r, column=1, sticky="we", padx=6)
            elif ftype.startswith("choice:"):
                opts = ftype.split(":", 1)[1].split("|")
                box = ttk.Combobox(frame, textvariable=v, values=opts,
                                   state="readonly", width=42)
                box.grid(row=r, column=1, sticky="we", padx=6)
            else:
                ttk.Entry(frame, textvariable=v, width=62).grid(
                    row=r, column=1, sticky="we", padx=6)
                if ftype in ("dir", "file", "file_or_dir", "savefile"):
                    def make_picker(var=v, kind=ftype, fkey=key, t=tab,
                                    vs=vars_):
                        def pick():
                            if kind == "dir":
                                p = filedialog.askdirectory()
                            elif kind == "savefile":
                                p = filedialog.asksaveasfilename(
                                    defaultextension=".json")
                            elif kind == "file_or_dir":
                                p = filedialog.askopenfilename() or \
                                    filedialog.askdirectory(
                                        title="…oppure scegli una cartella")
                            else:
                                p = filedialog.askopenfilename()
                            if p:
                                var.set(p)
                                # auto-compilazione dei campi vuoti correlati
                                vals = {k: (w.get() if hasattr(w, "get") else w)
                                        for k, w in vs.items()}
                                for uk, uv in autofill(t["id"], fkey,
                                                       vals).items():
                                    if uk in vs and not str(
                                            vs[uk].get()).strip():
                                        vs[uk].set(uv)
                        return pick
                    ttk.Button(frame, text="Sfoglia…",
                               command=make_picker()).grid(row=r, column=2)
            r += 1
        if tab["id"] == "sync" and not vars_["machine"].get():
            vars_["machine"].set(socket.gethostname())
        frame.columnconfigure(1, weight=1)

        # ---- selettore delle skill installate (export e backup ambiente) ----
        picker_mode = tab.get("skill_picker")
        if picker_mode:
            pframe = ttk.LabelFrame(frame, text="Skill installate — un clic "
                                                 "sulla riga per spuntare/togliere",
                                    padding=6)
            pframe.grid(row=r, column=0, columnspan=3, sticky="we", pady=(8, 0))
            r += 1
            tv = ttk.Treeview(pframe, columns=("skill", "origine"),
                              show="headings", height=8, selectmode="none")
            tv.heading("skill", text="Skill")
            tv.heading("origine", text="Origine")
            tv.column("skill", width=260, anchor="w")
            tv.column("origine", width=170, anchor="w")
            tv.tag_configure("sel", background="#cfe8cf")
            sb = ttk.Scrollbar(pframe, command=tv.yview)
            tv.configure(yscrollcommand=sb.set)
            tv.grid(row=0, column=0, columnspan=3, sticky="we")
            sb.grid(row=0, column=3, sticky="ns")
            count_var = tk.StringVar(value="Nessuna skill rilevata: premi "
                                           "«Rileva skill installate».")
            ttk.Label(pframe, textvariable=count_var,
                      foreground="#555").grid(row=2, column=0, columnspan=3,
                                              sticky="w", pady=(4, 0))
            item_info: Dict[str, Tuple[str, str]] = {}   # iid -> (nome, percorso)
            checked: Dict[str, bool] = {}

            def origin_label(path: str) -> str:
                low = path.replace("\\", "/").lower()
                if "skill-installate" in low:
                    return "Specchio progetto"
                if "/.claude/skills" in low:
                    return "Claude Code"
                if "/.agents/" in low:
                    return "CLI skills"
                return "Cartella indicata"

            def refresh_count() -> None:
                tot = len(item_info)
                sel = sum(1 for v in checked.values() if v)
                count_var.set(f"{tot} skill rilevate — {sel} selezionate" if tot
                              else "Nessuna skill rilevata: premi "
                                   "«Rileva skill installate».")

            def set_checked(iid: str, value: bool) -> None:
                checked[iid] = value
                name, _ = item_info[iid]
                tv.item(iid, values=(("☑ " if value else "☐ ") + name,
                                     tv.set(iid, "origine")),
                        tags=("sel",) if value else ())
                refresh_count()

            def on_click(event, t=None):
                iid = tv.identify_row(event.y)
                if iid in item_info:
                    set_checked(iid, not checked.get(iid, False))
                return "break"
            tv.bind("<Button-1>", on_click)

            def on_motion_log(event):
                iid = tv.identify_row(event.y)
                if iid in item_info:
                    tv.configure(cursor="hand2")
                else:
                    tv.configure(cursor="")
            tv.bind("<Motion>", on_motion_log)
            pframe.columnconfigure(0, weight=1)
            extra_dir = tk.StringVar()
            # (campo cartella aggiuntiva sotto la tabella)
            ttk.Entry(pframe, textvariable=extra_dir, width=44).grid(
                row=1, column=0, sticky="we", pady=(6, 0))
            def pick_extra(var=extra_dir):
                p = filedialog.askdirectory(
                    title="Cartella aggiuntiva in cui cercare skill")
                if p:
                    var.set(p)
            ttk.Button(pframe, text="Sfoglia…", command=pick_extra).grid(
                row=1, column=1, padx=4, pady=(6, 0))

            def detect_skills(extra=extra_dir):
                argv = [str(SCRIPT_DIR / "export_skill.py"), "--list"]
                if extra.get().strip():
                    argv += ["--scan-dir", extra.get().strip()]
                try:
                    proc = subprocess.run([sys.executable, *argv],
                                          capture_output=True, text=True,
                                          encoding="utf-8", errors="replace",
                                          cwd=str(SCRIPT_DIR), timeout=60)
                except (OSError, subprocess.SubprocessError) as e:
                    messagebox.showerror("Rilevamento skill", str(e))
                    return
                for iid in tv.get_children():
                    tv.delete(iid)
                item_info.clear()
                checked.clear()
                rows = []
                for line in proc.stdout.splitlines():
                    if line.startswith("SKILL=") and "|" in line:
                        name, path = line[6:].split("|", 1)
                        rows.append((name, path, origin_label(path)))
                rows.sort(key=lambda x: (x[2], x[0].lower()))
                for name, path, origin in rows:
                    iid = tv.insert("", "end",
                                    values=("☐ " + name, origin))
                    item_info[iid] = (name, path)
                    checked[iid] = False
                refresh_count()
                out_q.put(f"[skill rilevate: {len(item_info)} — percorsi "
                          f"completi nel rapporto --list]\n")

            btnrow = ttk.Frame(pframe)
            btnrow.grid(row=1, column=2, columnspan=2, sticky="e", pady=(6, 0))
            ttk.Button(btnrow, text="Rileva skill installate",
                       command=detect_skills).pack(side="left", padx=3)
            ttk.Button(btnrow, text="Tutte",
                       command=lambda: [set_checked(i, True)
                                        for i in item_info]
                       ).pack(side="left", padx=3)
            ttk.Button(btnrow, text="Nessuna",
                       command=lambda: [set_checked(i, False)
                                        for i in item_info]
                       ).pack(side="left", padx=3)

            def selected_skills() -> List[Tuple[str, str]]:
                return [item_info[i] for i, v in checked.items() if v]
            vars_["_selected_skills"] = selected_skills

        def collect(vs=vars_) -> Dict[str, Any]:
            return {k: (v.get() if hasattr(v, "get") else v)
                    for k, v in vs.items() if not k.startswith("_")}

        def launch(apply_flag: bool, t=tab, vs=vars_,
                   sub: Optional[str] = None) -> None:
            argv, errors = build_command(t, collect(vs), apply_flag, sub)
            sel = vs["_selected_skills"]() if "_selected_skills" in vs else []
            if t["id"] == "export" and sub is None:
                for _name, path in sel:
                    argv += ["--source", path]
                if "--source" not in argv:
                    errors.append("nessuna sorgente: spunta almeno una skill "
                                  "rilevata o indica una cartella")
            if t["id"] == "env_backup" and sub is None and sel:
                argv.append("--skills")
                argv += [name for name, _path in sel]
            if errors:
                messagebox.showerror("project-capsule", "\n".join(errors))
                return
            if apply_flag and t["id"] == "merge" and \
               collect(vs).get("delete_sources") in (True, "1", 1):
                if not messagebox.askyesno(
                        "Conferma eliminazione",
                        "Le sorgenti verranno ELIMINATE dopo l'archiviazione "
                        "in capsule. Confermi?"):
                    return
            execute(argv)

        btns = ttk.Frame(frame)
        btns.grid(row=r, column=0, columnspan=3, sticky="e", pady=(10, 0))
        for extra_label, extra_sub in tab.get("extra_buttons", []):
            ttk.Button(btns, text=extra_label,
                       command=lambda s=extra_sub, t=tab, vs=vars_:
                       launch(False, t, vs, s)).pack(side="left", padx=4)
        if tab.get("dry"):
            ttk.Button(btns, text="Prova a secco",
                       command=lambda t=tab, vs=vars_: launch(False, t, vs)
                       ).pack(side="left", padx=4)
            ttk.Button(btns, text="Applica",
                       command=lambda t=tab, vs=vars_: launch(True, t, vs)
                       ).pack(side="left", padx=4)
        else:
            ttk.Button(btns, text=tab.get("run_label") or "Esegui",
                       command=lambda t=tab, vs=vars_: launch(False, t, vs)
                       ).pack(side="left", padx=4)

    log_write("project-capsule — cabina di comando pronta.\n"
              "Suggerimento: ogni attivita' con dry-run parte sempre dalla "
              "Prova a secco.\n")
    pump()
    root.mainloop()
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    if argv and "--selftest" in argv:
        # Verifica headless della costruzione comandi (usata dai test).
        demo = {
            "capture": {"project": "/p", "out": "/o", "profile": "inventario"},
            "restore": {"capsule": "/c.zip", "target": "/t",
                        "select": "*.md docs/*", "overwrite": True},
            "migrate": {"project": "/p", "old_model": "a", "new_model": "b"},
            "merge": {"source1": "/s1", "source2": "/s2", "target": "/t",
                      "strategy": "manual"},
            "preflight": {"capsule": "/c.zip", "target": "/t"},
            "export": {"source": "/s", "out": "/o", "kind": "skill",
                       "also_skill": True},
            "env_backup": {"out": "/o", "roots_file": "/r.json"},
            "env_restore": {"env_capsule": "/e.zip", "projects_dir": "/pd"},
            "sync": {"transport": "/tr", "machine": "pc1",
                     "roots_file": "/r.json"},
        }
        for tab in TABS:
            argv2, errs = build_command(tab, demo[tab["id"]], apply_flag=True)
            status = "OK" if not errs else f"ERRORI: {errs}"
            print(f"{tab['id']}: {status}\n  {' '.join(argv2)}")
        # prova headless dell'auto-compilazione su struttura temporanea
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            proj = base / "alfa"
            (proj).mkdir()
            (proj / "context.json").write_text("{}", encoding="utf-8")
            (proj / "transcript.md").write_text("t", encoding="utf-8")
            (base / "alfa.claude-opus-4-8").mkdir()
            up = autofill("capture", "project", {"project": str(proj)})
            assert up.get("out") == str(base) and up.get("name") == "alfa" \
                and up.get("context"), up
            up2 = autofill("migrate", "project", {"project": str(proj)})
            assert up2.get("transcript") and \
                up2.get("old_model") == "claude-opus-4-8", up2
            print("autofill: OK (cattura e migrazione)")
        return 0
    return run_gui()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
