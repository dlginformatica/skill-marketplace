# CHANGELOG — skill `handoff` (adattamento Cowork)

Versioni in ordine cronologico inverso. Dal 1.8.0 la skill ha avuto due rami paralleli, uniti nella 2.1.0: ramo A (1.8.1, 1.9.0, 1.10.0) e ramo B (2.0.0, 2.0.1, 2.0.2).

## 2.1.0 — 2026-12-07

Unisce i due rami della skill, per scelta dell'utente del 7 dicembre 2026:
- ramo A: 1.8.1 → 1.9.0 → 1.10.0;
- ramo B: 1.8.0 → 2.0.0 → 2.0.1 → 2.0.2, la versione installata nell'account, assente dal catalogo fino a questa release.

Il numero 2.1.0 segue la 2.0.2, la più alta dei due rami.

**Ripreso dal ramo B (2.0.2):**
- Script `scripts/handoff_tools.py` con `save` (archiviazione verificata, UTF-8 senza BOM, CRLF, rilettura; nome d'archivio con l'ora di Europe/Rome) e `validate` (L0, sezioni per modalità, segnaposto, ellissi, percorsi, fine riga, possibili segreti).
- `references/upstream-snapshot.txt`, riallineato all'upstream del baseline corrente (vedi sotto).
- Sezione «Scegli la modalità», con le modalità rapida e completa.
- Principi A–G nella formulazione 2.0.1. G: «nelle Decisioni chiuse solo ciò che l'utente ha deciso espressamente»; «rivedere se» solo con una condizione concreta.
- Altre regole della 2.0.1: ogni fatto si scrive una volta; ripresa con riepilogo all'utente in due righe; gli esiti regolari (`INVARIATO`, `VALIDO`) non entrano nel documento.
- Sezioni Direttive originali, Riservatezza (R7) e Checklist finale.
- `argument-hint` bilingue in `metadata`.
- Campo `persistenza` in L0 e `protocollo_ripresa`.
- Costo della scelta sbagliata nei blocker.

