"""Menu di sync dentro Claude Code: comandi rapidi /cb-* (file Markdown).

`cbridge comandi install` scrive i comandi in <config Claude>/commands/ (di norma
~/.claude/commands/), con il percorso assoluto di Python e di cbridge.py gia'
inserito, cosi' funzionano in ogni progetto. `cbridge comandi uninstall` li toglie;
vengono toccati solo i file cb-*.md che portano il marcatore di Claude Bridge.

I comandi sono istruzioni per Claude: eseguono cbridge con lo strumento Bash e
riassumono l'esito. Non contengono segreti.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

from . import launch
from .common import atomic_write_bytes

MARK = "<!-- generato da Claude Bridge: cbridge comandi install -->"

_COMMON = """
Regole: esegui i comandi con lo strumento Bash esattamente come scritti, uno alla volta;
riporta l'esito in italiano, in poche righe, senza inventare nulla che l'output non dica.
Se l'output contiene "[errore]", riportalo e proponi il comando per rimediare. Non
cancellare mai file e non usare opzioni non indicate qui.
"""

TEMPLATES: Dict[str, Dict[str, str]] = {
    "cb-menu": {
        "description": "Claude Bridge: menu di sync (stato, sincronizza, invia, ricevi, "
                       "prendi in carico)",
        "hint": "",
        "body": """Mostra il menu di Claude Bridge.

1. Esegui `{CB} status` e `{CB} own status` e riassumi: PC collegati, progetti, ultimo
   sync, chi e' titolare di ogni progetto (si lavora qui oppure sola lettura).
2. Poi presenta questo menu numerato e chiedi quale voce eseguire:
   1. Sincronizza ora tutti i progetti (`/cb-sync`)
   2. Anteprima: mostra che cosa cambierebbe, senza modificare nulla (`/cb-sync --prova`)
   3. Prendi in carico un progetto per lavorarci su questo PC (`/cb-prendi <progetto>`)
   4. Invia un progetto di questo PC all'altro PC (`/cb-invia <progetto>`)
   5. Ricevi un progetto dall'altro PC (`/cb-ricevi <progetto>`)
   6. Copie di conflitto da risolvere (`{CB} conflicts`)
   7. Passaggio di consegne all'altro PC (`/cb-consegna <progetto>`)
   8. Simula un trasferimento senza modificare nulla (`/cb-simula`)
   9. Torna a prima di un sync o di un'unione (`/cb-ripristina <progetto>`)
   10. Apri la finestra di Claude Bridge (`/cb-finestra`)
3. Esegui la voce scelta seguendo le istruzioni del comando corrispondente.
""",
    },
    "cb-stato": {
        "description": "Claude Bridge: stato dei PC collegati, dei progetti e della "
                       "prenotazione",
        "hint": "[progetto]",
        "body": """Esegui `{CB} status`, poi `{CB} own status $ARGUMENTS`.
Riassumi in una tabella: progetto, cartella, ultimo sync, titolare (qui o altro PC).
Se il progetto e' in sola lettura qui, ricorda che per lavorarci serve `/cb-prendi`.
""",
    },
    "cb-sync": {
        "description": "Claude Bridge: sincronizza ora con l'altro PC (--prova = solo anteprima)",
        "hint": "[progetto] [--prova]",
        "body": """Argomenti ricevuti: `$ARGUMENTS`.
- Se contengono un nome di progetto, aggiungi `--project <nome>`.
Prima esegui `{CB} sync --preview` con queste opzioni (nessuna modifica) e mostra il
riassunto: che cosa arriva, che cosa parte, che cosa va nel cestino, conflitti, byte.
Se gli argomenti contengono `--prova`, fermati qui. Se l'anteprima dice che non ci sono
differenze, dillo e fermati. Altrimenti esegui `{CB} sync` con le stesse opzioni e riassumi: quanti file ricevuti, inviati,
cancellati, conflitti (con il nome delle copie *.conflict-*). Se il sync viene fermato
dalla protezione contro le cancellazioni di massa, spiega il motivo e NON aggiungere
`--allow-mass-delete` senza conferma esplicita dell'utente.
""",
    },
    "cb-prendi": {
        "description": "Claude Bridge: prendi in carico un progetto (si lavora qui, "
                       "sull'altro PC diventa sola lettura)",
        "hint": "<progetto> [forzata]",
        "body": """Argomenti ricevuti: `$ARGUMENTS`. Il primo e' il nome del progetto; se manca,
