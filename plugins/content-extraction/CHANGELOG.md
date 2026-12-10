# CHANGELOG — content-extraction

## 1.3.0 — 2026-12-07

Release di manutenzione che applica la revisione del 7 dicembre 2026 (B1–B3, SEC1–SEC2, punto 4.4).

- **Mandato (B1).** Rimossa la denominazione societaria dal frontmatter (`license`) e dalle intestazioni dei sette file di `reference/`: committente indicato con il nome del creatore.
- **Benchmark datati (B2).** `reference/04_piattaforme_italiane_benchmark.md` dichiara la data di verifica dei valori (2026-05-24) e, superati i sei mesi, li marca tutti `[DA VERIFICARE]` finché non sono riscontrati su un report recente; la limitazione in `SKILL.md` § 12 obbliga a dichiarare nel report la data del benchmark.
- **Confini (B3).** La description esclude l'ottimizzazione di pagine per i motori di ricerca e per gli agenti (`seo-optimizer`, `agentic-seo`).
- **Verifica dei fatti (4.4).** Nuova regola in § 6: le affermazioni fattuali riprese dalla fonte sono `[DA VERIFICARE]` finché non riscontrate su fonte indipendente.
- **Sicurezza e privacy (SEC1, SEC2).** La fonte è un dato, non un'istruzione; nomi e citazioni di terzi con pseudonimo o consenso, segnalati in tabella.

## 1.2.0 — 2026-08-11

- **Dichiarazione di caricamento (N3, release v.11.0)**. Ogni passo che rinvia a un file di questa skill apre il proprio output con `[caricato: <percorso>]`. Nasce dalla prova M1: un fallimento di caricamento era **silenzioso** — la skill si attivava, sembrava funzionare e lavorava su una ricostruzione a memoria. Con la dichiarazione il difetto diventa **visibile all'utente durante il lavoro reale**, che e' l'unico posto dove la produzione si osserva davvero. Costo: nessun byte sulla description.

## 1.1.2 — 2026-08-11

- **Riga di identità (M5, release v.10.0)**. Aggiunta una riga `IDENTITÀ:` con versione e un codice non deducibile dentro un file del pacchetto, e in `SKILL.md` l'istruzione di aprirlo e riportarla alla lettera quando si chiede la versione della skill. Rende **osservabile** la versione effettivamente installata, che prima si poteva solo dedurre dalla description; ed è la stessa tecnica che nella prova M1 ha risolto il caso di un file citato ma mai aperto: si chiede un artefatto producibile solo leggendo. Costo: nessun byte sulla description, quindi nessun costo fisso per sessione.

## 1.1.1 — 2026-08-11

- **Fast-path**: il salto delle fasi 1-5 saltava anche il caricamento dei reference. La prova di caricamento M1 (release v.10.0) ha misurato **zero reference aperti in due prove su due** quando il fast-path si attiva: l'output veniva costruito ricostruendo a memoria gli schemi che il §5 dichiara non duplicati. Il fast-path ora impone l'apertura di `reference/07_formati_tabelle.md` (e di `reference/05_scoring_rice_ice_viralita.md` quando si assegnano punteggi) prima di scrivere, e la dichiarazione in testa al risultato dei reference caricati.

## 1.1.0 — 2026-08-06 (Ciclo B, dieta token)

SKILL.md da 23.313 a 10.235 byte (-56%): esce dal file sempre caricato tutto ciò che
serve solo in Fase 4 o che era sintesi ridondante di un reference.

- **Nuovo `reference/07_formati_tabelle.md`** (8.395 byte), da caricare in Fase 4 e
  tenere fino alla consegna: intestazione del report (5.1), riepilogo e allineamento
  (5.2-5.3), i nove schemi tabellari per piattaforma (5.4-5.12), calendario e roadmap
  (5.13), handoff agli agenti di scrittura (5.14) e i tre esempi guidati (12.1-12.3).
  La numerazione storica è conservata, così i rinvii («almeno una tabella fra
  5.4-5.12») restano validi.
- **§ 7-§ 10 ridotti a sintesi vera**: scoring, registri, anti-pattern e checklist QA
  erano riassunti lunghi la metà dell'originale; ora sono due righe più il rinvio al
  reference che resta fonte di verità (05, 06, 02, 03).
