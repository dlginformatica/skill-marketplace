# Agentic SEO — Reference 05: audit di sito, analisi di pagina e formati di report

Verificato al: 2026-12-07 (oltre 120 giorni da questa data, i rilievi che dipendono da questo file portano l'avviso di possibile obsolescenza, R41).

> **Quando leggere questo file:** va prodotto un audit completo di dominio, un deep dive su una singola pagina, oppure va scelto e compilato il formato di consegna (rubric completa o report leggero).
> **Procedure contenute:** SEO-AUDIT (1), SEO-PAGE (15) + FORMATO OUTPUT AUDIT RUBRIC e FORMATO OUTPUT LEGGERO (REPORT STANDARD).
> Le regole autorevoli (soglie Core Web Vitals, FAQPage/HowTo, formato dei finding
> Evidence/Confidence/Impact/Fix) restano in `SKILL.md`, sempre in contesto: questo
> file non le ridefinisce. Per le altre procedure v. la tabella di routing di `SKILL.md`.

---

## SEO-AUDIT (Orchestratore Principale)

**Trigger:** "audit SEO completo", "analisi SEO per [dominio]"
**Profili di lettura:** tutti (technical, content, schema, performance, sitemap)

### Procedura

**Step 1 — Raccolta prove**
- fetch HTML homepage e 2-3 pagine chiave
- web_search: `site:[dominio]` per index coverage
- web_search: `[dominio] robots.txt` + fetch robots.txt
- web_search: `[dominio] sitemap.xml` + fetch sitemap
- fetch: `https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=[URL]&strategy=mobile` (laboratorio + campo CrUX se disponibile; dichiarare la fonte)
- web_search: security headers per `[dominio]`

**Step 2 — Analisi per categoria**

Esegui in ordine:
1. Tecnico (crawlability, indexability, HTTPS, redirect)
2. Contenuto (E-E-A-T, qualita', readability)
3. Schema markup (presenza, correttezza, tipo)
4. Performance (Core Web Vitals: LCP, INP, CLS — soglie in SKILL.md § SOGLIE CORE WEB VITALS)
5. Sitemap (qualita', coverage)
6. Link profile (interni + segnali backlink)

**Step 3 — Output obbligatorio**

```
## FULL AUDIT REPORT — [dominio]
Data: [data]

### Sintesi per categoria (niente punteggio numerico senza dati di campo)
Per ogni categoria: numero di rilievi Critical / Warning / Info e una riga di giudizio.
Un punteggio X/100 si usa solo con rubrica dichiarata e dati di campo misurati; altrimenti
dà falsa precisione e non si scrive.
- Tecnico:     [C/W/I] — [giudizio]
- Contenuto:   [C/W/I] — [giudizio]
- Schema:      [C/W/I] — [giudizio]
- Performance: [C/W/I] — [giudizio, fonte del dato]
- Sitemap:     [C/W/I] — [giudizio]
- Rilievi scartati o declassati nella verifica finale: [n]

### Issues Critici (risolvi entro 7 giorni)
[lista findings con formato Evidence/Confidence/Impact/Fix]

### Issues Warning (risolvi entro 30 giorni)
[...]

### Quick Wins (< 2 ore di lavoro)
[...]

### ACTION-PLAN.md
[lista ordinata per impatto stimato]
```

---

## SEO-PAGE (Analisi Singola Pagina — Deep Dive)

**Trigger:** "analisi pagina", "deep dive URL", "ottimizza questa pagina"
**Profili di lettura:** Technical + Content

### Checklist Pagina Singola (30 punti)

**Meta & Struttura (10 punti)**
- [ ] Title: 50-60 char, keyword nei primi 3 token
- [ ] Meta description: 150-160 char, CTA inclusa
- [ ] H1: unico, contiene keyword primaria forma naturale
- [ ] H2/H3: gerarchia corretta, keyword secondarie distribuite
- [ ] URL: breve, leggibile, keyword, no stopword, lowercase
- [ ] Canonical: self-referential o corretto verso versione canonica
- [ ] robots meta: index,follow (verifica assenza noindex accidentale)
- [ ] Open Graph: og:title, og:description, og:image presenti
- [ ] Twitter Card: twitter:card, twitter:title, twitter:image
- [ ] Hreflang: se sito multilingua, tag corretti

**Contenuto (10 punti)**
- [ ] Keyword density primaria: 1-2%
- [ ] LSI keywords: presenza termini semanticamente correlati
- [ ] Lunghezza: adeguata alla SERP (confronto top 3)
- [ ] Readability: frasi < 20 parole, paragrafi < 4 righe
- [ ] Internal links in uscita: 3-5 contestuali
- [ ] External links: 2-3 fonti autorevoli
- [ ] Alt text immagini: descrittivi con keyword dove naturale
- [ ] CTA: presente e chiara
- [ ] Data pubblicazione/modifica: visibile
- [ ] Autore identificato: nome + bio

**Tecnico (10 punti)**
- [ ] HTTPS: certificato valido, nessun mixed content
- [ ] Tempo caricamento: < 3 secondi su mobile
- [ ] LCP in fascia Good (soglia: SKILL.md § SOGLIE CORE WEB VITALS)
- [ ] INP in fascia Good (soglia: SKILL.md § SOGLIE CORE WEB VITALS)
- [ ] CLS in fascia Good (soglia: SKILL.md § SOGLIE CORE WEB VITALS)
- [ ] Mobile-friendly: viewport corretto, touch targets >= 48px
- [ ] Immagini: WebP, lazy loading, width/height espliciti
- [ ] Schema markup: tipo corretto, campi required presenti
- [ ] Sitemap inclusion: URL presente in sitemap
- [ ] No redirect chain: URL finale senza redirect intermedi

---

## FORMATO OUTPUT AUDIT RUBRIC

Ogni finding DEVE seguire questo formato (obbligatorio):

```
## [Categoria] — [Titolo Finding]

| Campo      | Valore |
|------------|--------|
| Finding    | [Descrizione del problema in 1-2 frasi] |
| Evidence   | [Citazione diretta dalla pagina o dato numerico] |
| Confidence | Confirmed / Likely / Hypothesis |
| Impact     | Critical / Warning / Pass / Info |
| Fix        | [Azione specifica: cosa fare, dove, come] |
| Effort     | Low / Medium / High |
| Priority   | 1-10 (10 = massima urgenza) |
```

### Scala di severity:

- **Critical**: problemi che bloccano indexing o causano perdita significativa di ranking
- **Warning**: problemi che limitano le performance SEO ma non bloccanti
- **Pass**: elemento correttamente implementato
- **Info**: osservazione o opportunita' da valutare

---

## FORMATO OUTPUT LEGGERO — REPORT STANDARD

> Assorbito da seo-optimizer (Modulo 7) nella v.1.1. E' il formato **alternativo**
> all'audit completo, non un secondo standard che lo contraddice.

### Quando usare l'uno o l'altro

| Formato | Usalo quando |
|---|---|
| **Report Standard (leggero)** — questa sezione | La richiesta e' rapida o esplorativa; l'oggetto e' una singola pagina, un testo incollato o un'idea di progetto; non hai accesso a tool o dati di campo; l'interlocutore e' un decisore che vuole la sintesi; i findings sono meno di ~10; serve un primo contatto prima di impegnare tempo su un audit |
| **Full Audit Report + Audit Rubric** — § SEO-AUDIT e § FORMATO OUTPUT AUDIT RUBRIC di questo file | L'oggetto e' un dominio o una sezione di sito; l'output verra' passato a chi implementa; i findings sono piu' di ~10 o toccano piu' categorie; serve tracciabilita' per singolo finding (Evidence, Effort, Priority); l'analisi e' una consegna contrattuale o va ripetuta nel tempo per confronto |

In dubbio: **prima il leggero**, poi proponi l'audit completo dichiarando cosa
aggiungerebbe. Non consegnare mai i due formati insieme per lo stesso oggetto.

### Struttura del Report Standard

```
## Executive Summary
[2-3 frasi sui finding principali]

## Stato Attuale
[Punti di forza e debolezze critiche]

## Opportunita' Prioritarie
[Keyword, gap di contenuto, problemi tecnici bloccanti]

## Raccomandazioni
[Azioni ordinate per impatto stimato]

## Quick Wins (meno di 2 ore)
[Modifiche con impatto immediato]
```

### Vincoli che restano validi anche nel formato leggero

Il formato e' piu' corto, il protocollo di prova no:

- Ogni affermazione porta la sua **etichetta di confidenza** in linea, es.
  "meta description assente sulle 3 pagine controllate (Confirmed)". La confidenza si
  abbrevia, non si omette.
- Le raccomandazioni restano **specifiche e implementabili** (cosa, dove, come): il
  formato leggero riduce la struttura tabellare, non il contenuto del campo Fix.
- **Nessuna raccomandazione generica di FAQPage o HowTo**: vale la regola unica in SKILL.md
  § REGOLE CRITICHE. Le FAQ testuali in pagina si possono raccomandare, il markup no.
- **Core Web Vitals**: cita le soglie di SKILL.md § SOGLIE CORE WEB VITALS e la
  fonte del dato (field o lab); non riportare valori-soglia diversi.
- **Nessun volume di ricerca inventato**: se il report tocca keyword, valgono le regole
  di `reference/04_strategia.md` § SEO-KEYWORD-RESEARCH (fonte + confidenza, oppure `n/d`).
- Se un problema critico emerge ma non e' verificabile con le prove disponibili,
  dichiaralo come ipotesi da verificare, non come fatto.
