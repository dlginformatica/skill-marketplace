IDENTITÀ: content-extraction v1.3.0 — codice F5387C — gate 2026-12-07
---
titolo: Formati di output, tabelle per piattaforma ed esempi guidati
progetto: skill-content-extraction
versione: v.1.1
data: 2026-08-06
autori: Gaetano Giarrusso (committente), Claude (operatore)
classificazione: USO INTERNO
---

# 07 — Formati di output, tabelle per piattaforma ed esempi guidati

Caricare questo file **in Fase 4** (generazione delle tabelle) e tenerlo fino alla consegna.
Contiene l'intestazione del report (5.1), i blocchi introduttivi (5.2-5.3), i nove schemi
tabellari per piattaforma (5.4-5.12), il calendario editoriale di sintesi (5.13), l'handoff
agli agenti di scrittura (5.14) e tre esempi guidati compilati (12.1-12.3). La numerazione
è quella storica del SKILL.md e resta valida per i rinvii (§11.2 "almeno una tabella fra
5.4-5.12"). Regole di scoring in `reference/05`, benchmark di piattaforma in `reference/04`,
registri in `reference/06`; gli standard non negoziabili di ogni idea restano nel SKILL.md.

Ogni cella è auto-contenuta: la singola riga deve poter essere passata a un agente di
scrittura senza altro contesto.

---

## 5. Formato di output per piattaforma

### 5.1 Intestazione comune

```
# Report di estrazione contenuti

Fonte: <nome o descrizione>
Tipo di fonte: <video, podcast, articolo, ...>
Durata o estensione: <minuti o parole>
Classificazione fonte: <pubblica, riservata interna, riservata cliente, riservatissima>
Registro selezionato: <professionale, divulgativo, accademico, viral>
Piattaforme: <elenco>
Idee totali: <N>
Periodo di pubblicazione: <intervallo>
Data del report: <YYYY-MM-DD>
Assunzioni fast-path: <se applicabili>
```

### 5.2 Riepilogo della fonte

Due o tre frasi che riassumono temi e angoli principali, in registro coerente con quello scelto, senza tradire la fonte.

### 5.3 Allineamento al pubblico

Tre micro-blocchi:

- Dolori primari toccati dal contenuto.
- Aspirazioni o desideri attivati.
- Linguaggio nativo del pubblico (parole vere che usano).

### 5.4 Tabella Newsletter (Substack, Beehiiv, Mailchimp, newsletter aziendali)

| # | Titolo | Oggetto e-mail | Tipo | Angolo | Punti chiave | Parole stimate | RICE | ICE | Viralità 0-100 | Note di esecuzione |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | <titolo> | <subject line apri-e-mail> | thought leadership / how-to / opinione / serie | <2-3 frasi> | - punto 1 - punto 2 - punto 3 - punto 4 | 800-1.200 | <num> | <num> | <num> | <CTA, immagini, embed, link interni> |

Sotto la tabella, due righe di sintesi:

- "Top pick newsletter": riga consigliata, con motivazione di una o due frasi sull'impatto atteso.
- "Riserve": idee scartate per ridondanza con altre piattaforme o per scarso fit, con motivazione sintetica.

### 5.5 Tabella Substack Notes (e brevi Beehiiv)

| # | Gancio (prima riga) | Tipo nota | Bozza completa (3-6 frasi) | Perché funziona | Trigger emotivo | Viralità 0-100 |
|---|---|---|---|---|---|---|

Tipi nota ammessi: aforisma operativo, osservazione di pattern, contro-tesi, micro-storia, dato sorprendente, micro-tutorial.

### 5.6 Tabella LinkedIn (post lunghi e brevi)

| # | Prima riga (hook) | Angolo professionale | Punti chiave | CTA | Tipo post | Hashtag suggeriti | Caroselli S/N | RICE | ICE | Viralità 0-100 |
|---|---|---|---|---|---|---|---|---|---|---|

Tipi post: storia personale, insight, lezione appresa, lista numerata, contro-tesi, dato + interpretazione, dietro le quinte, manifesto.

Nota: per LinkedIn Italia il prime time medio è martedì e mercoledì 8:00-10:00 e 17:00-19:00; il rendiconto è in reference/04_piattaforme_italiane_benchmark.md.

### 5.7 Tabella Instagram (caroselli, reel, post statici, storie)

| # | Hook (prima slide o primi 3 sec) | Formato (carosello/reel/statico/storia) | Numero slide o durata reel | Script o testo slide | Audio o trend musicale | CTA | Viralità 0-100 |
|---|---|---|---|---|---|---|---|

### 5.8 Tabella TikTok / Reels / YouTube Shorts

| # | Hook 0-3 sec (visivo e parlato) | Concetto chiave | Scaletta beat-by-beat | Durata | Note visive e b-roll | CTA fine video | Sound suggerito | Viralità 0-100 |
|---|---|---|---|---|---|---|---|---|

Per ogni scaletta beat-by-beat il formato richiesto è: 0-3s gancio, 3-15s impostazione, 15-40s sviluppo (3-5 punti), 40-55s svolta o esempio, 55-60s payoff e CTA.

### 5.9 Tabella YouTube long (video lunghi 6-15 minuti)

| # | Titolo SEO | Thumbnail concept | Hook 0-30s | Capitoli (timestamp) | Punti chiave | Cards e end screens | CTA | Note SEO |
|---|---|---|---|---|---|---|---|---|

### 5.10 Tabella X / Threads / BlueSky / Mastodon (thread e post)

Sezione thread:

| # | Tweet 1 (hook) | Struttura del thread (N tweet, beat) | Punti chiave | Closer + CTA | Strategia engagement | Viralità 0-100 |
|---|---|---|---|---|---|---|

Sezione post singoli:

| # | Testo completo (<=280 caratteri) | Tipo (hot take / insight / tip / quote / domanda) | Perché funziona | Viralità 0-100 |
|---|---|---|---|---|

### 5.11 Tabella Podcast (Spreaker, Spotify, podcast indipendenti)

| # | Titolo episodio | Hook 30s | Capitoli (titoli e timestamp stimato) | Ospiti possibili | Domande chiave | Quote estraibili da clip | Durata target | Note SEO podcast |
|---|---|---|---|---|---|---|---|---|

### 5.12 Tabella Slide deck / SlideShare / Pitch one-pager

| # | Titolo deck | Numero slide | Outline slide-by-slide (titolo + bullet 1-2) | Visual concept | Caso d'uso | Note di consegna (PDF, link, evento) |
|---|---|---|---|---|---|---|

### 5.13 Calendario editoriale di sintesi

Tabella finale che ricombina le idee migliori delle singole piattaforme su asse temporale.

| Settimana | Lunedì | Martedì | Mercoledì | Giovedì | Venerdì | Sabato | Domenica |
|---|---|---|---|---|---|---|---|
| Sett. 1 | <piattaforma + titolo> | ... | ... | ... | ... | ... | ... |
| Sett. 2 | ... | ... | ... | ... | ... | ... | ... |
| Sett. 3 | ... | ... | ... | ... | ... | ... | ... |
| Sett. 4 | ... | ... | ... | ... | ... | ... | ... |

A corredo, una "Roadmap di esecuzione" suddivisa in:

- Immediato (questa settimana): top 3 idee con motivazione di priorità.
- Breve termine (prossime due settimane): top 5 idee successive.
- Riserve attivabili: idee di second'ordine che possono coprire imprevisti.

### 5.14 Handoff agli agenti di scrittura

L'output finale chiude con una sezione di handoff esplicita:

```
Per eseguire i brief, instradare a:
- Idee newsletter -> agente newsletter-writer (registro: <registro>)
- Idee social brevi -> agente social-media-writer (piattaforme: <elenco>)
- Idee video -> agente script-shortform-writer (durata: <s>)
- Idee podcast -> agente podcast-prep-writer
```

Quando agenti specifici non sono disponibili, la skill produce il brief in formato richiesto e suggerisce di passarlo a un editor umano o a una skill generica di copywriting.

---

## 12. Esempi guidati

### 12.1 Esempio breve di tabella Newsletter (registro professionale)

| # | Titolo | Oggetto e-mail | Tipo | Angolo | Punti chiave | Parole stimate | RICE | ICE | Viralità | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Tre errori che fanno fallire un progetto ANAC | Tre errori che ogni RUP dovrebbe evitare | thought leadership | Errori frequenti spiegati con esempi reali, taglio operativo | - Definizione vaga del fabbisogno - Sottostima del costo di gestione - Capitolato copiato | 1.000 | 7,8 | 7,2 | 42 | CTA: scarica checklist; immagini: 1 infografica |

### 12.2 Esempio di post LinkedIn (registro divulgativo)

| # | Prima riga | Angolo | Punti chiave | CTA | Tipo | Hashtag | Caroselli | RICE | ICE | Viralità |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Ho speso un anno a inseguire l'agenda perfetta. Ecco cosa ho capito. | Storia personale + lezione operativa | - Le agende non gestiscono te - Le energie sì - Tre regole pratiche | "Cosa funziona per te? Scrivilo nei commenti" | Storia personale | #produttivita #lavoro #management | No | 8,1 | 7,5 | 55 | Pubblicare martedì 8:30 |

### 12.3 Esempio di reel breve (registro viral)

| # | Hook 0-3s | Concetto | Scaletta | Durata | Visivi | CTA | Sound | Viralità |
|---|---|---|---|---|---|---|---|---|
| 1 | "Smettete di parlare di produttività." (taglio a primo piano) | La produttività reale è una conseguenza dell'energia | 0-3s gancio; 3-15s contro-tesi; 15-40s tre esempi; 40-55s payoff; 55-60s CTA | 60s | Cambio tagli ogni 2s, testo overlay | "Seguimi per parte 2" | trending audio italiano | 72 |
