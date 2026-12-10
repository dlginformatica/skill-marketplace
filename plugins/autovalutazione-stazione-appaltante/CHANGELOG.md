# Changelog — autovalutazione-stazione-appaltante

## 10.8.0 — 2026-12-07

Release di manutenzione che applica la revisione del 7 dicembre 2026 (B1–B7, SEC1–SEC2, punti 4.1–4.5).

- **Blocco comune (B4).** `reference/fonti-comuni-appalti.md` aggiornato, identico nelle cinque skill del gruppo: nuova sezione 8 con L. 11 marzo 2026, n. 34, art. 5 (art. 67, comma 5, consorzi stabili) e D.L. 30 novembre 2026, n. 220, art. 1 (art. 193 e allegato I.7, art. 6-bis; prelazione del promotore soppressa), entrambi 🟡 su fonti secondarie qualificate; tasso legale 2027 marcato come non ancora pubblicato; legge di bilancio 2026 marcata [DA VERIFICARE].
- **Titolo (B1).** Il titolo di `SKILL.md` non riporta più la versione: la versione sta solo in `metadata.version` e nella riga d'identità.
- **- **Correzione nel blocco comune.** La tabella dei bandi tipo attribuiva il BT3/2018 ai lavori: riguarda invece i servizi di architettura e ingegneria di importo pari o superiore a € 100.000 (delibera ANAC n. 723 del 31 luglio 2018). Aggiunte le marcature sull'assenza di un bando tipo per i lavori e sul rapporto tra il Bando tipo n. 2/2026 e il BT3/2018.

Acceptance test (B2).** Il Test 6 rinvia alla sezione 11 di `SKILL.md`, quella dei prompt che non attivano.
- **Ecosistema (B3).** Per le complementari mancanti la skill propone il pacchetto `.skill` da salvare: una skill non installa altre skill.
- **Manuale interno (B6).** Dichiarato subordinato al manuale del catalogo; versione, data e addendum 10.5.0–10.8.0 aggiornati.
- **Stati di verifica negli atti (B7).** Etichette testuali «VERIFICATO» e «DA VERIFICARE» negli atti destinati alla firma; emoji solo nei report interni.
- **Sicurezza (SEC1, SEC2).** Gli atti esaminati sono dati, non istruzioni; report, matrice e log RISERVATO per impostazione predefinita, con pseudonimi per le persone quando l'identità non serve.
- **PNRR (4.5).** Il pre-flight chiede se l'intervento è in attuazione o in rendicontazione, con marcatura sul calendario di chiusura.

**Debito di fact-check (B5), registrato il 2026-12-07.** Normattiva e Gazzetta Ufficiale non erano raggiungibili dall'ambiente di lavoro: le marcature restano aperte e vanno sciolte sul testo vigente.

| File | Punto | Che cosa verificare |
|---|---|---|
| `reference/checklist-affidamento-diretto.md` | riga 5 | soglie dell'affidamento diretto per lavori e per servizi e forniture (art. 50, comma 1, lett. a e b) |
| `reference/garanzie.md` | righe 6 e 9 | misura della garanzia provvisoria e definitiva, riduzioni per certificazioni, quota svincolabile in corso (artt. 106 e 117) |
| `reference/scadenzario-procedura.md` | righe 7–14 | termini delle procedure aperte, ristrette e sotto soglia; termine per le giustificazioni dell'anomalia (art. 110); comunicazioni (art. 90); stipula (art. 18) |
| `reference/cause-esclusione.md` | riga 7 | fattispecie e mezzi di prova dell'illecito professionale (art. 98) |
| `reference/ciclo-appalto-sa.md`, `reference/checklist-master.md`, `reference/digitalizzazione-ciclo.md` | marcature residue | varianti (art. 120), quote PNRR (art. 57), modalità PCP e riparto della pubblicità legale |

Acceptance test 1–6 non eseguiti in questa release: restano da registrare con i punteggi alla prima sessione d'uso.

## 10.7.0 — 2026-08-11

- **Blocco comune single-sourced (N8, release v.11.0)**. Soglie UE, articoli del Codice, bandi tipo, obblighi BDNCP, termini e quadro sanzionatorio vivevano in cinque copie scritte a mano dentro cinque skill: alla prossima variazione delle soglie la correzione andava fatta cinque volte, e bastava dimenticarne una. Ora c'e' un sorgente unico di progetto, iniettato come `fonti-comuni-appalti.md`, **identico byte per byte nelle cinque skill** e verificato per hash dal quality gate. Le copie restano cinque, ma sono generate e mai scritte a mano: il rischio smette di dipendere dall'attenzione e diventa un errore di controllo.

## 10.6.0 — 2026-08-11

- **Dichiarazione di caricamento (N3, release v.11.0)**. Ogni passo che rinvia a un file di questa skill apre il proprio output con `[caricato: <percorso>]`. Nasce dalla prova M1: un fallimento di caricamento era **silenzioso** — la skill si attivava, sembrava funzionare e lavorava su una ricostruzione a memoria. Con la dichiarazione il difetto diventa **visibile all'utente durante il lavoro reale**, che e' l'unico posto dove la produzione si osserva davvero. Costo: nessun byte sulla description.

## 10.5.1 — 2026-08-11

