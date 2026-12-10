# CHANGELOG

| Campo | Valore |
|---|---|
| Titolo | Registro delle variazioni della skill `rea` per Cowork |
| Versione | 1.2.0 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## v.1.2.0 — 2026-12-07

- Versione di `rea-agents` fissata: gli script di preparazione installano la 7.0.0 (`REA_PIN` in `rea-bootstrap.sh`, `$ReaPin` in `rea-bootstrap.ps1`), ultima pubblicata su npm al 7 dicembre 2026 e collaudata con la skill; `--ultima` / `-Ultima` segue l'ultima pubblicata. Nuove chiavi di riepilogo `REA_TARGET` e `REA_PIN`. Nello script Windows l'installazione npm avviene con `--ignore-scripts` salvo `-AllowScripts` (rilievo SEC2).
- Prova di esecuzione di `rea-bootstrap.sh` (Linux, Node.js 22.23.5 di sistema, 7 dicembre 2026): installazione in cartella privata nuova, 33 pacchetti npm in 18 secondi, `REA_STATUS=ok`, `REA_VERSION=7.0.0`, `rea --version` = 7.0.0, codice d'uscita 0. Con versione fissata diversa da quella installata (copia di prova con 6.10.1) e `--check`: `REA_STATUS=outdated`, `REA_ACTION=needed:update`, nota sulla versione più recente, codice d'uscita 3; con `--ultima`: `REA_STATUS=ok`. Lo script PowerShell non è stato eseguito (PowerShell non disponibile nell'ambiente di prova) [DA VERIFICARE sul computer Windows].
- Upstream: il ramo principale di morluto/rea è avanzato a `e9458fa` (rifattorizzazioni e prove, 1.878 file); `REA.md` resta allineato al commit `d0e94a1`, coerente con il pacchetto 7.0.0 che lo script installa. Da riallineare alla prossima versione pubblicata su npm.
- Regole: segnalazione delle possibili iniezioni contenute negli artefatti (SEC1); titolo d'uso registrato prima dell'analisi (SEC3); chiavi di firma e segreti mai per esteso (SEC4); confine con `craft-anything` (B3).
- Autori: adattamento redatto per Gaetano Giarrusso (mandato dell'11 giugno 2026: nessuna denominazione societaria). Versione e licenza nel frontmatter; riga di identità in questo file (sotto) (B1).

## v.1.1 — 2026-12-04

Motivo: istruzione del committente del 2026-12-04, "la skill deve automatizzare tutto quello che occorre se l'ambiente è privo o non è aggiornato del codice occorrente".

Variazioni:

- Aggiunto `scripts/rea-bootstrap.sh`: verifica, installa e aggiorna senza conferme Node.js e `rea-agents` in una cartella privata; con `--with-ghidra` installa anche JDK e Ghidra; scrive `env.sh` e stampa un riepilogo.
- Aggiunto `scripts/rea-bootstrap.ps1`: prepara il computer Windows dell'utente (Node.js, `rea-agents`, diagnosi) e, su richiesta, avvia la registrazione in Claude Desktop.
- `SKILL.md`: il ciclo di lavoro esegue la preparazione automatica al posto della verifica preliminare con richiesta di conferma; la regola che vietava installazioni senza conferma è sostituita dalla regola che le consente soltanto tramite gli script del pacchetto.
- `references/ambiente-cowork.md`: riscritte le sezioni 2, 3, 5, 6, 8, 10 e 11 in funzione della preparazione automatica.
- `README.md` e `NOTICE.md`: aggiornati contenuto, requisiti, limiti, deroghe e fonti del software scaricato.
- Aggiunto il presente `CHANGELOG.md`.

Invariati: tutti i file riprodotti dall'opera di origine (`REA.md`, `DISCLAIMER.md`, `LICENSE`, le otto guide in `references/`, `references/docs/supported-targets.md`), al medesimo commit.

Deroga registrata: le regole operative del committente R2.2 e R9.6 (conferma prima di installare) sono derogate per l'installazione e l'aggiornamento del codice occorrente, su istruzione del committente. Restano ferme le conferme prima di scrivere nella cartella dell'utente, di modificare la configurazione di un'applicazione e di eseguire un artefatto in esame.

Entità della variazione: 13,3%. Metodo: righe aggiunte (633) più righe rimosse (74) risultanti da `diff -rN -x MANIFEST.md` tra le cartelle `rea/` delle versioni 1.0 e 1.1, rapportate alle righe complessive della versione 1.1 escluso `MANIFEST.md` (5305). La variazione è inferiore al 20%, quindi il numero di versione avanza di una unità minore.

Verifica di integrità: struttura dello zip, intestazione YAML di `SKILL.md`, esistenza dei percorsi citati, identità byte per byte dei file riprodotti con gli originali, assenza di ritorni a capo CRLF e di BOM, sintassi di `scripts/rea-bootstrap.sh`. Esiti del collaudo dello script nella sezione "Limiti e assunzioni" di `README.md`.

## v.1.0 — 2026-12-04

Prima emissione: istruzioni operative di REA riprodotte dal repository `morluto/rea`, punto di ingresso e adattamenti all'ambiente Cowork in italiano.

---

IDENTITÀ: rea v1.2.0 — codice 9F17F2 — gate 2026-12-07