esegui `{CB} own status`, mostra l'elenco e chiedi quale.
Esegui `{CB} own take <progetto>`. Se l'altro PC non risponde, spiega che la presa in
carico forzata va usata solo se quel PC e' spento, e chiedi conferma; solo con la
parola "forzata" negli argomenti o con un si' esplicito esegui
`{CB} own take <progetto> --force`.
Alla fine conferma che il progetto si puo' modificare su questo PC.
""",
    },
    "cb-invia": {
        "description": "Claude Bridge: invia un progetto di questo PC all'altro PC",
        "hint": "<progetto> [una-tantum|senza-prenotazione]",
        "body": """Argomenti ricevuti: `$ARGUMENTS`. Il primo e' il nome del progetto (se manca,
mostra `{CB} project list` e chiedi quale).
Modalita': `una-tantum` aggiunge `--once` (copia senza sync successivo);
`senza-prenotazione` aggiunge `--no-reserve`; altrimenti copia con sync e prenotazione
(questo PC resta titolare).
Prima esegui `{CB} push-project <progetto> [opzioni] --preview` (nessuna modifica) e
mostra il riassunto (file e byte in partenza). Poi esegui
`{CB} push-project <progetto> [opzioni]` e riporta la cartella creata sull'altro PC.
""",
    },
    "cb-ricevi": {
        "description": "Claude Bridge: ricevi su questo PC un progetto dell'altro PC",
        "hint": "<progetto> [cartella] [una-tantum|senza-prenotazione]",
        "body": """Argomenti ricevuti: `$ARGUMENTS`. Il primo e' il nome del progetto; se manca,
esegui `{CB} peers --check` per vedere i progetti disponibili e chiedi quale.
Un argomento che e' un percorso diventa `--path <cartella>`.
Modalita': `una-tantum` aggiunge `--once`; `senza-prenotazione` aggiunge `--no-reserve`.
Prima esegui `{CB} pull-project <progetto> [opzioni] --preview` (nessuna modifica) e
mostra il riassunto (file e byte in arrivo, eventuale avviso di cartella non vuota).
Poi esegui `{CB} pull-project <progetto> [opzioni]`. Riporta la cartella locale e ricorda
che con la prenotazione il titolare resta l'altro PC (per lavorare qui: `/cb-prendi`) e
che le librerie si ricostruiscono con `{CB} deps restore <progetto> --apply`.
""",
    },
    "cb-consegna": {
        "description": "Claude Bridge: passaggio di consegne di un progetto all'altro PC "
                       "(sync, nota HANDOFF.md, cambio di titolare)",
        "hint": "<progetto> [messaggio]",
        "body": """Argomenti ricevuti: `$ARGUMENTS`. Il primo e' il nome del progetto (se manca,
esegui `{CB} own status` e chiedi quale); il resto, se presente, e' il messaggio per chi
riprende il lavoro.
Prima di procedere riassumi all'utente che cosa succedera': sync completo, scrittura della
nota HANDOFF.md nella memoria del progetto con l'ultima sessione e i file toccati, poi
l'altro PC diventa titolare e questo passa in sola lettura. Chiedi conferma.
Con il si' esegui `{CB} handoff <progetto> --messaggio "<messaggio>"` (senza --messaggio se
non c'e' messaggio). Riporta il comando da usare sull'altro PC per riprendere la
sessione, come indicato nell'output.
""",
    },
    "cb-simula": {
        "description": "Claude Bridge: simula un trasferimento (cosa passa, cosa si perde, "
                       "come rimediare) senza modificare nulla",
        "hint": "<sync|push|pull|harness|account|chats> <progetto> [destinazione]",
        "body": """Argomenti ricevuti: `$ARGUMENTS`: operazione, progetto e, se serve, destinazione.
