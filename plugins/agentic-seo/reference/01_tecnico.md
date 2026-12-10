# Agentic SEO — Reference 01: SEO tecnico e infrastruttura

Verificato al: 2026-12-07 (oltre 120 giorni da questa data, i rilievi che dipendono da questo file portano l'avviso di possibile obsolescenza, R41).
IDENTITÀ: agentic-seo v1.4.0 — codice DC230F — gate 2026-12-07

> **Quando leggere questo file:** la richiesta riguarda crawlability, indicizzazione, sitemap, immagini, link interni o hreflang.
> **Procedure contenute:** SEO-TECHNICAL (3), SEO-SITEMAP (6), SEO-IMAGES (7), SEO-LINKS (10), SEO-HREFLANG (13).
> Le regole autorevoli (soglie Core Web Vitals, FAQPage/HowTo, formato dei finding
> Evidence/Confidence/Impact/Fix) restano in `SKILL.md`, sempre in contesto: questo
> file non le ridefinisce. Per le altre procedure v. la tabella di routing di `SKILL.md`.

---

## SEO-TECHNICAL (Audit Tecnico)

**Trigger:** "SEO tecnico", "crawlability", "indexability", "redirect checker"
**Profilo di lettura:** Technical

### Checklist Tecnica Completa

**Crawlability**
- robots.txt: Disallow accidentali su CSS/JS/risorse critiche?
- Sitemap: riferita in robots.txt?
- Canonical: ogni pagina ha self-referential canonical o canonical corretto?
- Noindex: pagine importanti erroneamente escluse dall'index?
- Redirect: catene redirect (A>B>C)? Redirect loop? 302 dove serve 301?
- Pagine orfane: pagine senza link interni in entrata?

**HTTPS & Sicurezza**
- HTTPS attivo con certificato valido?
- Mixed content (risorse HTTP su HTTPS)?
- Security headers: HSTS, X-Content-Type-Options, X-Frame-Options?
- Redirect HTTP -> HTTPS funzionante?

**Struttura URL**
- URL leggibili e privi di parametri inutili?
- Profondita' massima: pagine importanti raggiungibili in < 3 clic?
- URL con caratteri speciali o uppercase?

**JS Rendering**
- Contenuto critico visibile senza JS?
- Google Search Console, report «Indicizzazione delle pagine» (ex «Copertura»): errori di rendering?

**AI Crawler Access (per GEO)**
- llms.txt: nessun effetto su Google Search; per gli agenti solo «non da' errore» (regola unica in `SKILL.md`)
- GPTBot, ClaudeBot, PerplexityBot permessi in robots.txt? Il token `Google-Extended` regola l'addestramento dei modelli Gemini, non AI Overviews
- IndexNow configurato per notifica rapida aggiornamenti?

---

## SEO-SITEMAP (Analisi XML Sitemap)

**Trigger:** "sitemap", "XML sitemap audit"
**Profilo di lettura:** Sitemap

### Procedura

1. fetch `[dominio]/sitemap.xml` e `[dominio]/sitemap_index.xml`
2. Conta URL totali nella sitemap
3. Verifica:
   - Tutti gli URL usano HTTPS (nessun HTTP)?
   - URL con noindex inclusi per errore?
   - URL con redirect 301/302 inclusi (devono puntare alla destinazione)?
   - lastmod accurato e aggiornato?
   - Compressione gzip applicata (sitemap.xml.gz)?
   - Sitemap referenziata in robots.txt?
   - Dimensione: max 50.000 URL o 50MB per file (usare sitemap index se > 50k)

### Quality Gates

- Nessun URL 4xx o 5xx nella sitemap
- Nessun URL con noindex nella sitemap
- lastmod non piu' vecchio di 12 mesi per contenuto evergreen
- Image sitemap presente per siti con forte componente visiva

---

## SEO-IMAGES (Ottimizzazione Immagini)

**Trigger:** "immagini SEO", "alt text", "lazy loading", "image optimization"
**Profilo di lettura:** Technical

### Checklist Immagini

**Alt Text**
- Ogni immagine ha alt text? (immagini decorative: alt="")
- Alt text descrittivo e contestuale (non generico come "image.jpg")?
- Keyword presente nell'alt text dell'immagine hero?

**Formato e Dimensione**
- Formato moderno: WebP (con fallback JPEG/PNG)?
- AVIF dove supportato dal browser?
- Immagini ridimensionate alle dimensioni di display effettive?
- File < 100KB per immagini content, < 50KB per thumbnail?

**Performance**
- Attributo `loading="lazy"` su immagini below-the-fold?
- Attributo `width` e `height` espliciti per prevenire CLS?
- `srcset` e `sizes` per immagini responsive?
- Immagini LCP (Largest Contentful Paint) con priority/preload?

**Image Sitemap**
- Siti image-heavy hanno image sitemap?
- URL immagini indicizzabili (non bloccate da robots)?

---

## SEO-LINKS (Analisi Link Profile)

**Trigger:** "link interni", "backlink", "anchor text", "pagine orfane"
**Profilo di lettura:** Technical

### Link Interni

**Procedura:**
1. fetch HTML di 5-10 pagine chiave
2. Estrai tutti gli `<a href>` interni
3. Analizza:
   - Anchor text descrittivi (no "clicca qui", "leggi altro")?
   - Pagine importanti ricevono abbastanza link interni?
   - Hub pages (pillar) linkano verso cluster pages?
   - Pagine orfane (0 link interni in entrata)?
   - Profondita' di clic: pagine chiave raggiungibili in < 3 click?

**Target link interni per pagina:**
- Pagina standard: 3-5 link interni contestuali
- Pillar page: 8-15 link verso cluster pages
- Homepage: link verso tutte le categorie principali

### Segnali Backlink (analisi LLM)

Senza accesso a API (Ahrefs/Semrush), usa:
1. web_search: `link:[dominio]` (indicativo, non completo)
2. web_search: `"[dominio]"` su siti settoriali noti
3. web_search: brand mentions senza link

Valuta:
- Domini referenti: noti, pertinenti al settore?
- Anchor text distribution: brand vs keyword vs naked URL?
- Toxic links: siti spam, PBN, link farm?

---

## SEO-HREFLANG (SEO Internazionale)

**Trigger:** "hreflang", "SEO internazionale", "multilingual SEO"
**Profilo di lettura:** Technical

### Regole Hreflang

**Implementazione corretta:**
```html
<link rel="alternate" hreflang="it" href="https://sito.com/it/pagina/" />
<link rel="alternate" hreflang="en" href="https://sito.com/en/page/" />
<link rel="alternate" hreflang="x-default" href="https://sito.com/pagina/" />
```

**Requisiti:**
- Tag BCP-47 corretti (es. `it-IT`, `en-GB`, `pt-BR`, non `italian`)
- Bidirectional: pagina A riferisce pagina B e viceversa
- x-default obbligatorio per la versione catch-all
- URL assoluti (non relativi)
- Copertura completa: tutte le versioni si referenziano a vicenda

**Errori comuni:**
- Tag hreflang solo su homepage ma non sulle pagine interne
- URL con trailing slash inconsistente
- Mismatch tra URL sitemap e URL in hreflang
- Locale inesistente (es. `en-EU` non e' un locale valido)

**Procedura audit:**
1. fetch HTML di 3-4 pagine rappresentative
2. Estrai tutti i tag `<link rel="alternate" hreflang>`
3. Verifica: BCP-47 valido, bidirezionale, x-default presente

---

## SEO-AGENT-READINESS (Prontezza per agenti AI) — procedura 18

Tenuta distinta dalla SEO per Google: misura quanto il sito e' usabile da agenti browser e
assistenti, non il posizionamento.

1. **Accesso dei bot AI**: leggi `robots.txt` e riporta per GPTBot, ClaudeBot,
   PerplexityBot, Google-Extended e Applebot-Extended se sono ammessi, bloccati o non citati.
   E' una scelta del titolare del sito, non un difetto: il rilievo e' Info salvo
   contraddizione con la volonta' dichiarata dal cliente.
2. **`/llms.txt`**: solo stato HTTP (200, 404, 5xx). 5xx o loop di redirect = Warning;
   404 = Info (regola unica in `SKILL.md`).
3. **Lighthouse, categoria Agentic Browsing** (Lighthouse 13.3 e successivi, se il cliente
   puo' eseguirlo o se PSI la restituisce): riporta il punteggio come dato di laboratorio,
   Confidence `Likely`.
4. **Elementi interattivi**: pulsanti e moduli con etichette accessibili (nome accessibile,
   `label` dei campi) perche' gli agenti li trovano come li trova un lettore di schermo.
5. **WebMCP o API dichiarate**: solo se il sito le espone; altrimenti non e' un rilievo.

Output: tabella con controllo, esito, prova, Confidence. Nessun punteggio complessivo.
