# CHANGELOG — agentic-seo

## 1.4.0 — 2026-12-07 (piano di upgrade del catalogo, ondata 1)

- **FAQPage** (rilievo critico B2): dal 7 maggio 2026 Google non mostra i rich result FAQ per nessun sito; la regola unica ora vieta di raccomandarlo a qualunque tipo di sito, governativo e sanitario compresi. Le FAQ come testo restano raccomandate.
- **llms.txt** (B3): nuova regola unica con due esiti separati (Google: Info senza impatto; agenti: solo controllo dell'errore 5xx), allineata alla guida Google sulla ricerca generativa del 15 maggio 2026; corretti `01_tecnico`, `02_contenuto`, `04_strategia`.
- **Google-Extended** (B4): corretto il nome («GoogleBot-Extended» non esiste) e spiegato che non governa AI Overviews.
- **Metriche** (B5): raccolta tramite fetch dell'endpoint PageSpeed Insights v5, con dati di campo CrUX quando presenti, invece di una ricerca web che non esegue PSI; dati di Search Console e GA4 da connettore se attivo.
- **Date** (B6, B7): eliminati i numeri di versione e le date di riferimento scritti nel corpo; nuovo campo `metadata.riferimenti_verificati_al` e riga «Verificato al» in ogni reference, con avviso di obsolescenza oltre 120 giorni (R41).
- **Terminologia** (B8): report «Indicizzazione delle pagine» al posto di «Coverage Report».
- **Licenze** (B9): nuovo `LICENSE-UPSTREAM.md` con gli avvisi MIT dei due repository di origine, copiati dai loro file LICENSE.
- **Lunghezze** (B10): soglie di parole e di frase riformulate come euristiche con Confidence `Hypothesis`.
- **Punteggio**: il «Score X/100» dell'audit completo è sostituito da conteggi per gravità e giudizio; un punteggio si usa solo con rubrica e dati di campo (proposta 4.5).
- **Verifica finale dei rilievi** (funzione F1): nuovo passo 6 del workflow, che scarta duplicati, declassa i rilievi senza prova e ne riporta il numero.
- **Procedura 18, prontezza per gli agenti AI** (funzione F3) in `01_tecnico.md`, distinta dalla SEO per Google.
- **Confini** con i plugin SEO installati (brightdata, small-business, lovableseo).
- Da fare: collaudo su tre audit reali (sito istituzionale, e-commerce, repository GitHub) con conteggio dei rilievi corretti, non ancora eseguito.

## 1.3.0 — 2026-08-11

- **Dichiarazione di caricamento (N3, release v.11.0)**. Ogni passo che rinvia a un file di questa skill apre il proprio output con `[caricato: <percorso>]`. Nasce dalla prova M1: un fallimento di caricamento era **silenzioso** — la skill si attivava, sembrava funzionare e lavorava su una ricostruzione a memoria. Con la dichiarazione il difetto diventa **visibile all'utente durante il lavoro reale**, che e' l'unico posto dove la produzione si osserva davvero. Costo: nessun byte sulla description.

## 1.2.1 — 2026-08-11

- **Riga di identità (M5, release v.10.0)**. Aggiunta una riga `IDENTITÀ:` con versione e un codice non deducibile dentro un file del pacchetto, e in `SKILL.md` l'istruzione di aprirlo e riportarla alla lettera quando si chiede la versione della skill. Rende **osservabile** la versione effettivamente installata, che prima si poteva solo dedurre dalla description; ed è la stessa tecnica che nella prova M1 ha risolto il caso di un file citato ma mai aperto: si chiede un artefatto producibile solo leggendo. Costo: nessun byte sulla description, quindi nessun costo fisso per sessione.

## 1.2.0 — 2026-08-06 (Ciclo B, dieta token)

Fattorizzazione: il SKILL.md caricato a ogni attivazione passa da 42.134 a 9.553 byte
(-77%). Nessuna procedura eliminata: le 17 restano tutte, spostate in sei reference
tematici caricabili uno alla volta.

- **SKILL.md diventa un router**: workflow evidence-based, formato obbligatorio dei
  finding (Evidence/Confidence/Impact/Fix), tabella di routing a 17 righe con il file
  esatto da leggere per ciascuna richiesta, indice dei reference, regole critiche,
  profili di lettura in forma compatta, comandi rapidi.
- **Nuovi reference** (`reference/`): `01_tecnico.md` (proc. 3, 6, 7, 10, 13),
  `02_contenuto.md` (2, 4, 8, 9, 11), `03_dati_strutturati.md` (5), `04_strategia.md`
  (12, 14, 17), `05_audit_e_report.md` (1, 15 più i due formati di consegna),
  `06_github.md` (16). Raggruppamento per affinità d'uso: chi chiede una cosa carica
  solo il gruppo che serve.
- **Punti autorevoli unici promossi nel router**: soglie Core Web Vitals e regola
  FAQPage/HowTo sono ora nel file sempre in contesto, così nessun reference può
  contraddirle; i reference vi rinviano.
- **Eliminato** il solo materiale ridondante: la descrizione discorsiva dei dieci
  profili di lettura (compressa in dieci righe), la ripetizione del confine con
  content-extraction, sette comandi rapidi che duplicavano riga per riga la tabella di
  routing. Nessuna regola, soglia, checklist o template è stata rimossa.
- **description invariata** (461 byte, riscritta nel Ciclo C e già entro budget).

## 1.1 — 2026-08-06 (assorbimento di seo-optimizer, Ciclo C)

Intervento sottrattivo sul comparto SEO: `seo-optimizer` e `agentic-seo` erano in
collisione totale di trigger e si contraddicevano su un punto tecnico attivo (JSON-LD
FAQPage e HowTo). `agentic-seo` assorbe ciò che in `seo-optimizer` era unico e
utilizzabile; `seo-optimizer` è dismessa (v. `notes/dismissioni-ciclo-c.md`).

- **Nuova Sub-skill 17 — SEO-KEYWORD-RESEARCH.** Migrato il Modulo 1 di seo-optimizer
  (classificazione degli intenti di ricerca, long-tail, cluster tematici, tabella di
  output) e riscritto nello stile delle altre 16 procedure. Aggiunta la parte che
  mancava all'originale: regola dura sui numeri — volume, keyword difficulty e CPC
  richiedono fonte citata e etichetta di confidenza (`Confirmed` / `Likely` come banda
  / `Hypothesis` = `n/d`), classificazione dell'intento con prova SERP, mappa dei
  cluster, quality gates. Aggiunta la riga corrispondente nella tabella di routing e
  tre voci nei comandi rapidi.
- **Nuovo formato di output leggero — Report Standard.** Migrato il Modulo 7 di
  seo-optimizer come alternativa esplicita all'audit completo, con tabella "quando
  usare l'uno o l'altro" e con i vincoli del protocollo di prova che restano validi
  anche nel formato breve.
- **Risolta la contraddizione FAQPage/HowTo.** La regola di `agentic-seo` (FAQPage
  limitato a autorità governo/healthcare dal ago. 2023; HowTo senza rich results dal
  sett. 2023) prevale sulla generazione indiscriminata prevista da seo-optimizer. La
  regola è ora dichiarata in un unico punto autorevole (Sub-skill 5) con la
  distinzione operativa fra FAQ come contenuto testuale (raccomandate) e FAQPage come
  structured data (no). Sub-skill 17 e Report Standard vi rinviano esplicitamente.
- **Deduplicazione.** Soglie Core Web Vitals: valori numerici presenti ora solo nella
  sezione "SOGLIE CORE WEB VITALS" (punto autorevole); la checklist della Sub-skill 15
  e la Sub-skill 1 rinviano. Regole FAQ/HowTo: da tre punti a un punto autorevole
  (Sub-skill 5) più rinvii in Regole critiche e Sub-skill 8. La tabella "Regole
  critiche" ha ora una terza colonna con il punto autorevole di ciascuna regola.
- **Onestà strutturale.** Rimossa la formula "16 sub-skills and 10 agents": la skill si
  descrive come **playbook con 17 procedure** inline. I dieci "agenti specialisti" sono
  rinominati **profili di lettura del problema**, con nota esplicita che non sono agenti
  eseguibili né processi paralleli; le etichette `**Agente:**` / `**Agenti:**` delle
  procedure e la terza colonna della tabella di routing sono allineate.
- **Description del frontmatter riscritta in italiano** (era in inglese), coerente con
  il resto del parco skill: trigger reali, keyword research ora effettivamente presente,
  clausola di confine verso `content-extraction` per il repurposing editoriale di
  contenuti long-form. 461 byte.
- **Frontmatter:** `name` normalizzato a slug `agentic-seo`; aggiunto `metadata` con
  `version: 1.1` e `updated: 2026-08-06`.
- Non fattorizzato in router + reference: fuori scope (dieta token, Ciclo B). Il file
  resta monolitico e più grande di prima.

## 1.0 — data non dichiarata nel file originale

- Conversione per Claude Desktop / Cowork di Bhanunamikaze/Agentic-SEO-Skill (MIT),
  a sua volta basata su AgriciDaniel/claude-seo: script sostituiti da web_search +
  fetch, protocollo evidence-based Evidence/Confidence/Impact/Fix, 16 procedure inline,
  regole aggiornate a feb. 2026 (INP, E-E-A-T QRG sett. 2025 + core update dic. 2025).
