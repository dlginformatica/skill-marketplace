# Metodologia CNIL per la DPIA — riferimento operativo integrale

**Fonte primaria:** CNIL, *Privacy Impact Assessment (PIA) 1: Methodology*, edizione
febbraio 2018; *PIA 2: Templates*, febbraio 2018; *PIA 3: Knowledge bases*, febbraio
2018 (tutte scaricabili da cnil.fr, pagina "Privacy Impact Assessment (PIA)").
Il metodo applica l'approccio EBIOS (ANSSI) alla protezione dei dati personali, è
conforme ai criteri delle Linee guida WP 248 rev. 01 e compatibile con ISO 31000.

## 1. Impianto generale

La conformità poggia su **due pilastri**:
1. **principi fondamentali e diritti**, "non negoziabili", fissati dalla legge: vanno
   rispettati sempre, qualunque sia natura, gravità e probabilità dei rischi;
2. **gestione dei rischi** sulla sicurezza dei dati che impattano la vita privata degli
   interessati: determina le misure tecniche e organizzative appropriate.

Il percorso è **iterativo**, in quattro sezioni: (1) Contesto → (2) Principi
fondamentali → (3) Rischi → (4) Validazione; se la validazione non è raggiunta si
ritorna alle sezioni precedenti. Va avviato **alla progettazione** del trattamento
(privacy by design, art. 25 GDPR) e mantenuto nel tempo (riesame periodico, ad es.
annuale, e a ogni cambiamento significativo).

Ruoli tipici (adattati all'Italia): autorità decisionale = titolare; committente di
progetto = funzione di business; realizzatore = funzione IT/fornitore; DPO = consiglia,
sorveglia, rende il parere ex art. 35, par. 2; CISO/referente sicurezza = supporta su
misure e rischi.

## 2. Sezione 1 — Studio del contesto

Obiettivo: visione chiara del trattamento considerato.

**1.1 Panoramica**
- descrizione sintetica: natura, ambito, contesto, finalità, poste in gioco
  ("quali benefici attesi per organizzazione, interessati, società?");
- titolare e responsabili (processor) identificati;
- riferimenti applicabili: codici di condotta approvati (art. 40), certificazioni
  (art. 42), policy di sicurezza, standard di settore.

**1.2 Dati, processi e supporti**
- per ogni categoria di dati: destinatari e durate di conservazione;
- processi e **asset di supporto** lungo l'intero ciclo di vita (dalla raccolta alla
  cancellazione). Tipologie di asset: hardware e supporti elettronici; software; canali
  informatici; persone; documenti cartacei; canali di trasmissione cartacei.

## 3. Sezione 2 — Studio dei principi fondamentali

**2.1 Proporzionalità e necessità** — spiegare e giustificare le scelte per:
1. finalità: determinate, esplicite e legittime (art. 5, par. 1, lett. b GDPR);
2. base giuridica: liceità del trattamento, divieto di sviamento di finalità (art. 6;
   dimostrare anche la legittimità dei destinatari);
3. minimizzazione: dati adeguati, pertinenti e limitati (art. 5, par. 1, lett. c;
   dimostrare che i destinatari hanno effettiva necessità di accedervi);
4. qualità dei dati: esatti e aggiornati (art. 5, par. 1, lett. d);
5. durate di conservazione: limitate (art. 5, par. 1, lett. e).
Per ciascun punto: verificare se un miglioramento è necessario e possibile; in caso
affermativo, prevedere misure correttive.

**2.2 Diritti degli interessati** — identificare e descrivere le misure (esistenti o
previste) per:
1. informativa (trattamento corretto e trasparente, artt. 12, 13, 14);
2. consenso, ove applicabile: espresso, dimostrabile, revocabile (artt. 7-8;
   giustificare i casi in cui non è richiesto);
3. accesso e portabilità (artt. 15 e 20);
4. rettifica e cancellazione (artt. 16 e 17);
5. limitazione e opposizione (artt. 18 e 21);
6. responsabili del trattamento: identificati e vincolati da contratto (art. 28);
7. trasferimenti fuori UE: rispetto del capo V (artt. 44-49).

Esito di sezione: per ogni controllo un giudizio sintetico su quattro valori
(non applicabile / insoddisfacente / miglioramento pianificato / accettabile) e le
misure correttive.

## 4. Sezione 3 — Studio dei rischi sulla sicurezza dei dati

**Definizione di rischio privacy** (catena CNIL): una **fonte di rischio** (es.
dipendente corrotto da un concorrente) sfrutta le **vulnerabilità degli asset di
supporto** (es. file system che consente manipolazioni) in un contesto di **minacce**
(es. esfiltrazione via e-mail) provocando un **evento temuto** (es. accesso illegittimo
ai dati) sui **dati personali** (es. archivio clienti), generando **impatti potenziali**
sulla vita privata degli interessati (es. sollecitazioni indesiderate, problemi
personali o professionali).

**Tre eventi temuti canonici** (e violazione corrispondente):
1. accesso illegittimo ai dati → violazione di riservatezza;
2. modifica indesiderata dei dati → violazione di integrità;
3. scomparsa dei dati → violazione di disponibilità.

