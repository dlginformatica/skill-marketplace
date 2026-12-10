# CHANGELOG

| Campo | Valore |
|---|---|
| Titolo | Registro delle modifiche della skill `cli-anything` per Cowork |
| Versione | 2.1.1 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## Versione 2.1.1 — 2026-12-07

- **Riservatezza (mandato dell'11 giugno 2026).** Autori delle intestazioni: la sigla aziendale sostituita con «per Gaetano Giarrusso» in SKILL.md, README.md, NOTICE.md, MANIFEST.md, CHANGELOG.md, references/ambiente-cowork.md e nei due script di bootstrap (solo la riga d'intestazione, nessuna modifica al codice).
- **Numeri di versione.** Allineati a 2.1.1 nei file che li riportano; i rimandi storici restano invariati.
- **Prove.** Gate di rilascio superato; nessun file di codice modificato nella logica.

## Versione 2.1.0 — 2026-12-07

### Motivo

Revisione del 7 dicembre 2026 (B1–B4, SEC1–SEC4, punti 4.1–4.5).

### Modifiche

- **Frontmatter (B1).** Dichiarati `license: Apache-2.0`, `metadata.version` 2.1.0 e il commit upstream; aggiunta la riga d'identità in `references/ambiente-cowork.md` e il blocco «Identità della copia installata» in `SKILL.md`.
- **Commit upstream (B2).** Era già registrato in `NOTICE.md`; aggiunto il controllo del 2026-12-07 (`git ls-remote`): il ramo predefinito di HKUDS/CLI-Anything punta ancora a `34f5195`, nessuna novità a monte.
- **Installazioni di sistema (B3, SEC1): proposta respinta.** La revisione proponeva una conferma per sessione prima di usare apt, dnf, brew o winget. Il 2026-12-07 l'utente ha scelto di mantenere l'installazione automatica decisa il 2026-12-04: resta senza conferma. Aggiunte solo l'opzione `--senza-sistema` / `-SenzaSistema`, per escludere il sistema quando lo si chiede, e la chiave `SYSTEM_INSTALL_ALLOWED` nel riepilogo.
- **Versioni fissate (SEC2).** Pacchetti Python installati entro intervalli verificati su PyPI il 2026-12-07 (`click>=8.1,<9`, `prompt_toolkit>=3.0.40,<4`, `jinja2>=3.1.6,<4`, `pytest>=8,<10`, `setuptools>=70,<90`, `wheel>=0.43,<1`, `defusedxml>=0.7.1,<0.8`, `cli-anything-hub>=0.4.1,<0.5`).
- **Cancellazioni (SEC3).** `safe_rm` (bash) e `Safe-Remove` (PowerShell) rifiutano di cancellare fuori dalla cartella privata.
- **XML (SEC4).** `defusedxml` tra i pacchetti di base e regola d'uso nella nuova sezione «Sicurezza degli harness» di `SKILL.md`, con la clausola sui file letti come dati.
- **Description (B4).** Da 929 a 497 caratteri, con esclusioni esplicite.
- **Backup (B5).** Il pacchetto è in `rilasci/2.1.0/` nel catalogo e nella cartella di progetto; la cartella `latest/` è superata dalla nuova sede.

### Prove eseguite

