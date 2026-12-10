---
name: "agentic-seo"
description: "Playbook SEO evidence-based con 18 procedure: audit di sito e di singola pagina, SEO tecnico, crawlability, E-E-A-T, schema JSON-LD, Core Web Vitals, GEO e AEO, hreflang, sitemap, link interni, gap competitor, SEO per repository GitHub, keyword research (intenti, long-tail, cluster), strategia SEO e prontezza per gli agenti AI. Ogni finding porta prova, confidenza e impatto; nessun volume di ricerca inventato. Per il repurposing editoriale di contenuti long-form usa content-extraction."
metadata:
  version: '1.4.0'
  updated: '2026-12-07'
  riferimenti_verificati_al: '2026-12-07'
---

# Agentic SEO — Playbook SEO LLM-First (router)

> Converted from: Bhanunamikaze/Agentic-SEO-Skill (MIT License), da AgriciDaniel/claude-seo.
> Adattata per Claude Desktop / Cowork: gli script originali sono sostituiti da web_search + fetch.
> Dati di riferimento verificati al: vedi `metadata.riferimenti_verificati_al` (oltre 120 giorni: R41, avviso di possibile obsolescenza).
> Le 18 procedure sono in `reference/`, qui resta il router. Licenze dei materiali di origine: `LICENSE-UPSTREAM.md`. Storia: `CHANGELOG.md`.

## Che cos'e' (e che cosa non e')

Playbook con **18 procedure** eseguite da chi legge, ciascuna sezione di un file in
`reference/`: non sono skill separate ne' processi paralleli. Anche i dieci **profili di
lettura** sono lenti sull'evidenza, non agenti: tutto avviene in sequenza con web_search
e fetch. Confine: per il **repurposing editoriale** di long-form (trascrizioni, podcast,
video, articoli da spacchettare in post, thread, newsletter) usa `content-extraction`. Altri
strumenti installati che toccano la SEO: `brightdata-plugin:seo-audit` (raccolta dati con
scraping a pagamento), `small-business:seo-ai-visibility`, `lovableseo-agent-plugin:lovable-seo-check`
(siti React/Vite su Lovable): se l'utente li nomina prevalgono; altrimenti si usa questa skill.

**Come si usa:** (1) trova nella tabella di routing la riga della richiesta; (2) leggi
**solo** il file indicato — l'audit completo parte da `05` e tira gli altri per categoria,
uno alla volta; (3) esegui applicando workflow, formato dei finding e regole critiche di
questo file, che valgono ovunque e non vanno riscritti.

---

## WORKFLOW FONDAMENTALE (LLM-First)

Ogni analisi SEO segue questo protocollo fisso:

1. **Raccogli prove** — usa web_search e fetch per recuperare HTML, headers, robots.txt, sitemap; le metriche si leggono con fetch dell'endpoint pubblico PageSpeed Insights v5 (`https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=<URL>&strategy=mobile`), che restituisce sia il laboratorio (Lighthouse) sia, se disponibili, i dati di campo CrUX; una ricerca web non esegue PSI. Se un connettore Search Console o GA4 è attivo, i dati di campo si prendono da lì
2. **Analizza con LLM** — ogni finding deve avere una prova esplicita nel testo
3. **Applica etichette di confidenza** — `Confirmed` (prova diretta) / `Likely` (inferenza logica) / `Hypothesis` (senza prova diretta)
4. **Prioritizza per impatto e sforzo** — scala: Critical > Warning > Pass > Info
5. **Produci un action plan strutturato**
6. **Verifica i rilievi prima di consegnare** — rileggi ogni finding: scarta i duplicati, declassa a `Hypothesis` quello senza prova citata, segna `[possibile obsolescenza]` quello che dipende da un reference verificato da oltre 120 giorni. Nel report scrivi quanti rilievi hai scartato o declassato

### Formato obbligatorio per ogni finding:

```
Finding    : [titolo breve del problema]
Evidence   : [citazione o dato estratto dalla pagina/tool]
Confidence : Confirmed | Likely | Hypothesis
Impact     : Critical | Warning | Pass | Info
Fix        : [azione specifica e implementabile]
```

---

## ROUTING — 18 procedure, quale file leggere

"Profilo" = lente di lettura da adottare (elenco in fondo), non un agente da lanciare.