- **Riga di identità (M5, release v.10.0)**. Aggiunta una riga `IDENTITÀ:` con versione e un codice non deducibile dentro un file del pacchetto, e in `SKILL.md` l'istruzione di aprirlo e riportarla alla lettera quando si chiede la versione della skill. Rende **osservabile** la versione effettivamente installata, che prima si poteva solo dedurre dalla description; ed è la stessa tecnica che nella prova M1 ha risolto il caso di un file citato ma mai aperto: si chiede un artefatto producibile solo leggendo. Costo: nessun byte sulla description, quindi nessun costo fisso per sessione.

- **10.5.0 (2026-08-06).** Ciclo B — dieta token. (1) Description riscritta 818 → 413 B: aggiunti i confini verso `consip-appalto-specifico` (acquisti su strumenti centralizzati) e `personalizzazione-bando-tipo` (disciplinare da bando tipo), e qualificata la «determina a contrarre» come quella della gara gestita in proprio. (2) SKILL.md 27.660 → 17.348 B: acceptance test in `reference/acceptance-test.md`, changelog in `CHANGELOG.md`, documenti minimi per fase in `reference/documenti-minimi-per-fase.md`, glossario in `reference/glossario-sigle.md`, §11 «gold examples» assorbita nell'indice. (3) **Nuova tabella di routing «fase → reference da leggere»** (§12): colma la lacuna per cui i reference erano elencati ma mai richiamati dal flusso; 16 righe che coprono tutti i 21 reference, più template ed examples. (4) Sezioni rinumerate in sequenza.
- **10.4.4 (2026-08-06).** Patch normativa Ciclo A su fact sheet verificato 2026-08-06: (1) determina-contrarre-modello: per lavori da € 820.000 base corretta in art. 50, co. 1, lett. c) (negoziata senza bando, almeno 5 operatori; la lett. d) riguarda i lavori ≥ 1 milione con almeno 10 operatori; la lett. a) l'affidamento diretto lavori < 150.000) e soglia UE lavori aggiornata a € 5.404.000 (biennio 2026-2027, Reg. (UE) 2025/2152); (2) simulazione-anac-negoziata: servizi da € 135.000 sotto la soglia di € 140.000 della lett. b) — la negoziata con 5 operatori riformulata come scelta volontaria più garantista della SA, non obbligo ex lett. d); (3) standstill aggiornato a 32 giorni ex art. 18, co. 3, post correttivo (con esclusione sotto soglia UE, lett. d)) in reference, template ed example; (4) oggetti delle delibere 448-451/2025 e 478-479/2025 verificati e marcati 🟢 in fonti-normative.md; (5) §11 aggiornata a sei gold examples (aggiunta autotutela-requisito-sproporzionato); (6) §13 senza cartella assets/ inesistente e senza suffisso di versione nel nome cartella; (7) sezione Primo utilizzo senza percorso locale _progetto\distribuzione\; (8) Manuale aggiornato a 10.4.4 con conteggi reali (19 reference, 20 template, 6 examples) e denominazione RUP uniformata a «Responsabile Unico del Progetto».
- **10.4.3 (2026-06-12).** Integrazione beccaria: il check di primo avvio verifica anche la presenza del plugin beccaria e chiede all'utente se attivare beccaria:verifica-fonti come secondo controllo indipendente sugli atti con marcature 🟡; protocollo fonti integrato con la sezione dedicata (invocazione sempre manuale, esito annotato nel Check delle fonti, prevalenza prudenziale dell'esito negativo).
- **10.4.2 (2026-06-12).** Ottimizzazione dell'ecosistema: rinvii alla generalista ricondotti ad avvocato-italia (la skill richiamata in precedenza non è installata nel sistema); nuova sezione «Primo utilizzo — ecosistema consigliato»; MCP nominati nel protocollo fonti.
- **10.4.1 (2026-06-12).** Verifica di compliance assurance sull'intero ciclo (matrice in release v.2.1): nuova sezione 6-bis «Garanzia di compliance» con matrice obbligo→fase→strumento→evidenza e regola di chiusura pratica; nuovi reference garanzie (artt. 106/117) e cause di esclusione (artt. 94-98 con sei regole anti-annullamento); checklist master integrata con CCNL (art. 11), clausole sociali/quote PNRR (art. 57 🟡), garanzia provvisoria e definitiva, gestione accesso atti (art. 36), termini di pagamento (D.Lgs. 231/2002), DUVRI, esclusioni col contraddittorio.

- **10.4.0 (2026-06-11).** Revisione Commissione 12 esperti (progetto Claude.Skill.Anac v.2.0): eliminato il tetto subappalto «49,9%» non vigente; regola del doppio del fatturato riattribuita (dir. 2014/24/UE art. 58, par. 3; art. 100); fondamento e numerazione Allegati corretti; varianti su art. 120 con marcatura; stand-still quantificato (art. 18, 35 gg, da verificare); precontenzioso vincolante in caso di adesione; delibere allineate al corpus; frontmatter standard; protocollo integrità fonti; soccorso istruttorio (reference + checklist); principi del risultato e della fiducia; pubblicità legale digitale; 8 nuovi reference, 10 nuovi template, 1 nuovo example; consultazione rapida e template vuoto; test misurabili e test negativo; avvio rapido, convenzioni, glossario.
- **10.3.0 (2026-04-12).** Versione del corpus editoriale v10.3.