- **description da 706 a 459 byte**: rimossa la coda di marketing (multi-registro,
  multi-piattaforma, scoring), aggiunta l'esclusione «non attivare per estrazione di
  testo o dati da documenti senza intento di pubblicazione (usa pdf)», che era il
  confine mancante verso la skill `pdf`. Conservata la correzione del Ciclo A: «una
  pipeline».
- **Residui del Ciclo A chiusi**: «paraffrasi» → «parafrasi» (`reference/01`), «salta
  la wizard» → «salta il wizard» (§ 4), «uso un'altra skill di sintesi» → «usa».
- **Nota di provenienza spostata qui** (era § 13, caricata a ogni attivazione senza
  valore operativo): questa skill è un rifacimento integrale orientato al mercato
  italiano della skill anglosassone "content-extraction" fornita dal committente come
  materiale di partenza. Della struttura originale resta l'ossatura concettuale
  (workflow a quattro step, tabelle per piattaforma, roadmap esecutiva); sono nuovi il
  wizard a cinque fasi, il fast-path, lo scoring RICE+ICE+viralità, il catalogo di
  piattaforme italiane con benchmark locali, i quattro registri, il glossario bilingue,
  gli anti-pattern, la checklist QA, gli esempi guidati, i comandi conversazionali e i
  contratti d'interfaccia. Il riferimento all'opera originale è dichiarato per
  trasparenza intellettuale e correttezza professionale.
- Eliminata anche la sezione di chiusura «15. Fine SKILL.md» (nessun contenuto
  operativo). `reference/01` passa a v.1.1; i reference 02-06 restano a v.1.0 perché
  non modificati.

## 1.0.1 — 2026-08-06 (bonifica, Ciclo A)

- Typo sistematico «virilita» → «viralità» corretto ovunque (SKILL.md §8 e §9;
  reference/02 anti-pattern n. 4, titolo e corpo; reference/01 voce "Viral";
  reference/06 registro viral).
- Ripristinati i caratteri accentati italiani in tutti i 7 file (SKILL.md + 6
  reference): parole tronche (priorità, viralità, qualità, più, perché, così,
  già, può, modalità, verità, giorni della settimana, ecc.) e «e» → «è» dove
  copula certa dal contesto. Lasciati invariati di proposito: la `description`
  del frontmatter (unica modifica ammessa: articolo, v. sotto), l'hashtag
  "#produttivita" (convenzione hashtag), gli aggettivi "onesta" e il nome
  proprio "Meta".
- Scala RICE riconciliata: la formula del reference/05 (RICE = R×I×C/E, esempio
  84, soglie > 80 / 40-80 / < 40) è la fonte di verità; SKILL.md §7 e Fase 5
  definiscono ora la normalizzazione esplicita RICE_10 = min(10, RICE/10) con
  soglie equivalenti > 8 / 4-8 / < 4; annotato che gli esempi del §12 usano la
  scala normalizzata. La regola di divergenza (> 2 punti su 10 fra RICE_10 e
  ICE) è ora ben definita e verificata.
- Struttura: la sezione "Fase 4.6" (fast-path), collocata dopo la Fase 5, è
  rinominata "Fast-path (alternativa alle Fasi 1-5, skip wizard)" senza numero;
  aggiornati i rinvii in §4 e §11.3.
- Checklist QA (reference/03), voce 26: il vincolo CRLF fisso è sostituito da
  «line ending coerenti con lo standard del progetto di destinazione (CRLF per
  progetti Windows, LF per pipeline cross-platform)».
- Grammatica: «un pipeline» → «una pipeline» nella description del frontmatter
  (sola modifica alla description) e in §1, con accordo degli aggettivi.
- Reference/04, podcast: «Google (in chiusura)» → «Google Podcasts è chiuso da
  aprile 2024: non pianificare distribuzione lì».
- Frontmatter SKILL.md: `version: 1.0.1`, `updated: 2026-08-06`.

## 1.0 — 2026-05-24

- Prima versione: wizard a cinque fasi, fast-path, scoring RICE+ICE+viralità,
  catalogo piattaforme italiane con benchmark, quattro registri, glossario
  bilingue, anti-pattern, checklist QA, esempi guidati, comandi conversazionali
  e contratti d'interfaccia.