- Bash, Linux x86_64, Python 3.13: installazione in cartella vuota con `--software gimp --senza-sistema` → `RESULT=partial`, `SOFTWARE_GIMP_REASON=needs-consent`, 9 pacchetti Python installati nelle versioni attese (click 8.5.1, jinja2 3.1.6, defusedxml 0.7.1, cli-anything-hub 0.4.1); `--upgrade --no-hub` → `RESULT=ok`; `safe_rm /etc/xyz` → rifiutato, codice 1.
- PowerShell: **non eseguito** (PowerShell non disponibile nell'ambiente di revisione). Da provare su Windows con `-Check` e con `-Software ... -SenzaSistema` prima dell'uso.

## Versione 2.0 — 2026-12-04

### Motivo

Richiesta del committente del 2026-12-04: rendere la skill in grado di risolvere tutte le sue dipendenze in automatico.

### Sintesi tematica delle differenze rispetto alla versione 1.0

Aggiunte:

- `scripts/cli-anything-bootstrap.sh`: script per Linux e macOS che rileva e installa Python 3.10 o successivo, un ambiente virtuale privato con i pacchetti Python occorrenti, `git` e, su richiesta, il software di destinazione. Idempotente, senza domande, con riepilogo in righe `CHIAVE=valore` e codici di uscita distinti.
- `scripts/cli-anything-bootstrap.ps1`: script equivalente per Windows, basato su `winget` e, in subordine, su `uv`.
- `CHANGELOG.md`: il presente registro.

Modifiche:

- `SKILL.md`: nuova sezione iniziale che impone l'esecuzione dello script come primo passo e spiega come leggere il riepilogo; descrizione di attivazione estesa; ciclo di lavoro e rapporto finale aggiornati; la conferma dell'utente non è più richiesta per le installazioni e resta per la scrittura nelle cartelle dell'utente.
- `references/ambiente-cowork.md`: la verifica preliminare manuale è sostituita dalla descrizione dello script (sezione 2); nuova sezione 4 con le vie alternative da tentare in autonomia quando un software non si installa; sezione 5 riservata ai casi in cui nessuna via riesce; sezione 6 aggiornata all'installazione automatica dei pacchetti di terzi; sezione 7 con lo script per Windows; documentazione dei collaudi.
- `README.md`: sezioni sulla risoluzione automatica, sui requisiti residui e sul collaudo; limiti e deroghe aggiornati.
- `NOTICE.md`: elenco dei file nuovi aggiornato; nuova sezione sul software di terzi scaricato in esecuzione.
- `MANIFEST.md`: rigenerato.

Invariati: i 21 file riprodotti dal repository di origine, identici byte per byte alla versione 1.0 e agli originali.

### Entità della variazione

Variazione: 23,4 per cento, quindi, superata la soglia del 20 per cento, incremento di versione maggiore da 1.0 a 2.0 secondo la regola R3.2 del committente.

Metodo, riproducibile: si estraggono le due versioni in due cartelle e si esegue `diff -ruN` tra di esse escludendo `MANIFEST.md`; si contano le righe aggiunte e le righe rimosse (righe dell'uscita che iniziano con `+` o `-`, dopo avere eliminato le righe di intestazione che iniziano con `+++ ` o `--- `); si divide la somma per il numero totale di righe dei file della versione 1.0, escluso `MANIFEST.md`.

| Grandezza | Valore |
|---|---:|
| Righe aggiunte | 1248 |
| Righe rimosse | 77 |
| Righe totali della versione 1.0 | 5671 |
| Variazione | 23,4 % |

### Deroghe registrate

- Installazione delle dipendenze senza conferma preventiva, in deroga alla regola R2.2 del committente, per sua istruzione puntuale.
- Fine riga LF anche per lo script PowerShell e messaggi dello stesso in soli caratteri ASCII; motivazioni nel `README.md`.

### Verifica di integrità

Eseguita sull'archivio prodotto: apertura senza errori, codifica UTF-8 senza BOM e fine riga LF per tutti i file, identità dei 21 file riprodotti con gli originali, esistenza di tutti i percorsi citati nei documenti nuovi, validità dell'intestazione YAML di `SKILL.md`.

## Versione 1.0 — 2026-12-04

Prima emissione: `SKILL.md` di instradamento in italiano, `references/ambiente-cowork.md`, metodologia e script riprodotti dal repository HKUDS/CLI-Anything al commit `34f519533bc175d2fe287ab8316b0dd99bb9cc43`, `README.md`, `MANIFEST.md`, `NOTICE.md`, `LICENSE`.