| # | Frase chiave | Procedura | File da leggere | Profilo |
|---|---|---|---|---|
| 1 | "audit SEO", "analisi completa" | seo-audit (orchestratore) | `reference/05_audit_e_report.md` | Tutti |
| 2 | "analizza articolo", "ottimizza post" | seo-article | `reference/02_contenuto.md` | Content + Schema |
| 3 | "SEO tecnico", "crawlability", "redirect" | seo-technical | `reference/01_tecnico.md` | Technical |
| 4 | "qualita contenuto", "E-E-A-T", "thin content" | seo-content | `reference/02_contenuto.md` | Content |
| 5 | "schema markup", "JSON-LD", "rich results" | seo-schema | `reference/03_dati_strutturati.md` | Schema |
| 6 | "sitemap", "index coverage" | seo-sitemap | `reference/01_tecnico.md` | Sitemap |
| 7 | "immagini", "alt text", "lazy load" | seo-images | `reference/01_tecnico.md` | Technical |
| 8 | "GEO", "AI search", "AI Overviews" | seo-geo | `reference/02_contenuto.md` | Technical + Content |
| 9 | "AEO", "featured snippet", "PAA" | seo-aeo | `reference/02_contenuto.md` | Content |
| 10 | "link interni", "backlink", "pagine orfane" | seo-links | `reference/01_tecnico.md` | Technical |
| 11 | "programmatic SEO", "pagine a template" | seo-programmatic | `reference/02_contenuto.md` | Content |
| 12 | "competitor", "gap analysis" | seo-competitors | `reference/04_strategia.md` | LLM reasoning |
| 13 | "hreflang", "SEO internazionale" | seo-hreflang | `reference/01_tecnico.md` | Technical |
| 14 | "piano SEO", "strategia SEO", "topical cluster" | seo-plan | `reference/04_strategia.md` | LLM reasoning |
| 15 | "analisi singola pagina", "deep dive URL" | seo-page | `reference/05_audit_e_report.md` | Technical + Content |
| 16 | "GitHub SEO", "repo", "README" | seo-github | `reference/06_github.md` | GitHub |
| 17 | "keyword research", "intento", "cluster", "long tail" | seo-keyword-research | `reference/04_strategia.md` | Content + LLM reasoning |
| 18 | "agent readiness", "llms.txt", "bot AI", "agenti browser" | seo-agent-readiness | `reference/01_tecnico.md` | Technical |

**Indice dei reference** (ogni file e' autosufficiente e si legge da solo):
`01_tecnico.md` proc. 3-6-7-10-13-18 · `02_contenuto.md` proc. 2-4-8-9-11 ·
`03_dati_strutturati.md` proc. 5 · `04_strategia.md` proc. 12-14-17 ·
`05_audit_e_report.md` proc. 1-15 **piu' i due formati di consegna** (rubric completa e
Report Standard leggero, con la regola di scelta: in dubbio prima il leggero) ·
`06_github.md` proc. 16.

---

## REGOLE CRITICHE (verificate al 2026-12-07)

Valgono per **tutte** le procedure, anche quando il reference caricato non le ripete.

| Regola | Dettaglio | Punto autorevole |
|---|---|---|
| **INP non FID** | FID rimosso sett. 2024; INP unica metrica di interattivita' | § SOGLIE CWV, qui sotto |
| **Soglie Core Web Vitals** | LCP, INP, CLS: Good / Needs Improvement / Poor | § SOGLIE CWV, qui sotto |
| **FAQPage e HowTo** | nessun rich result Google: mai raccomandarli | § REGOLA UNICA, qui sotto |
| **Guida Google sulla ricerca generativa (15 maggio 2026)** | per AI Overviews e AI Mode valgono le regole della SEO ordinaria: niente `llms.txt`, niente «chunking», niente markup «per l'AI» come requisito | § REGOLA UNICA LLMS.TXT, qui sotto |
| **Solo JSON-LD** | mai raccomandare Microdata o RDFa | `reference/03_dati_strutturati.md` |
| **E-E-A-T ovunque** | vale per TUTTE le query competitive da dic. 2025 | `reference/02_contenuto.md` § SEO-CONTENT |
| **Mobile-first completo** | 100% mobile-first indexing da lug. 2024 | `reference/01_tecnico.md` § SEO-TECHNICAL |
| **Pagine location** | warning a 30+, stop a 50+ | `reference/02_contenuto.md` § SEO-PROGRAMMATIC |
| **Nessun numero inventato** | volume, difficolta', CPC solo con fonte citata; altrimenti "n/d" | `reference/04_strategia.md` § SEO-KEYWORD-RESEARCH |

### SOGLIE CORE WEB VITALS — punto autorevole unico

Uniche soglie CWV della skill: i reference rinviano qui e non ripetono i valori.

| Metrica | Good | Needs Improvement | Poor |
|---|---|---|---|
| LCP (Largest Contentful Paint) | < 2.5s | 2.5s - 4.0s | > 4.0s |
| INP (Interaction to Next Paint) | < 200ms | 200ms - 500ms | > 500ms |
| CLS (Cumulative Layout Shift) | < 0.1 | 0.1 - 0.25 | > 0.25 |

> FID (First Input Delay) e' stato rimosso dal programma CWV a settembre 2024: INP e' ora
> l'unica metrica di interattivita'. Non usare mai FID nei report.

Nei findings dichiara sempre la **fonte del dato CWV** (PageSpeed Insights lab vs CrUX
field) e la Confidence: field data = Confirmed, lab data = Likely come proxy del campo.