**3.1 Misure esistenti o previste** — tre famiglie:
1. misure specifiche sui dati trattati (cifratura, anonimizzazione, partizionamento,
   controllo accessi, tracciabilità, ecc.);
2. misure generali di sicurezza del sistema (sicurezza dell'esercizio, backup,
   sicurezza hardware, ecc.);
3. misure organizzative / governance (policy, gestione progetti, personale, incidenti
   e violazioni, terzi, ecc.).
Catalogo completo in `03_basi-conoscenza.md`.

**3.2 Valutazione dei rischi** — per ciascun evento temuto:
1. determinare gli impatti potenziali sugli interessati ("che cosa temiamo che accada
   alle persone?");
2. stimare la **gravità** in funzione del carattere pregiudizievole degli impatti e
   delle misure che possono modificarli;
3. identificare minacce ("come potrebbe accadere?") e fonti di rischio ("chi o che
   cosa potrebbe causarlo?");
4. stimare la **probabilità** in funzione delle vulnerabilità degli asset, delle
   capacità delle fonti di rischio e delle misure esistenti;
5. decidere se il rischio è accettabile; altrimenti proporre misure aggiuntive e
   ristimare → **rischio residuo**.

Scale a 4 livelli (dettaglio e regole in `03_basi-conoscenza.md`):
gravità = 1 Trascurabile / 2 Limitata / 3 Significativa / 4 Massima;
probabilità = 1 Trascurabile / 2 Limitata / 3 Significativa / 4 Massima.

## 5. Sezione 4 — Validazione della DPIA

**4.1 Preparazione del materiale**
1. sintesi visuale delle misure sui principi fondamentali (per ciascuna: conforme /
   da migliorare);
2. sintesi visuale delle misure di sicurezza (conformi alle buone pratiche / da
   migliorare);
3. **mappa dei rischi**: piano cartesiano gravità (Y) × probabilità (X), con posizione
   iniziale e residua dei tre rischi;
4. **piano d'azione**: per ogni misura aggiuntiva → responsabile, costo (finanziario o
   in carico di lavoro), termine. Scale CNIL del piano: difficoltà (bassa/moderata/alta),
   costo (nullo/moderato/alto), termine (trimestre/anno/3 anni), avanzamento (non
   avviato/in corso/completato);
5. documentazione formale di: **parere del DPO** (art. 35, par. 2) e **opinione degli
   interessati o loro rappresentanti** (art. 35, par. 9; se non raccolta,
   giustificazione documentata).

**4.2 Validazione formale** — decisione motivata del titolare alla luce delle poste in
gioco e dei pareri: (a) validata; (b) condizionata a miglioramenti (specificare quali);
(c) respinta (insieme al trattamento). Se necessario, iterare le sezioni precedenti.

## 6. Copertura dell'art. 35, par. 7 GDPR (tavola di corrispondenza)

| Requisito art. 35, par. 7 | Sezione del metodo CNIL |
|---|---|
| a) descrizione sistematica dei trattamenti e finalità | 1. Contesto |
| b) valutazione di necessità e proporzionalità | 2. Principi fondamentali |
| c) valutazione dei rischi per diritti e libertà | 3. Rischi |
| d) misure previste per affrontare i rischi e dimostrare la conformità | 2 + 3 + 4 (piano d'azione) |
| Parere DPO (par. 2) e opinione interessati (par. 9) | 4. Validazione |

La tavola integrale dei criteri WP 248 coperti dal metodo è pubblicata in appendice
alla guida PIA-1 della CNIL ("Cover of the criteria of the WP29-Guidelines").

## 7. Il software open source PIA della CNIL

Caratteristiche (pagina cnil.fr "The open source PIA software", pubblicata il
5 dicembre 2017, e repository GitHub LINCnil):
- interfaccia didattica che ripercorre il metodo passo-passo, con strumenti di
  visualizzazione dei rischi (mappa e panoramica);
- base di conoscenza giuridica e tecnica contestuale (contenuti estratti da GDPR,
  guide PIA e guida sicurezza CNIL);
- strumento modulare e personalizzabile (modelli di DPIA duplicabili per insiemi di
  trattamenti simili; codice sorgente libero, modificabile);
- versione portable (Windows/macOS/Linux) e versione web front-end/back-end
  (repo `LINCnil/pia` e `LINCnil/pia-back`);
- disponibile anche in **italiano**: la versione italiana del tool è stata realizzata
  in collaborazione con il Garante, che il 27 aprile 2018 ne ha dato notizia
  raccomandandolo in particolare alle PMI (doc. web n. 8581268), precisando che non è
  un modello obbligatorio ma un supporto;
- flusso interno del tool: ogni sezione si compila, si **sottopone a valutazione**
  (tutti i campi obbligatori; ogni rischio richiede almeno una misura associata), si
  valida; la pagina del parere DPO si sblocca solo quando tutte le sezioni sono
  valutate; il report finale è esportabile.

Questa skill replica fedelmente quel flusso in forma conversazionale e ne estende il
triage al quadro italiano.
