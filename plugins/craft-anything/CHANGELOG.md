# CHANGELOG

| Campo | Valore |
|---|---|
| Titolo | Skill `craft-anything` per ambiente Cowork — registro delle modifiche |
| Versione | 2.2.1 |
| Data | 2026-12-07 |
| Autori | Adattamento Cowork redatto con Claude per Gaetano Giarrusso |
| Hash | SHA-256 registrato in `MANIFEST.md` |
| Classificazione | USO INTERNO |

## Versione 2.2.1 — 2026-12-07

- **Riservatezza (mandato dell'11 giugno 2026).** Autori delle intestazioni: la sigla aziendale sostituita con «per Gaetano Giarrusso» in SKILL.md, README.md, NOTICE.md, MANIFEST.md, CHANGELOG.md e references/ambiente-cowork.md.
- **Numeri di versione.** Allineati a 2.2.1 nei file che li riportano; i rimandi storici restano invariati.
- **Prove.** Gate di rilascio superato; nessun file di codice modificato nella logica.

## Versione 2.2.0 — 2026-12-07

Revisione del 7 dicembre 2026 (B1–B4, SEC1–SEC4, punto 4.4).

- **Frontmatter e identità (B3).** `license: MIT OR Apache-2.0` come l'opera di origine, `metadata.version` 2.2.0 con commit upstream; riga d'identità in `references/ambiente-cowork.md` e blocco «Identità della copia installata».
- **Upstream.** Ramo principale riletto al commit `92fb575` (2026-12-07): tre file riprodotti aggiornati (`README.md`, `docs/tools.md`, `docs/tool-status.md`), gli altri undici invariati. Ultimo rilascio stabile ancora 0.6.1 (solo nightly successive).
- **Versione verificata (B2).** La nota «verificato con la 0.6.1» è corretta: la 0.6.1 è l'ultimo rilascio installabile; la riverifica è rinviata al primo rilascio 0.7.x.
- **Scheda di catalogo (B1).** Dipendenze corrette: pacchetto precompilato del motore in Rust (o `cargo`), npm solo nei progetti ricostruiti.
- **Sicurezza (SEC1, SEC2, SEC4).** Nuova regola 0: il target è contenuto non fidato e i testi in forma di istruzione si registrano come risultanza. Regola 5: consenso per ogni esecuzione del codice del target e solo in ambiente isolato. Nuova regola 0-bis: titolo d'uso registrato nella scheda dell'indagine prima di aprire un target (punto 4.4).
- **SEC3.** Invariato: il pacchetto precompilato verificato resta la prima via; `rustup` solo come ripiego.
- **Installazione automatica.** Invariata per scelta permanente dell'utente (2026-12-04).
- **Backup (B4).** Il pacchetto è in `rilasci/2.2.0/` nel catalogo e nella cartella di progetto.

Non eseguito: prova sul programma reale (il motore non è installato nell'ambiente di revisione).

## Versione 2.1 — 2026-12-04

### Motivo

Segnalazione del committente del 2026-12-04: la skill versione 2.0 non si carica in Cowork. Il messaggio di errore non è noto.

### Diagnosi

Il confronto con gli archivi delle skill `cli-anything` e `rea`, che risultano caricate, ha escluso le cause ordinarie: l'intestazione YAML è valida, il nome coincide con la cartella radice, la descrizione misura 585 byte, l'archivio ha un'unica cartella di primo livello. Due differenze restano proprie di questo pacchetto e assenti negli altri due.

1. Il file `references/originale/skill.md`, copia della skill originale del progetto, con una propria intestazione YAML `name: craft-anything`. Su un sistema che non distingue maiuscole e minuscole, come Windows, è un secondo `SKILL.md` dentro lo stesso pacchetto. È la causa ritenuta più probabile.
2. Il file `references/originale/prompts.rs`, con estensione di codice sorgente Rust.

La diagnosi è un'ipotesi fondata sul confronto, non una causa accertata: il caricamento non è riproducibile nell'ambiente di redazione.

### Modifiche

| File | Modifica |
|---|---|
| `references/originale/skill.md` | Rinominato `references/originale/skill-originale.md`; contenuto invariato |
| `references/originale/prompts.rs` | Rinominato `references/originale/prompts-rs.txt`; contenuto invariato |
| `SKILL.md`, `README.md`, `NOTICE.md` | Aggiornati i rinvii ai due file |
| Archivio | `SKILL.md` è ora la prima voce dopo la cartella radice; le voci sono in ordine alfabetico |
| `MANIFEST.md` | Rigenerato |

Variazione: due rinomine e l'aggiornamento dei rinvii, inferiore al 20 per cento; versione minore (2.0 → 2.1) secondo la regola R3.2.

### Controllo di qualità

Identità dei file riprodotti con gli originali, intestazione YAML, esistenza dei percorsi citati, integrità dell'archivio e corrispondenza con `MANIFEST.md`: superati. Caricamento in Cowork: non verificabile in questo ambiente.

## Versione 2.0 — 2026-12-04

### Motivo

Istruzione del committente del 2026-12-04: la skill deve automatizzare tutto ciò che occorre quando l'ambiente è privo del codice necessario o ne ha una versione non aggiornata. La versione 1.0 si limitava a rilevare l'assenza del programma e a proporne l'installazione previo consenso.

### File aggiunti

| File | Contenuto |
|---|---|
| `scripts/installa-aggiorna.sh` | Installazione e aggiornamento automatici su Linux e macOS: pacchetto del rilascio con verifica SHA-256, in subordine compilazione dal sorgente con installazione o aggiornamento di Rust |
| `scripts/installa-aggiorna.ps1` | Installazione e aggiornamento automatici su Windows dall'archivio portatile con verifica SHA-256 |
| `CHANGELOG.md` | Questo documento |

### File modificati

| File | Modifica |
|---|---|
| `SKILL.md` | Paragrafo 1: la skill procura da sé il programma. Paragrafo 2: l'installazione e l'aggiornamento del programma e dei motori richiesti sono esclusi dalle azioni soggette a conferma. Paragrafo 3: riscritto come procedura automatica in cinque punti (strumenti MCP, installazione e aggiornamento, controllo e motori, canale, registrazione MCP). Paragrafo 6: aggiunto il comportamento riscontrato in Clean room; la sintassi è ora riscontrata sull'aiuto del programma. Paragrafo 10: aggiunti gli script |
| `references/ambiente-cowork.md` | Riscritto: principio dell'automazione, descrizione dei due script, operazioni successive all'installazione, elenco di ciò che è stato verificato e di ciò che non lo è |
| `README.md` | Riscritto: novità, tabella dell'automazione, requisiti, limiti aggiornati, deroga alla conferma prima di installare |
| `NOTICE.md` | Aggiornato l'elenco dei file nuovi |
| `scripts/verifica-ambiente.sh` | Rinvio allo script di installazione; ricerca anche nella cartella indicata da `CRAFT_ANYTHING_BIN_DIR` |
| `MANIFEST.md` | Rigenerato |

### File invariati

I quattordici file dell'opera di origine (`LICENSE-APACHE`, `LICENSE-MIT` e il contenuto di `references/originale/`) sono identici a quelli della versione 1.0 e agli originali del repository.

### Misura della variazione

Metodo: byte dei file aggiunti più byte dei file modificati nella versione 2.0, divisi per i byte complessivi della versione 2.0, escluso `MANIFEST.md`. I file modificati sono contati per intero. Il valore è riportato nella riga seguente, calcolata al momento della composizione del pacchetto. Poiché supera la soglia del 20 per cento fissata dalla regola R3.2, la versione è classificata come maggiore (1.0 → 2.0).

Variazione: 90503 byte aggiunti o modificati su 228804 byte complessivi, pari al 39,6 per cento (il valore comprende questo stesso documento).

### Deroghe registrate

1. Deroga a R2.4 e R9.6 (non installare né assumere senza conferma): l'installazione e l'aggiornamento del programma Craft Anything e dei motori richiesti da un'indagine avvengono senza conferma, per istruzione esplicita del committente del 2026-12-04. Restano soggette a conferma la modalità Deep, l'esecuzione del codice del target, le modifiche alle configurazioni di altre applicazioni e ogni spesa.
2. Deroga a R3.3: i contenuti di DIFF e REVIEW sono riuniti in questo documento e nella sezione "Limiti e assunzioni" del README.

### Controllo di qualità

| Verifica | Esito |
|---|---|
| Sintassi di `installa-aggiorna.sh` e `verifica-ambiente.sh` (`bash -n`) | Superata |
| Installazione del rilascio reale 0.6.1 su Linux x86_64 con verifica della somma | Superata |
| Installazione, ripetizione, aggiornamento e scarto di pacchetto alterato con rilasci simulati | Superate |
| Esecuzione dei comandi di servizio sul programma reale 0.6.1 | Superata |
| Riscontro dei nomi dei pacchetti e della struttura dell'archivio di Windows sul rilascio 0.6.1 | Superato |
| Identità dei file riprodotti con gli originali | Superata |
| Intestazione YAML di `SKILL.md` ed esistenza dei percorsi citati | Superate |
| Compilazione dal sorgente | Non eseguita |
| Esecuzione di `installa-aggiorna.ps1` | Non eseguita: PowerShell non disponibile nell'ambiente di redazione |
| Ramo macOS | Non eseguito |
| Prova in una sessione Cowork reale | Non eseguita |

### Punti deboli

1. Lo script per Windows non è mai stato eseguito. È stato scritto per Windows PowerShell 5.1 e riletto, ma un errore di esecuzione al primo uso è possibile.
2. La via di ripiego dal sorgente dipende da una toolchain e da una rete che l'ambiente Cowork potrebbe non offrire, e da una durata dei comandi che potrebbe non essere consentita.
3. La verifica della somma SHA-256 usa un file pubblicato nello stesso rilascio del pacchetto: protegge da scaricamenti corrotti, non da una compromissione della pagina dei rilasci.
4. L'automazione dipende da nomi di file e da una struttura dei rilasci che un progetto in fase alfa può cambiare senza preavviso.

## Versione 1.0 — 2026-12-04

Prima emissione: `SKILL.md`, `references/ambiente-cowork.md`, `README.md`, `NOTICE.md`, `MANIFEST.md`, `scripts/verifica-ambiente.sh` e quattordici file dell'opera di origine riprodotti senza modifiche dal commit `0d0d6c473154ec54cc3550659be63aab222e6d58`.