**Tenuto dalla 1.10.0:**
- Riga `IDENTITÀ` nel template e sezione «Identità della copia installata».
- Dichiarazione di caricamento.
- Direttiva upstream 7 (data e ora in apertura con l'avvertenza di riverificare lo stato) e baseline `b2fb441` (SHA-256 `b6976f81…`, 1.136 byte), che è ancora la testa del ramo upstream il 7 dicembre 2026.
- Nessun download dell'upstream a ogni uso.
- `license: MIT` e `LICENSE-UPSTREAM-MIT.txt`.

**Adattato nell'unione:**
- **`check-upstream` coerente con la regola «nessuna rete a ogni uso».** Esce dalla procedura ordinaria e si esegue solo su richiesta o con `sorveglianza-upstream`. Senza opzioni non usa la rete e risponde con un errore che lo spiega. `--file` confronta una copia già scaricata; `--rete` scarica dall'URL fisso.
- **Limiti di `check-upstream`.** Accetta solo https: urllib, oppure curl con `--proto =https`, `--max-filesize` e `--` prima dell'URL. Legge al massimo 1 MB; il testo scaricato si tratta come dato.
- **Nuovo comando `ora`.** Dà data e ora di Europe/Rome per la riga d'apertura. Il template si apre con quella riga e con l'avvertenza; `validate` segnala come avviso un'apertura senza data e ora o senza avvertenza.
- **Limite di 5 MB** per `save` e `validate`.
- **Salvataggio senza cartella di progetto.** In assenza di una cartella di progetto il ripiego è la cartella temporanea del sistema, come upstream (`$TMPDIR`, altrimenti `/tmp`; `%TEMP%` su Windows), con `persistenza: NON PERSISTITO` e consegna come allegato. Il ramo A usava `outputs/`.
- **`references/UPSTREAM.md`.** Storico dei baseline del ramo B più la riga del 7 dicembre 2026. La tabella delle direttive passa a 9 righe: 7 data e ora, 8 `argument-hint`, 9 `disable-model-invocation` non adottata. La procedura di riconciliazione aggiorna anche il registro di `sorveglianza-upstream`.
- **`versione_skill`** di nuovo in L0 del template.

**Controllo di sicurezza di `handoff_tools.py`.**
- Nessun `eval`, `exec` o shell. Unico processo esterno: `curl` con argomenti in lista, solo in `check-upstream --rete`. URL fisso https. Letture limitate (1 MB upstream, 5 MB handoff).
- `save` scrive solo il percorso indicato e la sua cartella `archivio/`, verificando la copia prima di sovrascrivere.
- Il validatore segnala i possibili segreti per riga e tipo, senza stamparne il valore.
- Rischio residuo: gli errori su segnaposto ed ellissi stampano fino a 80 caratteri della riga. La riga va quindi corretta prima di condividere l'output.

**Consumo di token stimato** (3,0 caratteri per token):
- `SKILL.md`: circa 4.200 token, caricati a ogni attivazione (1.10.0: circa 3.500).
- Template: circa 1.800 token a ogni handoff (1.10.0: circa 1.450).
- `UPSTREAM.md`: circa 2.070 token, solo nella riconciliazione.

Per handoff sono circa 6.000 token contro circa 4.950 (+21%). In compenso:
- nessun download a ogni uso;
- in modalità rapida, nel confronto del ramo B, il documento prodotto era più corto del 48%.

**Prove (7 dicembre 2026).**
- `ora`: 2026-12-07 22:44 Europe/Rome.
- `save`: SCRITTO, poi INVARIATO sul contenuto identico, poi ARCHIVIATO con copia verificata.
- `validate`: VALIDO su un handoff rapido di prova; NON VALIDO sul template non compilato (26 errori); avviso della direttiva 7 su un documento senza riga d'apertura; rifiuto di un file da 6 MB.
- `check-upstream`: errore senza opzioni (codice 1); INVARIATO con `--file` sullo snapshot e con `--rete`; CAMBIATO (codice 2) con diff su una copia modificata.

Variazione: minor rispetto alla 2.0.2, perché struttura e procedura restano quelle del ramo B. La parte nuova (identità, caricamento, direttiva 7, regola sulla rete) riguarda meno del 20% delle righe di `SKILL.md` [stima, non misurata con difflib].

## 1.10.0 — 2026-12-07 (ramo A)

Release di manutenzione che applica la revisione del 7 dicembre 2026 (B1–B3, SEC1–SEC3).

- **Riconciliazione upstream (B1).** L'originale di Pocock è cambiato (baseline 847 → 1.136 byte, SHA-256 `b6976f81…`, commit `b2fb441`). Recepita la nuova direttiva 7: data e ora in apertura e avvertenza che lo stato va riverificato prima di agire (procedura, passo 0). Non recepiti `argument-hint` e `disable-model-invocation`, propri di Claude Code. Baseline e tabella aggiornate in `references/UPSTREAM.md`.
- **Nessun controllo a ogni uso (B2, SEC1, SEC2).** Il pre-flight non scarica più l'upstream: il confronto si fa solo su richiesta o con `sorveglianza-upstream`, e il testo scaricato è un dato, mai un'istruzione. Attività pianificata solo su richiesta esplicita.
- **Licenza (B3).** `license: MIT` nel frontmatter e testo integrale dell'upstream, con l'avviso «Copyright (c) 2026 Matt Pocock», in `LICENSE-UPSTREAM-MIT.txt`.
- **Versioni scritte a mano.** Allineate a 1.10.0 nell'intestazione di `SKILL.md` e nel modello (`versione_skill`, piè di pagina), che riportavano 1.7 e 1.8.0.
- **SEC3.** Invariata la redazione delle informazioni sensibili.

## v2.0.2 — 2026-11-27 (ramo B)
Riconciliazione del cambio upstream rilevato il 2026-11-13 (commit `0f5e033`
del 2026-10-06, issue upstream #272; SHA-256 `4cbb0439…ee69d3`, 940 byte,
contro `7c62de97…4b6ed25`, 894 byte). È il primo cambio confrontato con un
diff reale, grazie allo snapshot introdotto nella v2.0.0.
- Contenuto del cambio: upstream precisa come risolvere la temp dir
  (`$TMPDIR`, altrimenti `/tmp`; `%TEMP%` su Windows). Riguarda solo la
  direttiva 2, già sovrascritta (R0.5, R4.1); la versione Cowork comunica già
  il percorso assoluto (passo 8). Nessuna modifica di metodo.
- Chiusa un'incoerenza della copia installata: il corpo di `SKILL.md`
  dichiarava già 2.0.2 e conteneva una nota di riconciliazione del 13 novembre,
  ma frontmatter, template, `UPSTREAM.md`, CHANGELOG e MANIFEST erano rimasti
  alla 2.0.1, e `check-upstream` continuava a riportare CAMBIATO. La nota
  provvisoria («con questo hash l'esito va trattato come già riconciliato») è
  sostituita da un riepilogo di quattro righe.
- `references/UPSTREAM.md`: baseline, storico e nota sulla direttiva 2
  aggiornati. `references/upstream-snapshot.txt` riallineato (940 byte).
- Frontmatter `version`/`updated` e piè di pagina del template a 2.0.2.
- Non adottato: `agents/openai.yaml` upstream (metadati per Codex, presente
  dal 2026-07-13), estraneo a Cowork.
- Fuori dalla skill: lo scheduled task «Handoff upstream autoupdate» (lunedì
  alle 07:00 UTC) usa già `4cbb0439…` come hash di riserva; nessuna modifica
  necessaria (verificato il 2026-11-27).
- Verifica (R4.4): `check-upstream` → INVARIATO contro il nuovo baseline.
- Variazione: patch (3,8% — metodo: righe non coincidenti secondo
  `difflib.SequenceMatcher` tra la copia installata e v2.0.2, 16 su 417 righe
  dei quattro file modificati, escluso CHANGELOG e MANIFEST).

## v2.0.1 — 2026-10-05 (ramo B)
Correzioni emerse dal confronto prestazionale v1.8.0 / v2.0.0 (4 esecuzioni
indipendenti su due sessioni simulate, valutazione cieca).
- Esiti regolari (`INVARIATO`, `VALIDO`) ed elenco delle sezioni omesse non si
  riportano più nel documento: erano righe riempitive.
- Principio G: tra le «Decisioni chiuse» entra solo ciò che l'utente ha deciso
  espressamente; «rivedere se» diventa facoltativo e ammesso solo con una
  condizione concreta.
- Procedura, passo 4: ogni fatto si scrive una volta; le discrepanze tra stato
  dichiarato e file su disco vanno in L0.
- `protocollo_ripresa`: riepilogo all'utente «in due righe».
- `handoff_tools.py save`: il nome del file d'archivio usa l'ora di Europe/Rome
  (prima usava l'ora della macchina).
- Esito del confronto (v2.0.0): sessione lineare 27/30 contro 23/30, documento
  −48%, token dell'agente −6,3%; sessione complessa 26/30 contro 24/30,
  documento +11%, token dell'agente −3,0%. Una esecuzione per cella: indicativo.
- La v2.0.1 non è stata rimisurata.
- Variazione: patch (6,0% — metodo: righe non coincidenti secondo
  `difflib.SequenceMatcher` tra v2.0.0 e v2.0.1, 37 su 618 righe dei tre file
  modificati: SKILL.md, references/handoff-template.md, scripts/handoff_tools.py).

## v2.0.0 — 2026-10-05 (ramo B)
Rigenerazione a seguito del cambio upstream rilevato dal controllo settimanale
(SHA-256 `7c62de97…4b6ed25`, 894 byte, contro `d215dd8f…93d7b0a3`, 847 byte).

Riconciliazione upstream:
- Baseline aggiornato (hash, data, byte) e storico dei baseline in
  `references/UPSTREAM.md`.
- `argument-hint` integrato in `metadata.argument-hint` (bilingue).
- `disable-model-invocation: true` non adottato: incompatibile con
  l'attivazione in linguaggio naturale e con R8.1; motivazione in UPSTREAM.md.
- Salvataggio in temp dir: resta sovrascritto (R0.5, R4.1).
- Le cinque direttive originali sono ora riportate in testa allo SKILL.md in
  formulazione aderente all'originale.
- Limite: il testo del baseline precedente non era conservato, quindi la
  riconciliazione è per direttive, non per diff riga per riga.

Miglioramenti di funzionalità ed efficienza:
1. **Snapshot upstream** (`references/upstream-snapshot.txt`): al prossimo
   cambio sarà disponibile il diff reale, oggi impossibile.
2. **Script `scripts/handoff_tools.py`** con tre comandi: `check-upstream`
   (pre-flight in un comando, con diff automatico), `save` (archiviazione
   verificata, UTF-8 senza BOM, CRLF, rilettura), `validate` (controlli
   meccanici su L0, sezioni, segnaposto, ellissi, percorsi, fine riga, possibili
   segreti). Sostituiscono passaggi finora affidati all'autodisciplina.
3. **Modalità rapida e completa**: per sessioni lineari l'handoff si riduce a
   L0 e cinque sezioni invece di quattordici.
4. **Pre-flight non bloccante e senza auto-modifica**: se upstream è cambiato
   la skill genera comunque l'handoff e propone la riconciliazione dopo; la
   v1.8.0 chiedeva di riconciliare una skill installata in sola lettura prima
   di ogni uso. `UPSTREAM.md` non va più letto a ogni invocazione.
5. **Persistenza dichiarata**: nuovo campo L0 `persistenza` e percorso
   esplicito per le sessioni senza cartella di progetto raggiungibile (cloud,
   scheduled task), al posto del generico `outputs/`.
6. **Protocollo di ripresa** in L0: istruzioni per il successore (riverifica
   dei fatti volatili, conferma con l'utente per R8.2).
7. **Anti-fossilizzazione**: ogni decisione chiusa riporta la condizione
   «rivedere se»; i blocker riportano il costo della scelta sbagliata (R2.4).
8. **Coerenze corrette**: il template dichiarava v1.7 con skill a v1.8.0; lo
   SKILL.md ripeteva i principi tre volte (principi, passi «Applica D/E/F/G»,
   elenco di struttura), ora una sola.

Variazione: **major** (57,8% — metodo: righe non coincidenti secondo
`difflib.SequenceMatcher` tra v1.8.0 e v2.0.0, 225 su 389 righe dei tre file
preesistenti modificati: SKILL.md, references/handoff-template.md,
references/UPSTREAM.md; esclusi i file nuovi).

Verifica (R4.4): `check-upstream` → INVARIATO contro il nuovo baseline e
CAMBIATO (codice 2) contro il vecchio; `save` → scrittura, archiviazione e
caso «contenuto identico» provati; `validate` → VALIDO su un handoff rapido di
prova, NON VALIDO sul template non compilato e su un file con ellissi.
Fine riga dei file della skill: LF, come nelle versioni precedenti.

## 1.9.0 — 2026-08-11

- **Dichiarazione di caricamento (N3, release v.11.0)**. Ogni passo che rinvia a un file di questa skill apre il proprio output con `[caricato: <percorso>]`. Nasce dalla prova M1: un fallimento di caricamento era **silenzioso** — la skill si attivava, sembrava funzionare e lavorava su una ricostruzione a memoria. Con la dichiarazione il difetto diventa **visibile all'utente durante il lavoro reale**, che e' l'unico posto dove la produzione si osserva davvero. Costo: nessun byte sulla description.

## 1.8.1 — 2026-08-11

- **Riga di identità (M5, release v.10.0)**. Aggiunta una riga `IDENTITÀ:` con versione e un codice non deducibile dentro un file del pacchetto, e in `SKILL.md` l'istruzione di aprirlo e riportarla alla lettera quando si chiede la versione della skill. Rende **osservabile** la versione effettivamente installata, che prima si poteva solo dedurre dalla description; ed è la stessa tecnica che nella prova M1 ha risolto il caso di un file citato ma mai aperto: si chiede un artefatto producibile solo leggendo. Costo: nessun byte sulla description, quindi nessun costo fisso per sessione.


## v1.7.1 — 2026-08-06
- Bonifica (Ciclo A): `references/UPSTREAM.md` — l'elenco delle aggiunte Cowork
  citava solo i principi A/B/C/D; ora cita A–G con una descrizione per ciascuno
  (E economia di contesto, F orientamento al ragionamento, G continuità
  collaborativa), allineandolo ai principi presenti nello SKILL.md dalla
  v1.4–v1.7. Aggiornati versione nello SKILL.md e MANIFEST (byte + SHA-256
  ricalcolati e verificati su tutti i file).
- Variazione: patch (~4,8% — metodo: byte delle righe nuove/sostituite sul
  totale byte dei file modificati, 650/13.684 su SKILL.md +
  references/UPSTREAM.md).

## v1.7 — 2026-06-30
- Mitigati i tre limiti **aggredibili** emersi dall'analisi ipercritica della v1.6:
  - **Staleness (D):** L0 ora include `fatti_volatili_da_ricontrollare` — versione
    attiva, stato installazioni, "fatto"/"aperto" — con il modo di riverificarli;
    un timestamp da solo non basta.
  - **Single point of failure (E):** prima di sovrascrivere il documento vivo si
    archivia la copia e **si verifica** che la scrittura sia riuscita; nessuna
    sovrascrittura senza copia confermata.
  - **Provenienza meta-preferenze (G):** vanno marcate `[osservata in questa
    sessione — confermare con l'utente]`, non come regole permanenti.
- Aggiunta sezione "**Limiti noti**" che dichiara i tre limiti **strutturali**
  (autodichiarazione, auto-test ottimista, fossilizzazione) non eliminabili.
- Variazione: minor (~13% del SKILL.md).

## v1.6 — 2026-06-30
- **Principio G — continuità collaborativa / anti-ricicli**: stile/meta-preferenze
  e "Decisioni chiuse — non riaprire"; mappa **difetto→principio** inline.
- Variazione: minor (~13%).

## v1.5 — 2026-06-30
- **Principio F — orientamento al ragionamento**: modello mentale, Definition of
  Done, invarianti, ipotesi da validare.
- Variazione: minor (~14%).

## v1.4 — 2026-06-30
- **Principio E — economia di contesto**: blocco L0 + livelli L1/L2; documento
  unico e vivo con archivio; "Contesto minimo / non ricaricare".
- Variazione: minor (~18%).

## v1.3 — 2026-06-29
- **Principio D — memoria corretta, non cumulativa**; "Correzioni e vicoli ciechi"
  e "Note d'ambiente"; **fallback offline**; meta-file `MANIFEST.md`/`CHANGELOG.md`.
- Variazione: minor (~15%).

## v1.2 — 2026-06-29
- **Pre-flight autoupdate** con riconciliazione upstream e `references/UPSTREAM.md`.
- Variazione: minor (~12%).

## v1.1 — 2026-06-29
- **Principi A/B/C**: esecutore esplicito `[RICHIEDE UTENTE]`, criterio
  completamento/fallimento, percorsi assoluti.
- Variazione: minor (~18%).

## v1.0 — 2026-06-28
- Prima versione Cowork: adattamento della skill `handoff` di Matt Pocock.
  Bilingue it/en, attivazione descrittiva, R8/STATUS.md, salvataggio in cartella
  Windows (mai /tmp, R0.5), redazione GDPR, skill suggerite, template.

## Sviluppi possibili (non implementati)
- Glossario termini di progetto (solo con gergo denso).
- Self-check metacognitivo per il successore (valutare contro E: rischio peso).
- Ripetizione del confronto prestazionale con più esecuzioni per cella e su
  sessioni reali; misura della v2.0.1 e della 2.1.0.
- Limiti strutturali residui (autodichiarazione, rilettura ottimista, validatore
  solo formale): mitigabili solo con un verificatore indipendente.
