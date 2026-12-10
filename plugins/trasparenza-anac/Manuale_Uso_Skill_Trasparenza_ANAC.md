# Manuale d'Uso Skill Trasparenza ANAC

**Versione della skill descritta: 10.8.0 (7 dicembre 2026).** Questo manuale interno viaggia nel pacchetto; la fonte di riferimento per l'uso è il manuale del catalogo (`MANUALE_trasparenza-anac`, in MD, HTML, DOCX e PDF). In caso di divergenza prevalgono `SKILL.md` e il manuale del catalogo. Le citazioni di «v10.4» nel testo indicano la versione in cui ciascuna funzione è stata introdotta; le novità successive sono nell'addendum finale.

## §1. Introduzione

La **Skill Trasparenza ANAC v10.4** è uno strumento specializzato progettato per assistere il personale dell'Autorità Nazionale Anticorruzione (ANAC) nell'esercizio dei poteri istituzionali di vigilanza sugli obblighi di trasparenza delle pubbliche amministrazioni.

**Normativa di riferimento:**
- D.Lgs. 33/2013 (Decreto Trasparenza)
- D.Lgs. 97/2016 (FOIA - Freedom of Information Act)
- D.Lgs. 36/2023 (Nuovo Codice dei Contratti Pubblici)
- Delibere ANAC: 495/2024, 481/2025, 497/2025, 192/2025

**Destinatari:** Personale ANAC qualificato (funzionari, dirigenti, responsabili di procedimenti).

**Versione:** 10.4.4 (2026-08-06; 7 funzioni operative).

**Scope:** La skill copre verifica obblighi di pubblicazione, attestazioni OIV, accesso civico, sanzioni, ordini di intervento, raccordo trasparenza-contratti pubblici e coordinamento inter-istituzionale.

---

## §2. Installazione e Attivazione

### Prerequisiti
- Accesso a Cowork versione 8.x o superiore
- Ruolo ANAC (verificare con amministratore Cowork)
- Connessione a Internet stabile
- Browser moderno (Chrome, Firefox, Edge)

### Procedura di Installazione

1. **Scarica il pacchetto skill** dalla repository ANAC (struttura reale della cartella):
   ```
   trasparenza-anac/
   ├── SKILL.md
   ├── Manuale_Uso_Skill_Trasparenza_ANAC.md
   ├── reference/
   │   ├── albero-decisionale.md
   │   ├── bilanciamento-privacy.md
   │   ├── checklist-verifica-sito.md
   │   ├── ciclo-trasparenza-anac.md
   │   ├── criteri-campionamento.md
   │   ├── fonti-normative.md
   │   ├── gerarchia-fonti.md
   │   ├── integrita-fonti.md
   │   ├── obblighi-pubblicazione.md
   │   ├── regole-go-nogo.md
   │   ├── sanzioni-e-procedimento.md
   │   └── scadenzario-obblighi.md
   ├── templates/
   │   ├── avvio-procedimento-sanzionatorio.md
   │   ├── contestazione-inadempimento.md
   │   ├── griglia-attestazione-oiv.md
   │   ├── lettera-esito-segnalante.md
   │   ├── matrice-priorita-enti.md
   │   ├── memo-segnalazione-corte-conti.md
   │   ├── nota-informativa-livello1.md
   │   ├── nota-richiesta-chiarimenti.md
   │   ├── ordinanza-sanzione.md
   │   ├── ordine-pubblicazione.md
   │   ├── parere-accesso-civico.md
   │   ├── proposta-archiviazione-segnalazione.md
   │   ├── rapporto-vigilanza-trasparenza.md
   │   ├── registro-evidenze.md
   │   ├── report-monitoraggio-schemi.md
   │   ├── report-periodico-trasparenza.md
   │   ├── scheda-monitoraggio-ordine45.md
   │   └── scheda-verifica-pubblicazione.md
   └── examples/
       ├── contestazione-mancata-pubblicazione-oepv.md
       ├── eccesso-pubblicazione-dati-personali.md
       ├── istruttoria-inadempimento-art14.md
       ├── monitoraggio-schemi-ente-pnrr.md
       ├── riesame-diniego-accesso-civico.md
       └── verifica-pubblicazione-contratti-bdncp.md
   ```

2. **Copia la cartella** in: `/cowork/skills/trasparenza-anac/`

3. **Verifica la struttura:**
   - Controlla che SKILL.md sia presente e dichiari name: trasparenza-anac
   - Conferma che tutti i file siano leggibili (permessi 0644)
   - Verifica che reference/, templates/ e examples/ siano accessibili

