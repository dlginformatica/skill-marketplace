# Profilo DLG e regole della build 2.6.222-dlg.1

Questo file descrive l'adattamento DLG di diagram-design e ospita la riga di identità della copia. Prevale sul resto della skill dove diverge.

## 1. Origine

| Voce | Valore |
|---|---|
| Upstream | https://github.com/cathrynlavery/diagram-design |
| Versione e commit | 2.6.222, commit `b24d8b1` («bump plugin manifests to 2.6.222») |
| Licenza | MIT, Copyright (c) 2025 Cathryn Lavery; testo integrale in `LICENSE` |
| Parte adottata | solo la cartella `skills/diagram-design` (SKILL.md, references, scripts, assets); esclusi comandi slash, CI, test e file del repository |
| Verifica di sicurezza | GIALLO con quattro condizioni (10/12/2026); tutte e quattro sono applicate in questa build (§ 3) |

## 2. Profilo grafico DLG

- **Palette** (sfondo `#f6f8fc`): testo `#18233a` (14,74:1), grigio secondario `#5b6478` (5,58:1), accento rosso di modulo `#c2352b` (5,15:1), blu notte per accesso e collegamenti `#13305e` (12,25:1), bordi tratteggiati `#7a8399` (3,57:1, solo come tratto). Il corallo `#e57000` e il turchese `#13b5b1` dei corsi non vanno usati per testi, tratti o dati: non raggiungono le soglie.
- **Caratteri:** Atkinson Hyperlegible per nomi, sottotitoli, titolo e note in corsivo; JetBrains Mono per nomi di file, comandi, URL, etichette di freccia e sopratitoli. Entrambi con licenza SIL Open Font License; nessun caricamento remoto.
- **Dimensioni minime:** nessun testo sotto i 10 px; nomi dei nodi 15 px; leggibilità verificata a 760 px di larghezza.
- **Un solo accento** per diagramma (al più due elementi focali), come nell'upstream.

## 3. Modifiche rispetto all'upstream

1. `references/style-guide.md`: token, tipografia e Font source `system` del profilo DLG.
2. Modelli `assets/template*.html`: colori e caratteri del profilo DLG.
3. Tutti i file HTML: tolti i `<link>` e gli `@import` verso Google Fonts (251 file). Gli esempi `assets/example-*.html` conservano colori e caratteri upstream: servono come riferimento di impaginazione, non di stile.
4. `scripts/export_svg.py`: l'`@import` dei caratteri remoti non viene mai aggiunto (condizione 2 della verifica).
5. Tolti `scripts/report_issue.py` (con `--submit` apriva una issue pubblica sul repository dell'autore; condizione 3) e `scripts/mcp_server.py` (server MCP non necessario; condizione 4). Il § 13 di SKILL.md è riscritto di conseguenza.
6. `SKILL.md`: sezione «DLG», righe sulla tipografia, regola sulle uscite; frontmatter con versione `2.6.222-dlg.1` e upstream (condizione 1: versione bloccata).
7. `presets/*.md`, `export.md`, `onboarding.md`: tolti i riferimenti operativi a Google Fonts.

## 4. Uso nei corsi del portale

1. Scegli tipo e pattern come da SKILL.md §§ 3–7 e produci l'HTML dal modello `assets/template.html`.
2. Controlla: `python3 scripts/self_check.py --offline <file.html>` e `python3 scripts/verify_geometry.py <file.html>`.
3. Estrai l'SVG: `python3 scripts/export_svg.py <file.html> <file.svg>`.
4. Togli dall'SVG eventuali `<metadata>` (per esempio manifesti C2PA copiati da altri file) e inserisci l'SVG nel blocco `diag` della lezione con titolo e descrizione accessibili in italiano; poi esegui il validatore della skill `corso-portale-autoformazione`.
5. Animazioni: `export_svg.py` rifiuta un foglio di stile con animazioni dentro l'SVG («unsupported SVG-local animation stylesheet»). Si esporta la versione statica e le animazioni si aggiungono dopo l'estrazione, solo con le classi del corso (`.pulsa`, `.flusso`, `.galleggia`) dentro `@media (prefers-reduced-motion: no-preference)`; il tratteggio animato si sovrappone a una linea piena, perché nella skill il tratteggio da solo significa «facoltativo».

## 5. Aggiornamenti

Una nuova versione upstream entra solo dopo: confronto dei reperti con la skill `verifica-sicurezza-preinstallazione`, riapplicazione delle modifiche del § 3, nuova build `x.y.z-dlg.N`, gate del catalogo e manuale aggiornato.

---

IDENTITÀ: diagram-design v2.6.222-dlg.1 — codice 23BAAB — gate 2026-12-10
