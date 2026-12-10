# Agentic SEO — Reference 04: strategia, keyword research e competitor

Verificato al: 2026-12-07 (oltre 120 giorni da questa data, i rilievi che dipendono da questo file portano l'avviso di possibile obsolescenza, R41).

> **Quando leggere questo file:** la richiesta riguarda piani SEO, topical authority, keyword research, intenti, cluster o confronto con i competitor.
> **Procedure contenute:** SEO-PLAN (14), SEO-KEYWORD-RESEARCH (17), SEO-COMPETITORS (12).
> Le regole autorevoli (soglie Core Web Vitals, FAQPage/HowTo, formato dei finding
> Evidence/Confidence/Impact/Fix) restano in `SKILL.md`, sempre in contesto: questo
> file non le ridefinisce. Per le altre procedure v. la tabella di routing di `SKILL.md`.

---

## SEO-PLAN (Strategia SEO e Topical Authority)

**Trigger:** "piano SEO", "strategia SEO", "topical cluster", "SEO 6 mesi"
**Profilo di lettura:** LLM reasoning

### Template Piano SEO (6 mesi)

**FASE 1 — Fondamenta (Mese 1-2)**
- Audit tecnico completo e risoluzione issues critici
- Setup Google Search Console e Analytics 4
- Canonical, robots.txt, sitemap ottimizzati
- Schema Organization + WebSite homepage

**FASE 2 — Topical Authority (Mese 2-4)**
- Keyword research e cluster tematici (procedura completa: § SEO-KEYWORD-RESEARCH di questo file)
- Pillar pages per ogni cluster (lunghezza secondo l'intento; i 2.000+ termini sono un'euristica, Confidence `Hypothesis`)
- Cluster pages collegate alla pillar (lunghezza secondo l'intento, nessuna soglia fissa)
- Internal linking hub-and-spoke

**FASE 3 — E-E-A-T e Contenuto (Mese 3-5)**
- Author pages con schema Person
- Content upgrade pagine ad alto potenziale
- Featured Snippet targeting (AEO)
- GEO: struttura CITE (llms.txt non serve per Google: vedi regola unica in `SKILL.md`)

**FASE 4 — Link Building e Autorita' (Mese 4-6)**
- Digital PR e content linkable
- Guest post su siti settoriali
- Reclaim broken backlinks
- Unlinked brand mentions outreach

### Template per Industry Verticale

**SaaS:**
- Focus: keyword transazionali (pricing, alternatives, vs competitor)
- Schema: SoftwareApplication, Review
- Content: comparison pages, integration pages, use case pages

**E-commerce:**
- Focus: keyword prodotto + categorie + long-tail
- Schema: Product, Offer, AggregateRating
- Content: buying guide, review prodotti, FAQ di categoria come testo in pagina (non FAQPage schema: v. SKILL.md § REGOLE CRITICHE)

**Local Business:**
- Focus: keyword geo-modificate + "[servizio] vicino a me"
- Schema: LocalBusiness con address, openingHours, geo
- Content: location pages (max 30-50), testimonial locali

**Publisher/Media:**
- Focus: topical authority su niche verticale
- Schema: Article, NewsArticle, VideoObject
- Content: breaking news + evergreen + data journalism

**Agenzia:**
- Focus: keyword problema-soluzione + case study
- Schema: Organization, Service, Review
- Content: portfolio, case study, process pages

---

## SEO-KEYWORD-RESEARCH (Ricerca Keyword, Intenti e Cluster)

**Trigger:** "keyword research", "trova keyword", "intento di ricerca", "long tail per [argomento]", "cluster tematici", "quali parole chiave per [settore]"
**Profili di lettura:** Content + LLM reasoning

> Procedura assorbita da seo-optimizer (Modulo 1) nella v.1.1 e riscritta secondo il
> protocollo evidence-based di questa skill: la versione originale produceva volumi e
> difficolta' stimati senza fonte, ed e' questo il punto in cui era debole.

### Regola dura sui numeri (non negoziabile)

Volume di ricerca, keyword difficulty e CPC **non sono deducibili dal ragionamento**:
sono dati proprietari di strumenti terzi. Vale quindi:

- **Nessun numero senza fonte citata.** Mai scrivere "1.900 ricerche/mese" se quel
  valore non e' stato letto da una fonte identificabile e citata nel report.
- Ogni riga della tabella di output porta **Confidence** e **Fonte**:
  - `Confirmed` — dato letto da una fonte citabile: export Search Console/Keyword
    Planner/Ahrefs/Semrush fornito dall'utente, screenshot allegato, pagina pubblica
    con dati di mercato. Indica strumento e data del dato.
  - `Likely` — stima per analogia dichiarata come **banda**, non come cifra secca
    (es. "100-1.000/mese"), con il criterio esplicitato (numero di risultati SERP,
    presenza di annunci, ampiezza del box PAA, stagionalita' nota).
  - `Hypothesis` — nessuna prova: la cella vale `n/d`, non un numero.
- Se non hai **nessuna** fonte quantitativa: consegna comunque la parte deducibile
  dalla SERP (keyword, intenti, long-tail, domande, cluster), scrivi `n/d (nessuna
  fonte)` nelle colonne Volume e Difficolta' e **chiedi all'utente** un export di
  Search Console o dello strumento che usa. Una tabella con `n/d` onesti e' un
  deliverable valido; una tabella con numeri inventati non lo e'.
- La difficolta' puo' essere espressa come giudizio qualitativo motivato
  (`Bassa/Media/Alta` + motivo: autorita' dei domini in top 10, presenza di brand
  nazionali, eta' e profondita' dei contenuti che rankano): in tal caso Confidence
  `Likely` e Fonte "analisi SERP del [data]".

### Procedura

**Step 1 — Raccolta prove (obbligatoria prima di qualsiasi tabella)**
- Input richiesto: argomento o settore, mercato e lingua target, dominio di riferimento.
- web_search sulla keyword seed: annota i **top 10 risultati** (dominio, tipo di
  pagina, formato del contenuto).
- Raccogli dalla SERP: box People Also Ask, ricerche correlate, presenza di annunci
  shopping/lead, featured snippet e suo formato, AI Overview se visibile.
- Se l'utente dispone di Search Console o di un tool, chiedi l'export delle query:
  e' l'unica sorgente `Confirmed` realmente affidabile per il suo dominio.

**Step 2 — Keyword primaria e correlate semantiche**
- Individua **una sola** keyword primaria per pagina di destinazione.
- Estrai i termini semanticamente correlati (LSI) dalle pagine che rankano: entita',
  sinonimi, termini tecnici ricorrenti negli H2 dei top 10.

**Step 3 — Classificazione dell'intento**

Ogni keyword riceve un intento e la **prova SERP** che lo sostiene:

| Intento | Pattern linguistico | Prova nella SERP |
|---|---|---|
| Informational | "come funziona X", "cos'e' X", "guida X" | Articoli, how-to, box PAA ampio, featured snippet definitorio |
| Navigational | "sito ufficiale X", "login X", "X accedi" | Dominio del brand in posizione 1, sitelink |
| Commercial | "migliore X", "X vs Y", "recensione X", "alternative a X" | Comparatori, liste, recensioni, annunci di confronto |
| Transactional | "acquista X", "prezzo X", "prenota X", "X preventivo" | Shopping ads, schede prodotto, form di preventivo |

Se la SERP e' mista, dichiaralo (`intento ibrido: Commercial + Informational`) e indica
quale formato di pagina risponde a entrambi.

**Step 4 — Long-tail**
- Costruisci le varianti a coda lunga (3+ token) da PAA, ricerche correlate,
  autocomplete e dalle domande presenti negli H2 dei competitor.
- Marca come opportunita' quelle con SERP debole (forum, pagine generaliste, nessun
  contenuto dedicato): e' un'inferenza `Likely` con prova "top 10 privo di pagina
  dedicata al [data]".

**Step 5 — Cluster tematici e topical authority**
- Raggruppa le keyword in cluster per intento e per pagina di destinazione.
- Ogni cluster ha **una pillar page** e N cluster page; nessuna keyword primaria
  compare in due pagine diverse (prevenzione della cannibalizzazione).
- Definisci il linking hub-and-spoke fra pillar e cluster: v. `reference/01_tecnico.md` § SEO-LINKS e § SEO-PLAN
  di questo file (Fase 2).

### Tabella di output obbligatoria

| Keyword | Intento | Volume | Difficolta' | Confidence | Fonte | Cluster | Pagina target | Priorita' |
|---|---|---|---|---|---|---|---|---|
| [keyword] | Informational / Navigational / Commercial / Transactional | [numero, banda o n/d] | Bassa/Media/Alta o n/d | Confirmed / Likely / Hypothesis | [strumento + data del dato, "analisi SERP del [data]" oppure "nessuna fonte"] | [nome cluster] | [URL o "da creare"] | 1-10 |

Legenda obbligatoria sotto la tabella:
- `n/d` significa "nessuna fonte disponibile", non "zero" e non "irrilevante".
- `Priorita'` combina intento (piu' vicino alla conversione = piu' alto), fattibilita'
  (difficolta' rilevata) e copertura attuale del dominio; motiva almeno le prime 3 righe.
- Dichiara in testa alla tabella **mercato e lingua** (es. "Italia / it-IT") e la data
  di rilevazione della SERP.

### Mappa dei cluster (output secondario)

```
CLUSTER: [nome tematico]
  Pillar    : [keyword primaria] -> [URL pillar]
  Cluster 1 : [keyword] -> [URL]
  Cluster 2 : [keyword] -> [URL]
  Gap       : [sottotemi senza pagina, con prova: assenti dal sito o assenti nei top 10]
```

### Findings

Se durante la ricerca emergono problemi (cannibalizzazione fra pagine esistenti,
keyword primaria presidiata dalla pagina sbagliata, intento disallineato rispetto al
formato della pagina), consegnali nel formato standard Evidence/Confidence/Impact/Fix
di `reference/05_audit_e_report.md`.

### Domande correlate (PAA) — come trattarle

- Raccogli 5-10 domande dal box PAA e dalle ricerche correlate.
- Diventano H2 con risposta diretta di 40-60 parole: v. `reference/02_contenuto.md` § SEO-AEO e § SEO-GEO
  (framework CITE).
- **Non** tradurle in un blocco FAQPage JSON-LD: vale la regola unica in SKILL.md § REGOLE CRITICHE.
  Le domande qui sono contenuto testuale, non structured data.

### Quality gates

- [ ] Una sola keyword primaria per pagina di destinazione
- [ ] Ogni keyword ha intento classificato con prova SERP
- [ ] Ogni cella numerica ha Confidence e Fonte, oppure `n/d`
- [ ] Nessun volume o difficolta' inventato o privo di data del dato
- [ ] Ogni cluster ha una pillar e almeno due cluster page
- [ ] Nessuna raccomandazione di FAQPage o HowTo prodotta da questa procedura
- [ ] Mercato, lingua e data di rilevazione dichiarati in testa alla tabella

---

## SEO-COMPETITORS (Competitor Gap Analysis)

**Trigger:** "competitor", "gap analysis", "confronto competitor"
**Profilo di lettura:** LLM reasoning

### Procedura

1. Identifica top 3 competitor per la keyword target:
   web_search: `[keyword target]` -> analizza chi e' in posizione 1-3

2. Per ogni competitor, fetch HTML della pagina ranking:
   - Numero e testo heading H2/H3
   - Lunghezza stimata contenuto
   - Sezioni speciali: FAQ, tabelle, video, tool interattivi
   - Schema markup utilizzato

3. Content Gap Matrix:

   | Argomento | Il tuo sito | Comp. A | Comp. B | Comp. C | Gap? |
   |---|---|---|---|---|---|
   | [topic 1] | SI/NO | SI/NO | SI/NO | SI/NO | SI/NO |

4. Proposta di differenziazione:
   - Angolo unico non coperto dai competitor
   - Formato di contenuto superiore (data originali, tool, visualizzazioni)
   - Autorita' specifica (E-E-A-T superiore)