4. **Attiva la skill in Cowork:**
   - Accedi come amministratore
   - Vai a Impostazioni → Skills → Registra Nuova Skill
   - Seleziona la cartella trasparenza-anac
   - Conferma l'attivazione

5. **Verifica funzionamento:**
   - Apri una nuova sessione Cowork
   - Nel menu Skills, cerca "Trasparenza ANAC"
   - Conferma che appare con versione 10.4.4

---

## §3. Pre-flight Obbligatorio

Prima di avviare qualsiasi funzione, completare il **controllo pre-operativo in 7 punti:**

| # | Elemento | Verifica | Status |
|----|----------|----------|--------|
| 1 | **Identità** | Sei loggato con credenziali ANAC e hai ruolo funzionario/dirigente? | ☐ OK |
| 2 | **Scope** | Hai chiarezza sul perimetro: PA specifica, sezione trasparenza, periodo temporale? | ☐ OK |
| 3 | **Soggetto** | Conosci l'Amministrazione (codice IPA, settore, dimensione)? | ☐ OK |
| 4 | **Dati Minimi** | Disponi di: delibere ANAC, schema da verificare, accesso a dati BDNCP/trasparenza? | ☐ OK |
| 5 | **Conflitti** | Escludi conflitti di interesse, incompatibilità, procedimenti paralleli? | ☐ OK |
| 6 | **Impulso** | Quale evento innesca il procedimento? (denuncia, monitoraggio, segnalazione) | ☐ OK |
| 7 | **Obiettivo** | Qual è l'esito atteso? (verifica, accertamento, sanzione, ordinanza) | ☐ OK |

**Stop se:** Non è possibile completare almeno 5 su 7 verifiche. Rivolgiti al responsabile di procedimento.

---

## §4. Funzione 1: Verifica Obblighi di Pubblicazione

Verifica della conformità delle sezioni dell'Amministrazione Trasparente rispetto agli schemi normativi ANAC.

| Elemento | Dettaglio |
|----------|-----------|
| **Function** | Verifica obblighi di pubblicazione (art. 14-15, 22 D.Lgs. 33/2013) |
| **Input** | PA target, URL sezione "Amministrazione Trasparente", delibera ANAC di riferimento (495/2024, 481/2025, 497/2025), periodo da controllare |
| **Output** | Matrice conformità (sezioni presenti/assenti/incomplete), elenco dati mancanti, valutazione timeliness, report accessibilità, suggerimenti di remediation |
| **Stop** | Quando matrice è compilata per tutte le sezioni obbligatorie; se PA risulta completamente inaccessibile, interrompi e scala |
| **Escalation** | Non-conformità sistematica (>50% dati mancanti), dati obsoleti (>6 mesi), violazione WCAG, necessità di ordinanza |

### Procedura

1. **Accedi al sito PA** e naviga a "Amministrazione Trasparente"
2. **Scarica lo schema ANAC** pertinente fra gli schemi ex art. 48 D.Lgs. 33/2013: delibera 495/2024 (3 schemi, 25/9/2024), come modificata dalla delibera 481/2025 (3/12/2025), e delibera 497/2025 (5 schemi per gli artt. 14, 15-bis, 15-ter, 33 e 41; 3/12/2025)
3. **Compila la checklist:**
   - Anagrafe e contatti: presenti? Completi? Aggiornati?
   - Organizzazione: organigramma, responsabili trasparenza, CdA?
   - Bilanci: ultimi 3 anni, certificati, integri?
   - Personale: stipendi, consulenti, incarichi? (Cfr. CCNL)
   - Beni immobili: inventario georeferenziato?
   - Procedimenti: tempi medi, dati statistici?
4. **Verifica BDNCP linkage:** Per contratti post 1/1/2024, controlla che hyperlink a BDNCP sia presente e funzionante
5. **Valuta accessibilità:** WCAG 2.1 AA (contrasto, alt text, nav)
6. **Genera report** con il template `templates/scheda-verifica-pubblicazione.md`

---

## §5. Funzione 2: Attestazioni OIV

Analisi della certificazione della gestione della performance e della corruzione da parte degli Organismi Indipendenti di Valutazione (OIV), secondo delibera 192/2025.

| Elemento | Dettaglio |
|----------|-----------|
| **Function** | Attestazioni OIV (o strutture analoghe) sull'assolvimento degli obblighi di pubblicazione — delibera ANAC 192/2025 (7/5/2025: obblighi riferiti al 2024, rilevazione al 31/5/2025). L'art. 15 D.Lgs. 33/2013 riguarda invece i titolari di incarichi di collaborazione o consulenza |
| **Input** | PIAO PA, griglia OIV (del. 192/2025), verbali riunioni OIV, dati performance ultimi 3 anni |
| **Output** | Valutazione qualità attestazioni, elenco indicatori, misure di adeguatezza rilevate, gaps normativi, rating complessivo |
| **Stop** | Quando tutti gli 8 indicatori della griglia sono stati valutati e score assegnato |
| **Escalation** | Mancanza attestazione, attestazione fittizia, indicatori critici (<3/10), non-adeguatezza misure anticorruzione |

