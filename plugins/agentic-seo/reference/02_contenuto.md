# Agentic SEO — Reference 02: contenuto, E-E-A-T, GEO e AEO

Verificato al: 2026-12-07 (oltre 120 giorni da questa data, i rilievi che dipendono da questo file portano l'avviso di possibile obsolescenza, R41).

> **Quando leggere questo file:** la richiesta riguarda qualita' editoriale, articoli, E-E-A-T, citabilita' da AI engine, featured snippet o pagine generate a template.
> **Procedure contenute:** SEO-ARTICLE (2), SEO-CONTENT (4), SEO-GEO (8), SEO-AEO (9), SEO-PROGRAMMATIC (11).
> Le regole autorevoli (soglie Core Web Vitals, FAQPage/HowTo, formato dei finding
> Evidence/Confidence/Impact/Fix) restano in `SKILL.md`, sempre in contesto: questo
> file non le ridefinisce. Per le altre procedure v. la tabella di routing di `SKILL.md`.

---

## SEO-ARTICLE (Analisi e Ottimizzazione Articoli)

**Trigger:** "analizza articolo", "ottimizza post", "content SEO per [URL]"
**Profili di lettura:** Content + Schema

### Procedura

1. fetch URL articolo — estrai: titolo, H1-H3, lunghezza, date, autore, schema
2. Keyword density: conta occorrenze della keyword target nel testo
3. Struttura heading: gerarchia H1 > H2 > H3 corretta?
4. Readability: frasi e paragrafi brevi come euristica di leggibilita' (Confidence `Hypothesis`: Google non indica lunghezze preferite)
5. Schema: BlogPosting / Article presente con datePublished, author, headline?
6. E-E-A-T: autore identificato con bio? Fonti citate? Data aggiornamento visibile?

### Checklist Articolo

- [ ] H1 unico e contiene keyword primaria
- [ ] Keyword density 1-2% (no stuffing)
- [ ] Meta title 50-60 chars con keyword
- [ ] Meta description 150-160 chars con CTA
- [ ] URL slug breve con keyword
- [ ] Immagini: alt text descrittivi
- [ ] Internal links: 3-5 link contestuali
- [ ] External links: 2-3 fonti autorevoli
- [ ] Schema Article/BlogPosting JSON-LD
- [ ] datePublished + dateModified presenti
- [ ] Author con schema Person e sameAs

---

## SEO-CONTENT (Qualita' Contenuto e E-E-A-T)

**Trigger:** "qualita' contenuto", "E-E-A-T", "Google Quality Rater"
**Profilo di lettura:** Content

### Framework E-E-A-T (Sept 2025 QRG + Dec 2025 Core Update)

**Experience (Esperienza)**
- L'autore dimostra esperienza diretta con l'argomento?
- Presenti esempi reali, dati originali, case study?
- Opinioni basate su utilizzo diretto (non solo ricerca desk)?

**Expertise (Competenza)**
- Autore identificato con nome, cognome, bio?
- Credenziali verificabili (LinkedIn, profilo istituzionale)?
- Articoli firmati con schema Person e sameAs verso profili ufficiali?

**Authoritativeness (Autorita')**
- Il sito e' citato da fonti autorevoli del settore?
- Presenza su Wikipedia, Wikidata?
- Menzioni su media di settore rilevanti?

**Trustworthiness (Affidabilita')**
- HTTPS attivo?
- Privacy policy, cookie policy, contatti raggiungibili?
- Nessun contenuto clickbait o sensazionalistico?
- Per YMYL: accuratezza verificabile, review medica/legale se necessaria?

### Content Quality Gates

- Lunghezza minima per topic competitivo: 1.200+ parole
- Readability score target: 8th-10th grade (Flesch-Kincaid)
- Frasi < 20 parole (media)
- Paragrafi < 4-5 righe
- Ratio testo/HTML > 25%
- Nessun thin content (< 300 parole su pagine indicizzate)
- Nessun contenuto duplicato (near-duplicate > 70% similarita')

---

## SEO-GEO (Generative Engine Optimization)

**Trigger:** "GEO", "AI search", "AI Overviews", "ChatGPT citazioni", "Perplexity"
**Profili di lettura:** Technical + Content

### Framework CITE per essere citati da AI engine

**C — Clear Answer Block**
Dopo ogni H2, inserisci un paragrafo di 40-60 parole che risponde direttamente alla domanda posta dall'heading. Questo e' il blocco che ChatGPT, Perplexity e Google AI Overviews estraggono come risposta.

**I — Include Primary-Source Statistics**
Ogni affermazione quantitativa deve citare fonte + anno espliciti.
- Corretto: "Secondo Statista (2025), X vale Y miliardi"
- Sbagliato: "Il mercato e' in crescita"

**T — Timestamp Freshness**
Aggiungi "Ultimo aggiornamento: [mese anno]" visibile nella pagina. Gli AI engine pesano la freschezza nella selezione delle fonti.

**E — Entity Authority**
Cita esperti reali con nome/cognome, aziende reali, studi verificabili. Contenuti anonimi hanno bassa probabilita' di essere citati da AI.

### Checklist GEO Tecnica

- llms.txt: non e' un requisito GEO per Google (guida del 15 maggio 2026); per gli agenti vedi procedura 18
- GPTBot, ClaudeBot, PerplexityBot permessi in robots.txt? `Google-Extended` (non «GoogleBot-Extended») regola l'addestramento di Gemini, non la presenza in AI Overviews
- Struttura CITE applicata ai contenuti principali?
- Entity markup: Person, Organization con sameAs?
- FAQ come contenuto testuale presenti (non structured data: per FAQPage vale la regola unica in SKILL.md § REGOLE CRITICHE)?
- Citazioni biblio/fonti linkate in maniera verificabile?

---

## SEO-AEO (Answer Engine Optimization)

**Trigger:** "AEO", "featured snippet", "People Also Ask", "Knowledge Panel"
**Profilo di lettura:** Content

### Featured Snippet Optimization

**Tipi di featured snippet e formato richiesto:**

| Tipo | Formato ottimale |
|---|---|
| Definition box | Paragrafo < 58 parole dopo H2 con domanda |
| Numbered list | H2 "Come fare X" + ol con 5-8 step |
| Bulleted list | H2 "Quali sono i migliori X" + ul max 8 voci |
| Table | H2 + markdown table 3-5 colonne, < 10 righe |

**Procedura:**
1. web_search: query target (es. "come fare X")
2. Analizza il featured snippet esistente: tipo, lunghezza, formato
3. Riscrivi il contenuto per battere il formato esistente
4. Aggiungi la risposta diretta nei primi 100 token dopo l'H2

### People Also Ask (PAA) Strategy

1. web_search: query principale
2. Identifica 5-10 domande PAA correlate
3. Aggiungi sezioni H2 per le domande piu' rilevanti
4. Ogni sezione: risposta diretta 40-60 parole + espansione

### Knowledge Panel

- Entity markup Organization/Person con sameAs verso Wikidata/Wikipedia?
- Google Business Profile aggiornato (per local)?
- Profili ufficiali social verificati linkati con sameAs?
- Presenza Wikipedia o Wikidata dell'entita'?

---

## SEO-PROGRAMMATIC (Programmatic SEO Safety)

**Trigger:** "programmatic SEO", "pagine generate", "template pages"
**Profilo di lettura:** Content

### Quality Gates Programmatic

**Regole obbligatorie:**

- Ogni pagina deve avere contenuto unico non-triviale (> 300 parole originali)
- Nessuna pagina quasi-duplicata con solo variazione location/keyword
- Location pages: WARNING a 30+, STOP HARD a 50+
- Thin content check: contenuto deve superare soglia qualita' LLM
- Canonical corretto su template pages
- noindex su pagine di ricerca interna, filtri, parametri URL

**Template Page Checklist:**
- [ ] H1 unico per ogni variazione
- [ ] Meta title e description unici (non solo keyword swap)
- [ ] Contenuto body differenziato (non solo "{city} + template testo fisso")
- [ ] Internal linking contestuale verso la location/topic
- [ ] Schema LocalBusiness corretto per location pages