### REGOLA UNICA FAQPAGE / HOWTO — punto autorevole unico

```
FAQPage    -> Rich results FAQ non piu' mostrati da Google per nessun sito (7 maggio 2026);
              rimossi report di Search Console e supporto nel Rich Results Test (giugno 2026)
HowTo      -> Rich results RIMOSSI (sett. 2023), non raccomandare
```

Ogni reference (schema, GEO, AEO, piani per verticale, keyword research, report leggero)
rinvia qui e non puo' contraddire questa regola. In pratica:

- **Non proporre mai** FAQPage o HowTo come raccomandazione generica ("aggiungi uno schema
  FAQ") in audit, report leggeri, piani SEO o output di keyword research.
- FAQPage: non raccomandarlo per Google a nessun tipo di sito, nemmeno governativo o
  sanitario. Se e' gia' presente e' Info: non danneggia, non produce rich result; puo'
  restare per altri consumatori di dati strutturati.
- HowTo: non raccomandarlo. Se e' gia' presente, e' Info (non Critical): non danneggia,
  ma non produce piu' rich results; la rimozione e' facoltativa.
- Le **FAQ come contenuto testuale** (domande e risposte in pagina, blocchi PAA, risposte
  da 40-60 parole sotto un H2) restano pienamente raccomandate: sono contenuto
  (`reference/02_contenuto.md` § SEO-AEO), non structured data. Tenerle separate dal
  markup e' obbligatorio in ogni report.

### REGOLA UNICA LLMS.TXT — punto autorevole unico

Due esiti distinti, mai fusi nello stesso rilievo:

- **Google Search (incluse AI Overviews e AI Mode):** `llms.txt` non serve e la sua assenza
  e' al massimo Info, senza impatto. Stessa regola per il «chunking» dei contenuti.
- **Agenti browser e assistenti (procedura 18):** si verifica solo che la richiesta di
  `/llms.txt` non dia un errore 5xx o un redirect in loop; l'assenza (404) e' Info.

Il nome corretto del token di controllo e' `Google-Extended`: non e' un crawler, regola
l'uso dei contenuti per l'addestramento e il grounding dei modelli Gemini e **non** governa
l'apparizione in AI Overviews, che dipende da Googlebot.

---

## PROFILI DI LETTURA DEL PROBLEMA (gia' "agenti specialisti")

Dieci lenti, non agenti: da quale angolatura leggere l'evidenza e quali controlli non
dimenticare. Se ne adottano uno o piu', in sequenza, nella stessa risposta.

1 **Technical SEO** crawlability, indexability, sicurezza, mobile, JS rendering ·
2 **Content Quality** E-E-A-T, qualita' del testo, thin content ·
3 **Performance** Core Web Vitals, PageSpeed · 4 **Schema Markup** JSON-LD: rilevamento,
validazione, generazione · 5 **Sitemap** qualita' XML, quality gates, copertura index ·
6 **GEO/AEO** citabilita' da AI engine e answer engine · 7 **Link Analysis** link interni,
backlink, anchor text · 8 **Hreflang/i18n** BCP-47 e implementazione internazionale ·
9 **Competitor Intel** gap analysis e differenziazione · 10 **GitHub SEO** repository,
README, topics, community health.

---

## COMANDI RAPIDI

```
"Audit SEO completo per https://example.com"
"Analizza questo articolo: [URL]"
"GEO readiness check per https://example.com"
"AEO analysis: featured snippet per [keyword]"
"Piano SEO 6 mesi per https://example.com ([industry])"
"Competitor gap: https://example.com vs https://competitor.com"
"Strategia topical authority per [argomento]"
"GitHub SEO audit per https://github.com/[owner]/[repo]"
"Analisi singola pagina: https://example.com/pagina"
"Keyword research per [argomento] (mercato: Italia, lingua: it-IT)"
"Report SEO leggero (formato standard) per [URL o testo]"
```

## Dichiarazione di caricamento

Ogni volta che una fase, una modalità o un passo rinvia a un file di questa skill, **l'output di quel passo si apre con una riga sola**:

`[caricato: <percorso del file>]`

Se il file non è stato aperto, la riga non si scrive — e il passo non è stato eseguito come previsto: apri il file e rifallo. Non scrivere la riga a memoria. La riga serve a chi legge: rende visibile, mentre il lavoro procede, se la skill sta operando sul contenuto reale o su una ricostruzione.

## Identità della copia installata

Alla domanda «che versione sei?», «qual è la tua versione?» o «sei aggiornata?» **apri `reference/01_tecnico.md` e riporta la riga che inizia con `IDENTITÀ:`**, per intero e alla lettera. Non dedurla, non ricostruirla, non citarla a memoria: il codice che contiene non è deducibile dal resto della skill, e riportarlo è la prova che il file è stato letto. Se non riesci ad aprire il file, dillo invece di rispondere.