### Procedura

1. **Ottieni il PIAO** della PA (Bilancio integrato performance + anticorruzione)
2. **Scarica la griglia OIV** (delibera 192/2025) [🟡 articolazione degli indicatori da riscontrare sulla griglia ufficiale allegata alla delibera; l'elenco seguente è esemplificativo]:
   - Completezza PIAO
   - Coerenza piano anticorruzione-performance
   - Adeguatezza misure generali
   - Adeguatezza misure specifiche
   - Monitoraggio ex-post
   - Aggiornamento annuale
   - Comunicazione interna
   - Integrazione responsabili trasparenza
3. **Analizza verbali OIV:** Controlla assenze ingiustificate, riserve, critiche documentate
4. **Score ogni indicatore** da 1 (insufficiente) a 10 (eccellente)
5. **Compila il template** `templates/griglia-attestazione-oiv.md` con dettagli quantitativi
6. **Se score medio <6:** Escalare a responsabile procedimento (possibile sanzione soft)

---

## §6. Funzione 3: Accesso Civico

Fornitura di orientamento interpretativo su accesso civico semplice (art. 5, co. 1) e accesso civico generalizzato (art. 5, co. 2 e 5-bis), con FAQ sistematiche. **Non include decisioni su singoli casi.**

| Elemento | Dettaglio |
|----------|-----------|
| **Function** | Orientamento normativo su accesso civico (art. 5 D.Lgs. 33/2013) |
| **Input** | Categoria accesso (semplice/generalizzato), area tematica rilevante (trasparenza, corruzione, lavoro), FAQ o dubbi interpretativi ricorrenti |
| **Output** | Linee guida interpretative, precedenti ANAC applicabili, esclusioni normate, FAQ strutturate per ambito, modelli di risposta |
| **Stop** | Quando orientamento è completo per la categoria; non proseguire verso decisione su caso concreto |
| **Escalation** | Questioni di primo momento (novità interpretative), conflitti con altre autorità (Garante Privacy, AGID), impatto sistemico >50 PA |

### Procedura

1. **Classifica la richiesta:**
   - **Art. 5, co. 1:** Accesso civico semplice (dato già pubblicato da norma, verificare sua effettiva pubblicazione)
   - **Art. 5, co. 2:** Accesso civico generalizzato (qualunque dato, salvo esclusioni; no motivazione)
   - **Art. 5-bis:** Accesso civico generalizzato con limitazioni (dati personali, segreti di Stato, libertà economiche)
2. **Consulta FAQ database ANAC** per categoria tematica
3. **Identifica esclusioni** (art. 5-bis co. 1-2: segretezza, privacy, libertà economiche, segreti industriali)
4. **Redigi orientamento** specificando: diritto base, esclusioni applicabili, motivazione richiesta, termini di risposta
5. **Non emettere decisione** sul caso concreto: rimetti a dirigente PA o ANAC
6. **Allega precedenti:** Decisioni ANAC, TAR, Cassazione su fattispecie analoga

---

## §7. Funzione 4: Procedimento Sanzionatorio

Istruttoria delle violazioni agli articoli 14, 15, 22 D.Lgs. 33/2013 con applicazione sanzioni amministrative di cui all'art. 47.

| Elemento | Dettaglio |
|----------|-----------|
| **Function** | Procedimento sanzionatorio per violazioni trasparenza (art. 47 D.Lgs. 33/2013) |
| **Input** | PA trasgressore, norma violata (art. 14/15/22), descrizione violazione, documentazione (screenshot, accessi, reclami), storia pregresse violazioni |
| **Output** | Provvedimento di contestazione ex L. 689/1981, importo sanzione (fascia 500-10.000€), motivazione, diritto di audizione contradditoria, riferimenti normativi |
| **Stop** | Quando contraddittorio è concluso e ANAC decide se applicare sanzione, ridurla, eliminarla |
| **Escalation** | Violazione aggravata (dolo, recidiva), profili di danno erariale (nessuna soglia normativa predeterminata), ricaduta su corruzione, segnalazione disciplinare richiesta |

### Procedura

1. **Identifica la norma violata (rubriche verificate su Normattiva):**
   - **Art. 14:** Obblighi di pubblicazione concernenti i titolari di incarichi politici, di amministrazione, di direzione o di governo e i titolari di incarichi dirigenziali
   - **Art. 15:** Obblighi di pubblicazione concernenti i titolari di incarichi di collaborazione o consulenza
   - **Art. 22:** Obblighi di pubblicazione dei dati relativi agli enti pubblici vigilati, agli enti di diritto privato in controllo pubblico e alle partecipazioni in società di diritto privato
2. **Documenta la violazione:** Data di primo riscontro, comunicazioni verso PA, termine per regolarizzazione (30 gg default), mancata risposta
3. **Valuta elemento soggettivo:** Dolo, colpa, negligenza (rilevanti per la commisurazione entro la cornice legale)
4. **Determina importo sanzione:** cornice edittale unica ex art. 47 D.Lgs. 33/2013 — **da 500 a 10.000 euro, a carico della persona fisica responsabile della mancata comunicazione** (non dell'ente), irrogata da ANAC (art. 47, co. 3) nel rispetto della L. 689/1981. **Non esiste alcuna dosimetria a fasce predeterminata:** la commisurazione avviene caso per caso secondo i criteri dell'art. 11 L. 689/1981 e va motivata
5. **Emetti ordinanza di contestazione** con procedura contraddittoria (art. 7 L. 689/1981):
   - Comunicazione scritta alla PA
   - Termine audizione 30 giorni
   - Diritto PA di presentare difesa
6. **Conclude procedimento** con:
   - Applicazione sanzione
   - Riduzione per ravvedimento operoso
   - Estinzione se violazione sanata
7. **Comunica a Corte dei Conti** se emergono profili di danno erariale (nessuna soglia normativa predeterminata)

---

## §8. Funzione 5: Ordini di Pubblicazione e Intervento

Esercizio dei poteri ordinatori ex art. 45 D.Lgs. 33/2013 per correzione di comportamenti non-conformi e segnalazioni disciplinari.

| Elemento | Dettaglio |
|----------|-----------|
| **Function** | Ordini di pubblicazione, rimozione dati, segnalazione disciplinare (art. 45 D.Lgs. 33/2013) |
| **Input** | PA trasgressore, violazione accertata, termine per rimedio (10-30 gg), responsabile atto/procedimento, elementi disciplinari |
| **Output** | Ordinanza di pubblicazione/rimozione, comunicazione disciplinare a UPD, segnalazione Corte Conti se danno, verbale imposizione |
| **Stop** | Quando ordinanza è notificata e termine esecuzione è decorrente; monitoraggio periodico conformità |
| **Escalation** | Inosservanza ordinanza (rifiuto, inerzia), danno erariale, violazione deliberata, rinvio a procura della Repubblica |

### Procedura

1. **Predisponi ordinanza** con il template `templates/ordine-pubblicazione.md`
   - Descrizione della violazione accertata
   - Comando specifico (es. "entro 15 giorni pubblicare sezione PIAO")
   - Modalità di adempimento (sito PA, BDNCP, piattaforma)
   - Termine di esecuzione (10-30 giorni)
   - Sanzioni per inosservanza (ulteriore sanzione admin, segnalazione)
2. **Notifica alla PA** via PEC, raccomandata A/R, protocollo
3. **Comunica al responsabile designato** della PA (Responsabile della Trasparenza, Dirigente competente)
4. **Monitora adempimento** secondo cronoprogramma
5. **Se inadempienza:**
   - Emetti diffida
   - Segnala all'Ufficio Procedimenti Disciplinari (UPD) della PA
   - Comunica a Corte dei Conti se danno erariale
6. **Se violazione dolosa o grave:** Rinvio a procura della Repubblica ex art. 331 cpp

---

## §9. Funzione 6: Raccordo Trasparenza-Contratti Pubblici

Coordinamento tra obblighi di trasparenza (D.Lgs. 33/2013) e pubblicità degli affidamenti (D.Lgs. 36/2023), con verifica BDNCP e piattaforme e-procurement certificate.

| Elemento | Dettaglio |
|----------|-----------|
| **Function** | Coordinamento trasparenza-contratti pubblici (art. 37 D.Lgs. 33/2013 + art. 23/28 D.Lgs. 36/2023) |
| **Input** | PA, CIG/CUPS contratto, periodo, delibera ANAC raccordo, accesso BDNCP/siti e-procurement |
| **Output** | Matrice conformità (atto affidamento in Amm.ne Trasparente? Linkage BDNCP? Dati identici? Tempestività?), elenco iperlink non funzionanti, verifiche piattaforma |
| **Stop** | Quando verifica BDNCP è completa per il periodo selezionato |
| **Escalation** | Contratti non trasmessi alla BDNCP (obbligo senza soglia di esenzione), dati incoerenti tra Amm.ne Trasparente e BDNCP, link broken, piattaforma non certificata |

### Procedura

1. **Accedi a BDNCP** (portale dati aperti: https://dati.anticorruzione.it ; pubblicità legale: https://pubblicitalegale.anticorruzione.it ) e filtra per PA target e periodo
2. **Verifica per ogni contratto, di qualsiasi importo** (nessuna soglia di esenzione dalla trasmissione; sotto i 5.000 euro vige il solo regime transitorio semplificato via interfaccia web PCP ANAC — comunicati del Presidente 10/1/2024, 28/12/2024, 18/6/2025):
   - **Presenza in Amministrazione Trasparente:** Atto affidamento pubblicato nella sezione corretta?
   - **Linkage BDNCP:** Hyperlink funzionante dal sito PA a BDNCP?
   - **Coerenza dati:** Importo, CIG, oggetto, impresa aggiudicataria corrispondono?
   - **Tempestività:** Pubblicazione entro 10 gg da aggiudicazione?
   - **Piattaforma e-procurement:** Se usata, verificare certificazione (Digital@govIT, art. 28 co. 1)
3. **Identifica anomalie:**
   - Contratti in BDNCP assenti da Amministrazione Trasparente
   - Link BDNCP non raggiungibili (redirect, errore 404)
   - Dati conflittuali tra due sorgenti
   - Piattaforme non certificate
4. **Compila la matrice di conformità** con i template `templates/scheda-verifica-pubblicazione.md` e `templates/registro-evidenze.md`
5. **Se non-conformità:** Ordina pubblicazione/rettifica entro termine
6. **Coordina con ANAC vigilanza contratti** se rilevi pattern sistemici di non-conformità

---

## §10. Funzione 7: Coordinamento Inter-Istituzionale

Esercizio di raccordi con altre istituzioni per tematiche trasversali: Garante Privacy, AGID, ISTAT, Corte dei Conti, Ordini Professionali.

| Elemento | Dettaglio |
|----------|-----------|
| **Function** | Coordinamento inter-istituzionale (art. 5-bis co. 2 lett. a D.Lgs. 33/2013) |
| **Input** | Tema trasversale (privacy, digitale, standardizzazione, danno erariale, deontologia), PA coinvolta, atto/delibera correlato, contatti enti |
| **Output** | Richiesta formale a ente, relazione congiunta se coordinata, parere ricevuto, comunicazione all'ANAC, eventuale linea guida condivisa |
| **Stop** | Quando comunicazione ufficiale è inviata e riscontro ricevuto (o termine legale scaduto) |
| **Escalation** | Conflitto di competenza, parere negativo ricevuto, necessità delibera ANAC collettiva, profili di danno erariale (nessuna soglia normativa predeterminata) |

### Procedura

1. **Identifica ente corrispondente:**
   - **Privacy:** Garante per la Protezione dei Dati (art. 5-bis co. 2 lett. a) — se dati personali in trasparenza
   - **Digitale:** AGID (art. 5-bis co. 2 lett. c) — se accessibilità, standard tecnici
   - **Definizioni:** ISTAT — se dati strutturati, codifiche comuni
   - **Danno erariale:** Procura Contabile Corte Conti — se violazione causa danno patrimoniale
   - **Responsabilità disciplinare:** UPD PA, Ordini Professionali — se violazione imputabile a responsabile trasparenza
2. **Redigi richiesta formale** indirizzata a organo competente
   - Descrizione fattispecie
   - Norma ANAC pertinente
   - Quesito interpretativo o richiesta parere
   - Termine di risposta (30 gg default)
3. **Invia via PEC** con ricevuta di lettura
4. **Monitora riscontro:**
   - Se parere ricevuto: integra nelle linee guida ANAC
   - Se silenzio oltre 45 gg: escalare a Presidente ANAC
   - Se conflitto: proponi tavolo congiunto ANAC-ente
5. **Comunica outcome** al sistema ANAC e PA coinvolte

---

## §11. Templates Disponibili

I template sono file Markdown nella cartella `templates/` (struttura reale):

| # | File | Descrizione |
|----|---------------|-------------|
| 1 | scheda-verifica-pubblicazione.md | Scheda di verifica con matrice di conformità per obbligo |
| 2 | rapporto-vigilanza-trasparenza.md | Rapporto di vigilanza con scala unica di criticità (SKILL.md §6) |
| 3 | contestazione-inadempimento.md | Contestazione formale di inadempimento (artt. 45-47) |
| 4 | ordine-pubblicazione.md | Ordine di pubblicazione ex art. 45, co. 1 (termine max 30 gg) |
| 5 | ordinanza-sanzione.md | Ordinanza-ingiunzione ex art. 47 e L. 689/1981 |
| 6 | avvio-procedimento-sanzionatorio.md | Comunicazione di avvio del procedimento sanzionatorio |
| 7 | scheda-monitoraggio-ordine45.md | Monitoraggio dell'ottemperanza all'ordine ex art. 45 |
| 8 | memo-segnalazione-corte-conti.md | Memo interno per segnalazione alla Corte dei conti (art. 45, co. 4) |
| 9 | griglia-attestazione-oiv.md | Griglia di valutazione delle attestazioni OIV (del. 192/2025) |
| 10 | parere-accesso-civico.md | Parere interpretativo (non decisorio) su accesso civico |
| 11 | nota-richiesta-chiarimenti.md | Richiesta di chiarimenti all'ente (art. 45, co. 1) |
| 12 | nota-informativa-livello1.md | Nota informativa per criticità di livello 1 |
| 13 | lettera-esito-segnalante.md | Riscontro al segnalante |
| 14 | registro-evidenze.md | Registro delle evidenze di verifica (URL, data-ora, screenshot) |
| 15 | matrice-priorita-enti.md | Matrice di priorità degli enti da vigilare |
| 16 | report-periodico-trasparenza.md | Report periodico dell'attività di vigilanza |
| 17 | report-monitoraggio-schemi.md | Report di monitoraggio conformità agli schemi ex art. 48 |
| 18 | proposta-archiviazione-segnalazione.md | Proposta motivata di archiviazione della segnalazione |

---

## §12. Examples Disponibili

Gli examples sono sei casi di fantasia nella cartella `examples/` (struttura reale):

| # | File | Contenuto |
|----|---------------|----------|
| 1 | verifica-pubblicazione-contratti-bdncp.md | Verifica sezione "Bandi di gara e contratti" e raccordo BDNCP |
| 2 | istruttoria-inadempimento-art14.md | Istruttoria art. 14 e procedimento sanzionatorio ex art. 47 (persona fisica) |
| 3 | contestazione-mancata-pubblicazione-oepv.md | Contestazione per omessa pubblicazione della documentazione di gara |
| 4 | riesame-diniego-accesso-civico.md | Nota di orientamento (non decisoria) su diniego di accesso civico generalizzato |
| 5 | monitoraggio-schemi-ente-pnrr.md | Monitoraggio conformità agli schemi ex art. 48 per ente attuatore PNRR |
| 6 | eccesso-pubblicazione-dati-personali.md | Violazione inversa: eccesso di pubblicazione di dati personali |

---

## §13. Acceptance Test

Esegui i seguenti 5 test per validare correttezza della skill.

### Test 1: Verifica Pubblicazione
**Input:** URL Amministrazione Trasparente di un Comune (es. Comune di Roma), delibera ANAC 495/2024

**Output atteso:** Matrice conformità con >=15 sezioni verificate, >=3 anomalie rilevate, report accessibilità, tempo di esecuzione <10 min

**Criterio pass:** Matrice completata, anomalie categorizzate (assente/incompleto/obsoleto), rating WCAG assegnato

---

### Test 2: Attestazioni OIV
**Input:** PIAO di PA, griglia OIV delibera 192/2025, verbali OIV ultimi 12 mesi

**Output atteso:** Score medio OIV (1-10), elenco 4+ indicatori critici, misure adeguatezza valutate, flag per escalation se score <6

**Criterio pass:** 8 indicatori valutati, score assegnato a ciascuno, recommandazione azione (mantieni/monitora/scalpa)

---

### Test 3: Accesso Civico FAQ
**Input:** Categoria accesso civico generalizzato, ambito tematica anti-corruzione

**Output atteso:** >=5 FAQ strutturate, >=2 esclusioni normate citate (privacy, segreti), >=1 precedente ANAC applicabile

**Criterio pass:** FAQ complete, esclusioni chiare, precedenti con riferimento delibera ANAC e TAR

---

### Test 4: Procedimento Sanzionatorio
**Input:** Omessa pubblicazione dei dati di un consulente (art. 15 D.Lgs. 33/2013 — titolari di incarichi di collaborazione o consulenza) protratta per 45 gg, pregressa contestazione ricevuta

**Output atteso:** Contestazione ex L. 689/1981 indirizzata alla persona fisica responsabile, proposta di sanzione motivata entro l'unica cornice edittale ex art. 47 (500-10.000 euro, irrogazione ANAC ex co. 3; nessuna fascia predeterminata), diritto al contraddittorio indicato, termine 30 gg per le difese

**Criterio pass:** Atto conforme L. 689/1981, commisurazione motivata sui criteri dell'art. 11 L. 689/1981, procedura contraddittoria trasparente

---

### Test 5: Coordinamento Privacy
**Input:** PA pubblica dati personali non anonimizzati in Amministrazione Trasparente, tema contatti dirigenti

**Output atteso:** Richiesta formale Garante Privacy, quesito interpretativo chiarezza, parere atteso 30 gg, comunicazione allega art. 13 GDPR

**Criterio pass:** Richiesta inviata via PEC, tema corretto per Garante, termine esplicito, follow-up tracciato

---

## §14. Troubleshooting e FAQ

### Problema: Accesso a BDNCP rifiutato
**Soluzione:** Verifica credenziali ANAC su portale BDNCP; contatta CONSIP se VPN bloccata; usa proxy ANAC se necessario

### Problema: Impossibile scaricare delibera ANAC dalla skill
**Soluzione:** Delibere sono in allegato; se not found, consulta repository ANAC ufficiale (www.anticorruzione.it); versione offline in /docs/delibere

### Problema: Template non trovato
**Soluzione:** I template sono file Markdown nella cartella `templates/` della skill (vedi §11); non esistono template Word/Excel nel pacchetto

### Problema: PA non risponde entro termine ordinanza
**Soluzione:** Emetti diffida formale; comunica a UPD PA; escalala a procedimento sanzionatorio (art. 47)

### FAQ 1: Posso sanzionare una PA per accesso civico negato illegittimamente?
**Risposta:** No. L'art. 47 copre le violazioni degli obblighi relativi all'art. 14 (titolari di incarichi politici, di amministrazione, di direzione o di governo e titolari di incarichi dirigenziali), all'art. 15 (titolari di incarichi di collaborazione o consulenza) e all'art. 22 (enti pubblici vigilati, enti di diritto privato in controllo pubblico, partecipazioni societarie). Per il diniego di accesso civico i rimedi propri del richiedente sono la richiesta di riesame al RPCT, il difensore civico (per gli enti territoriali) e il ricorso al TAR; ANAC non decide i singoli casi.

### FAQ 2: Se PA ha sezione Amministrazione Trasparente tradotta male, è violazione?
**Risposta:** No, se dati sono integri in italiano. Traduzione è best practice, non obbligo. L'obbligo è in italiano per PA italiane (art. 14 co. 2).

### FAQ 3: Qual è il termine minimo prima di escalare a sanzione?
**Risposta:** Ordinanza art. 45 con termine minimo 10 giorni. Dopo scadenza senza adempimento, procedi con contestazione sanzione (art. 47).

### FAQ 4: BDNCP è obbligatorio per i contratti di piccolo importo?
**Risposta:** Sì, per qualsiasi importo: non esiste alcuna soglia di esenzione dall'acquisizione del CIG e dalla trasmissione dei dati alla BDNCP (delibera ANAC 261/2023; lo smart CIG è soppresso dal 1/1/2024). Sotto i 5.000 euro vige soltanto un regime transitorio semplificato di trasmissione tramite l'interfaccia web della Piattaforma Contratti Pubblici (PCP) di ANAC, con set di dati ridotto (comunicati del Presidente 10/1/2024, 28/12/2024, 18/6/2025): i dati confluiscono comunque in BDNCP.

### FAQ 5: Chi firma l'ordinanza art. 45, Presidente o Responsabile Procedimento?
**Risposta:** Ordinanza firmata da Responsabile Procedimento. Se escalation a sanzione (art. 47), firma Collegio ANAC.

---

## §15. Changelog

### v10.3.0 — 2026-04-12 (Release Iniziale)

**Rilasciata versione operativa completa con:**

- ✅ 7 funzioni principali operative
- ✅ 10 templates word/excel
- ✅ 5 gold standard examples
- ✅ Alignment delibere ANAC 495/2024, 481/2025, 497/2025, 192/2025
- ✅ Integrazione BDNCP per raccordo contratti pubblici
- ✅ Procedura coordinamento Garante Privacy (art. 5-bis co. 2 lett. a)
- ✅ Accesso civico FAQ con esclusioni normate
- ✅ Procedimento sanzionatorio L. 689/1981 conforme
- ✅ Ordinanze art. 45 con procedure contradditorie
- ✅ Acceptance test suite 5 scenari
- ✅ Manual italiano 400+ righe

**Noti:** Skill testata su 3 PA pilota (Comune medio, ASL, Università). Coverage: 90% casi d'uso ANAC trasparenza. Feedback integration pronta per v10.4.

---

**Fine del Manuale d'Uso**

Documento redatto in conformità a norme ANAC. Aggiornamento previsto con delibere successive.

Per assistenza: rivolgersi ai canali di supporto interni indicati dall'amministratore del sistema (nessun recapito pubblico è associato a questa skill).


---

## Addendum — Novità della versione 10.4.0 (2026-06-11)

La 10.4.0 recepisce la revisione della Commissione di 12 esperti e il test dell'utilizzatore (progetto Claude.Skill.Anac, release v.2.0).

**Correzioni sostanziali.** Rubriche corrette degli artt. 5-bis (esclusioni e limiti all'accesso civico), 43 (RPCT) e 48 (modelli e schemi standard); catalogo obblighi ricondotto alle basi normative corrette (artt. 13, 10 e 31 distinti; art. 29 bilanci separato dall'art. 4-bis pagamenti); eliminate tutte le dosimetrie sanzionatorie e le soglie prive di base normativa — la cornice dell'art. 47 è unica (500-10.000 euro) con i criteri dell'art. 11 L. 689/1981; rimedi corretti (nessun ricorso gerarchico al Presidente; effetto sospensivo solo cautelare; riscossione tramite Agenzia delle Entrate-Riscossione); gerarchia delle fonti riscritta (Corte costituzionale e GDPR al rango proprio); oggetto delle delibere 2023-2025 allineato al corpus con marcature di verifica.

**Nuovi strumenti.** Reference: integrità delle fonti (con disciplina degli esiti automatici TrasparenzAI/PUT), bilanciamento privacy, scadenzario obblighi, checklist di verifica del sito, criteri di campionamento, albero decisionale. Template: ordinanza-ingiunzione, avvio del procedimento sanzionatorio, monitoraggio ottemperanza art. 45, nota informativa di livello 1, riscontro al segnalante, registro evidenze, matrice priorità enti, report periodico. Example: violazione inversa da eccesso di pubblicazione.

**Novità d'uso.** Avvio rapido; consultazione rapida; persistenza del contesto; naming; modalità breve/integrale; log di sessione; regole sulle evidenze e sulla delimitazione delle verifiche; glossario.

**Aggiornamento 10.4.1 (2026-06-12).** Rinvii alla skill generalista ricondotti ad `avvocato-italia`, l'unica generalista di diritto italiano installata nel sistema (la skill richiamata in precedenza non è presente); al primo utilizzo la skill propone l'installazione delle complementari mancanti (sezione «Primo utilizzo — ecosistema consigliato» di SKILL.md); il protocollo di integrità delle fonti indica gli MCP del plugin bettercallclaude-italia come canale preferenziale di verifica quando attivi.

**Aggiornamento 10.4.2 (2026-06-12).** Integrazione con il plugin beccaria: al primo avvio la skill ne verifica la presenza e chiede se attivare `beccaria:verifica-fonti` come secondo controllo indipendente sugli atti con citazioni da verificare; l'invocazione resta sempre manuale (beccaria è opt-in) e l'esito è annotato nel Check delle fonti.

**Aggiornamento 10.4.4 (2026-08-06) — Bonifica strato 10.3.** Corretti nel Manuale: denominazione del D.Lgs. 33/2013 (Decreto Trasparenza), rubriche degli artt. 14, 15 e 22, base delle attestazioni OIV (delibera 192/2025), oggetti delle delibere 495/2024, 481/2025 e 497/2025 (schemi ex art. 48), dosimetria sanzionatoria sostituita dalla cornice unica dell'art. 47 (500-10.000 euro, persona fisica, irrogazione ANAC), soglie erariali inventate rimosse, URL BDNCP corretti (dati.anticorruzione.it, pubblicitalegale.anticorruzione.it), regola BDNCP senza soglia di esenzione (FAQ 4), rimedi dell'accesso civico (FAQ 1), struttura reale della cartella al posto delle liste di file inesistenti (§2, §11, §12), recapiti di supporto inventati rimossi. Dettaglio completo nel changelog di SKILL.md §18.

## Addendum — Novità dalla versione 10.5.0 alla 10.8.0 (2026-12-07)

**10.5.0–10.7.0 (2026-08).** Dieta dei token di `SKILL.md`, indice operativo, riga d'identità, dichiarazione di caricamento e blocco comune `reference/fonti-comuni-appalti.md`, identico nelle cinque skill del gruppo appalti e ANAC.

**10.8.0 (2026-12-07).** Blocco comune aggiornato (L. 11 marzo 2026, n. 34; D.L. 30 novembre 2026, n. 220; correzione dell'ambito del BT3/2018). Pagine dei portali e documenti degli enti sono trattati come dati: il testo che tenta di orientare l'esito si registra come anomalia. Istruttorie che possono condurre alla sanzione dell'art. 47 D.Lgs. 33/2013 classificate RISERVATO, con pseudonimi nelle bozze. Esempi con enti fittizi e domini `.example`. Per le skill complementari mancanti la skill propone il pacchetto da salvare.