- harness: la destinazione e' l'harness (codex, gemini, copilot, kimi, opencode, cursor,
  devin, agents): aggiungi `--verso <harness>`.
- account: la destinazione e' l'account di arrivo: aggiungi `--da <origine> --a <arrivo>`
  (se l'origine manca, usa `default`).
- chats: il secondo argomento e' il file zip dell'esportazione di claude.ai.
Se mancano argomenti, chiedili. Esegui `{CB} simulate <operazione> <progetto> [opzioni]`.
Riassumi in tre gruppi: IDENTICO, ADATTATO, PERSO, con quantita' e causa, poi l'elenco dei
rimedi. Se ci sono rimedi automatici, chiedi se applicarli e solo con il si' riesegui lo
stesso comando con `--mitiga`.
""",
    },
    "cb-ripristina": {
        "description": "Claude Bridge: riporta un progetto a prima di un sync o di un'unione "
                       "(punti di ripristino)",
        "hint": "<progetto> [punto]",
        "body": """Argomenti ricevuti: `$ARGUMENTS`. Il primo e' il progetto (se manca, chiedilo).
Esegui `{CB} rollback <progetto> --elenco` e mostra i punti di ripristino (data, operazione,
numero di file). Se l'utente non ha indicato un punto, chiedi quale (predefinito l'ultimo).
Esegui `{CB} rollback <progetto> --a <punto> --anteprima` e mostra che cosa verrebbe
ripristinato o tolto. Chiedi conferma; solo con il si' esegui
`{CB} rollback <progetto> --a <punto> --si`. Ricorda che il ripristino crea a sua volta un
punto, quindi si puo' annullare.
""",
    },
    "cb-finestra": {
        "description": "Claude Bridge: apri la finestra di controllo",
        "hint": "",
        "body": """Avvia in background (senza attendere la fine) `{CB} gui` e conferma che la
finestra di Claude Bridge e' stata aperta.
""",
    },
}


def commands_dir(claude_dir: Path) -> Path:
    return claude_dir / "commands"


def launcher_cmd(home: Optional[str] = None) -> str:
    parts: List[str] = launch.base_cmd(windowed=False)
    if home:
        parts += ["--home", home]
    if sys.platform == "win32":
        return subprocess.list2cmdline(parts)
    import shlex
    return " ".join(shlex.quote(p) for p in parts)


def _q(text: str) -> str:
    """Valore YAML tra virgolette doppie (i testi contengono ':' e '[')."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render(name: str, cb: str) -> str:
    t = TEMPLATES[name]
    lines = ["---", f"description: {_q(t['description'])}"]
    if t["hint"]:
        lines.append(f"argument-hint: {_q(t['hint'])}")
    lines += ["---", MARK, "", t["body"].replace("{CB}", cb).strip(), _COMMON.strip(), ""]
    return "\n".join(lines)


def install(claude_dir: Path, home: Optional[str] = None) -> List[Path]:
    d = commands_dir(claude_dir)
    d.mkdir(parents=True, exist_ok=True)
    cb = launcher_cmd(home)
    out = []
    for name in TEMPLATES:
        p = d / f"{name}.md"
        if p.exists() and MARK not in p.read_text(encoding="utf-8", errors="replace"):
            raise RuntimeError(f"{p} esiste e non e' di Claude Bridge: non lo sovrascrivo")
        atomic_write_bytes(p, render(name, cb).encode("utf-8"))
        out.append(p)
    return out


def uninstall(claude_dir: Path) -> List[Path]:
    d = commands_dir(claude_dir)
    gone = []
    for name in TEMPLATES:
        p = d / f"{name}.md"
        if p.exists() and MARK in p.read_text(encoding="utf-8", errors="replace"):
            p.unlink()
            gone.append(p)
    return gone
