# Agentic SEO — Reference 03: dati strutturati (JSON-LD)

Verificato al: 2026-12-07 (oltre 120 giorni da questa data, i rilievi che dipendono da questo file portano l'avviso di possibile obsolescenza, R41).

> **Quando leggere questo file:** la richiesta riguarda schema markup, JSON-LD, structured data o rich results.
> **Procedure contenute:** SEO-SCHEMA (5).
> Le regole autorevoli (soglie Core Web Vitals, FAQPage/HowTo, formato dei finding
> Evidence/Confidence/Impact/Fix) restano in `SKILL.md`, sempre in contesto: questo
> file non le ridefinisce. Per le altre procedure v. la tabella di routing di `SKILL.md`.

---

## SEO-SCHEMA (Schema Markup e Structured Data)

**Trigger:** "schema markup", "JSON-LD", "structured data", "rich results"
**Profilo di lettura:** Schema

### Tipi Schema Supportati e Regole

**Attivi e raccomandati (2026)**
```
Article / BlogPosting    -> articoli, post blog
Product + Review         -> schede prodotto con recensioni aggregate
LocalBusiness            -> attivita' locali con indirizzo
BreadcrumbList           -> percorso navigazione (quasi obbligatorio)
WebSite + SearchAction   -> sitelinks search box
Person                   -> autori, profili personali
Organization             -> homepage istituzionale
VideoObject              -> pagine video con thumbnail e durata
Event                    -> eventi con date e location
JobPosting               -> offerte di lavoro
Recipe                   -> ricette (format preciso richiesto)
Course                   -> corsi online
SoftwareApplication      -> app con ratingValue
```

**LIMITATI o DEPRECATI** — FAQPage e HowTo: la regola unica e' in
`SKILL.md` § REGOLE CRITICHE (non ripeterla ne' contraddirla qui). In sintesi:
FAQPage mai raccomandato per Google (rich result FAQ non piu' mostrati dal 7 maggio 2026), HowTo mai
raccomandato; le FAQ come testo in pagina restano raccomandate ed appartengono
a `reference/02_contenuto.md` § SEO-AEO.

### Template JSON-LD Article (pronto all'uso)

```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "Titolo articolo (max 110 char)",
  "datePublished": "2026-01-15T08:00:00Z",
  "dateModified": "2026-03-01T10:00:00Z",
  "author": {
    "@type": "Person",
    "name": "Nome Autore",
    "url": "https://sito.com/about/autore",
    "sameAs": [
      "https://www.linkedin.com/in/autore",
      "https://twitter.com/autore"
    ]
  },
  "publisher": {
    "@type": "Organization",
    "name": "Nome Sito",
    "logo": {
      "@type": "ImageObject",
      "url": "https://sito.com/logo.png"
    }
  },
  "image": "https://sito.com/immagine-articolo.jpg",
  "description": "Meta description dell'articolo (150-160 char)"
}
```

### Procedura Validazione

1. fetch HTML pagina
2. Cerca tag `<script type="application/ld+json">` nel sorgente
3. Se non trovato: probabilmente iniettato via JS — nota limitazione fetch
4. Valida su: https://search.google.com/test/rich-results
5. Verifica: tipo corretto, campi required presenti, nessun campo deprecato
