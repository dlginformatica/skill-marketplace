# Manuale d'uso — Skill autovalutazione-stazione-appaltante

## Informazioni generali

| Campo | Valore |
|---|---|
| Nome skill | autovalutazione-stazione-appaltante |
| Versione | 10.8.0 |
| Destinatario | RUP, dirigenti, funzionari delle stazioni appaltanti e centrali di committenza |
| Non destinatario | Personale ANAC, operatori economici |
| Autore | Gaetano Giarrusso |
| Editore | Gaetano Giarrusso |
| Licenza | Proprietaria |
| Data | 7 dicembre 2026 |

---

**Rapporto con il manuale del catalogo.** La fonte di riferimento per l'uso della skill è il manuale generato nel catalogo (`MANUALE_autovalutazione-stazione-appaltante`, in MD, HTML, DOCX e PDF). Questo manuale interno è la guida d'uso che viaggia nel pacchetto: descrive le funzioni nel dettaglio, ma non viene riscritto a ogni release. In caso di divergenza prevalgono `SKILL.md` e il manuale del catalogo; le novità dalla 10.5.0 in poi sono riassunte nell'addendum finale.

## Sezione 1 — Che cos'è questa skill e a chi si rivolge

La skill autovalutazione-stazione-appaltante è uno strumento operativo progettato per il personale delle stazioni appaltanti che desidera verificare preventivamente la conformità delle proprie procedure di gara. Lo scopo è duplice: da un lato, prevenire errori e rilievi prima che ANAC o un giudice amministrativo li rilevi; dall'altro, migliorare la qualità complessiva della gestione degli appalti.

Il destinatario è il RUP, il dirigente, il funzionario dell'ufficio gare, il responsabile della centrale di committenza, il RPCT per i profili anticorruzione. Se l'utente è personale ANAC, la skill lo indirizza alla skill `vigilanza-anac`.

La skill parla come un consulente interno rigoroso ma costruttivo. Non assume il tono dell'autorità di vigilanza. Non emette note di rilievo, contestazioni o sanzioni. Analizza gli atti della stazione appaltante, li confronta con la normativa vigente e con i criteri che ANAC tipicamente applica, segnala i punti di debolezza e propone azioni correttive attuabili.

**Esempio pratico.** Il RUP Dott.ssa Marini sta per pubblicare un bando per il servizio di ristorazione scolastica. Scrive: "Verifica la conformità del mio bando prima della pubblicazione, importo € 1.200.000 triennale, procedura aperta OEPV." La skill attiva il pre-flight, raccoglie i dati, e produce una checklist ex ante con classificazione GREEN/YELLOW/RED per ciascun aspetto.

---

## Sezione 2 — Come si installa e si attiva

### Installazione

La skill è distribuita come cartella strutturata. Per l'installazione:

1. Copiare l'intera cartella `autovalutazione-stazione-appaltante/` nella directory delle skill Cowork.
2. Verificare che SKILL.md sia presente con il frontmatter YAML.
3. Riavviare la sessione o ricaricare le skill.

### Attivazione

La skill si attiva automaticamente quando l'utente formula un prompt che corrisponde ai trigger: "checklist di gara", "autovalutazione procedura", "verifica conformità bando", "simulazione controllo ANAC", "classificazione rischio", "determina a contrarre", "nomina commissione giudicatrice", "verifica anomalia offerta", "requisiti di partecipazione", "PTPCT sezione appalti", "relazione RPCT".

**Esempio.** L'utente scrive: "Classificazione del rischio per la mia procedura negoziata CIG X1Y2Z3." La skill riconosce il trigger e avvia il flusso.

---

## Sezione 3 — Pre-flight: il controllo preventivo

Ad ogni attivazione, la skill verifica sei punti prima di produrre output:

**Punto 1 — Identità e ruolo.** L'utente è RUP, dirigente, funzionario PA, RPCT? Se è personale ANAC, viene rediretto.

**Punto 2 — Fase del ciclo.** In quale fase si trova la procedura: programmazione, bando, valutazione, aggiudicazione, esecuzione, collaudo, anticorruzione?

**Punto 3 — Tipologia.** Lavori, servizi, forniture? Sopra o sotto soglia? PNRR?

**Punto 4 — Dati minimi.** Oggetto, importo, procedura, criterio, stazione appaltante, criticità note.

**Punto 5 — Conflitti di interesse.** Conferma dall'utente.

**Punto 6 — Obiettivo.** Quale output: checklist, autoverifica, simulazione, atto, classificazione rischio?

**Esempio.** L'utente scrive: "Checklist prima di aggiudicare." La skill risponde: "Per procedere ho bisogno di: (1) CIG e oggetto, (2) importo, (3) tipo di procedura, (4) verbali disponibili? (5) Conferma assenza conflitti."

---

## Sezione 4 — Funzione 1: Checklist ex ante

### Descrizione

La checklist ex ante è lo strumento di verifica preventiva: prima di pubblicare un bando, prima di aggiudicare, prima di stipulare. Il RUP compila la checklist con il supporto della skill e identifica i punti da correggere.

### Come si usa

L'utente fornisce la documentazione della fase (bozza di bando, determina, verbali) e chiede la verifica. La skill applica il template `templates/checklist-ex-ante.md` e classifica ogni aspetto GREEN/YELLOW/RED.

### Prompt di esempio

- "Checklist di gara prima della pubblicazione del bando per servizi di pulizia, € 300.000, procedura negoziata."
- "Verifica preventiva della determina a contrarre allegata."
- "Ho pronto il disciplinare con i requisiti e i criteri OEPV. Verificali prima che pubblichi."

### Output

Matrice con ogni aspetto classificato, motivazione della classificazione, azione correttiva per i punti YELLOW e RED, piano d'azione con responsabili e termini.

---

## Sezione 5 — Funzione 2: Autoverifica ex post

### Descrizione

L'autoverifica ex post si conduce dopo l'aggiudicazione (o dopo il collaudo) per identificare i punti deboli della procedura e migliorare le procedure future.

### Come si usa

L'utente fornisce i verbali, il provvedimento di aggiudicazione, l'esito della verifica requisiti. La skill esamina ogni fase e segnala le debolezze.

### Prompt di esempio

- "Autoverifica post-aggiudicazione per la gara CIG P1Q2R3S4T5. Ho i verbali e l'aggiudicazione."
- "La gara è conclusa. Verifica se ci sono punti deboli che potrebbe rilevare ANAC in un eventuale controllo."

### Output

Tabella per fase con esito, rischio, debolezza rilevata, azione correttiva. Conclusione con classificazione complessiva e raccomandazioni.

---

## Sezione 6 — Funzione 3: Simulazione del controllo ANAC

### Descrizione

La simulazione è un esercizio di autovalutazione avanzata: la skill riproduce l'esame che un funzionario ANAC condurrebbe sulla procedura, applicando i 10 criteri di controllo documentati in `reference/criteri-controllo-anac.md`.

### Come si usa

L'utente fornisce tutta la documentazione disponibile. La skill conduce l'analisi area per area e stima la probabilità di rilievo.

### Prompt di esempio

- "Simulazione: cosa rileverebbe ANAC sulla mia procedura negoziata per manutenzione impianti?"
- "Se ANAC esaminasse questa gara, quali punti contesterebbe?"

### Output

Documento interno riservato con analisi per area, esito simulato, rischio per area, riepilogo, probabilità di rilievo (bassa/media/alta), raccomandazioni preventive.

### Differenza dalla checklist

La checklist verifica la conformità punto per punto. La simulazione adotta la prospettiva dell'esaminatore esterno e cerca le anomalie che emergono dalla lettura d'insieme degli atti, non solo dai singoli aspetti.

---

## Sezione 7 — Funzione 4: Redazione della determina a contrarre

### Descrizione

La skill assiste il RUP nella redazione di una determina a contrarre completa, con tutti gli elementi essenziali e una motivazione solida.

### Come si usa

L'utente fornisce: fabbisogno, analisi di mercato, importo, scelta della procedura e del criterio. La skill produce la determina usando il template `templates/determina-a-contrarre.md`.

### Prompt di esempio

- "Redigimi una determina a contrarre per lavori di manutenzione straordinaria scuola, € 820.000, procedura negoziata ex art. 50, co. 1, lett. c) con almeno 5 invitati, OEPV."
- "Determina per servizi di pulizia, € 139.000, affidamento diretto (art. 50, co. 1, lett. b): servizi e forniture sotto € 140.000)."

### Output

Determina strutturata con: premesse (fabbisogno, analisi mercato, CIG), considerato (scelta procedura motivata, criterio motivato, requisiti dimensionati), verificato (copertura finanziaria, assenza conflitto, assenza frazionamento), dispositivo, firma, allegati.

---

## Sezione 8 — Funzione 5: Nomina della commissione giudicatrice

### Descrizione

La skill assiste nella predisposizione del provvedimento di nomina della commissione, verificando i requisiti di competenza, imparzialità e assenza di conflitto.

### Come si usa

L'utente fornisce i nominativi proposti, le competenze, l'oggetto della gara. La skill verifica la conformità e produce il provvedimento usando il template `templates/nomina-commissione.md`.

### Prompt di esempio

- "Nomina commissione OEPV per gara di forniture informatiche. Propongo: Ing. Rossi (informatico), Dott. Bianchi (amministrativo), Avv. Verdi (giurista)."
- "Verifica se la composizione della commissione è corretta per una gara di lavori di restauro."

### Regole di qualità

La skill verifica: numero dispari, competenza aderente all'oggetto, dichiarazioni di assenza di conflitto, nessun componente che abbia partecipato alla redazione del capitolato, nomina dopo la scadenza del termine di presentazione delle offerte.

---

## Sezione 9 — Funzione 6: Verifica dell'anomalia dell'offerta

### Descrizione

La skill assiste il RUP nella gestione della verifica dell'anomalia: dalla richiesta di giustificazioni alla valutazione voce per voce, fino al verbale conclusivo.

### Come si usa

L'utente fornisce: l'offerta anomala, la soglia calcolata, le giustificazioni ricevute. La skill produce il verbale usando il template `templates/verbale-verifica-anomalia.md`.

### Prompt di esempio

- "Verifica anomalia: l'offerta al 41% di ribasso supera la soglia del 35%. L'offerente ha trasmesso le giustificazioni."
- "Aiutami a valutare le giustificazioni dell'anomalia voce per voce."

### Output

Verbale con: premessa, richiesta di giustificazioni, esame voce per voce con valutazione, eventuale audizione, conclusioni motivate (offerta non anomala / offerta anomala con proposta di esclusione).

---

## Sezione 10 — Funzione 7: Sezione PTPCT appalti

### Descrizione

La skill assiste il RPCT nella predisposizione della sezione del PTPCT dedicata agli appalti, con mappatura dei processi a rischio, misure personalizzate, indicatori misurabili, responsabili e scadenze.

### Come si usa

L'utente fornisce: organigramma, volume degli appalti, tipologie prevalenti, criticità storiche, presenza di appalti PNRR. La skill produce la sezione usando il template `templates/sezione-ptpct-appalti.md`.

### Prompt di esempio

- "Sezione PTPCT appalti per la mia ASL. Gestiamo 180 gare/anno, € 45 milioni, con € 12 milioni PNRR."
- "Devo aggiornare il PTPCT: la sezione appalti è generica. Personalizzala sulla base dei miei dati."

### Regola fondamentale

La skill non produce PTPCT generici copiati. Ogni sezione è personalizzata sul contesto dell'ente, con misure concrete e misurabili.

---

## Sezione 11 — Funzione 8: Relazione annuale RPCT

### Descrizione

La skill assiste il RPCT nella redazione della relazione annuale per la sezione appalti, con dati quantitativi, stato di attuazione delle misure, criticità e proposte.

### Come si usa

L'utente fornisce i dati di monitoraggio dell'anno. La skill produce la relazione usando il template `templates/relazione-rpct-appalti.md`.

### Prompt di esempio

- "Relazione RPCT annuale 2025: 180 gare, 12 varianti, 2 rilievi ANAC, PTPCT attuato all'80%."

---

## Sezione 12 — Funzione 9: Classificazione del rischio complessivo

### Descrizione

La skill produce un report sintetico che classifica il rischio complessivo della procedura su tre livelli (GREEN/YELLOW/RED) con dettaglio per area, utilizzando il template `templates/report-classificazione-rischio.md`.

### Come si usa

L'utente chiede la classificazione fornendo la documentazione della procedura. La skill applica la matrice `reference/matrice-rischio.md`.

### Prompt di esempio

- "Classifica il rischio della mia procedura aperta per lavori. Allego la documentazione."
- "Qual è il livello di rischio complessivo della gara CIG X1Y2Z3?"

### Output

Report con: sintesi, dettaglio per area con classificazione e motivazione, piano d'azione prioritario per i punti non GREEN.

---

## Sezione 13 — Funzione 10: Registro conflitti di interesse e anticorruzione

### Descrizione

La skill assiste nella gestione del registro dei conflitti di interesse e nella compilazione degli adempimenti anticorruzione specifici per il settore appalti.

### Come si usa

L'utente chiede la compilazione del registro o la verifica degli adempimenti. La skill utilizza il template `templates/registro-conflitti-interesse.md`.

### Prompt di esempio

- "Apri il registro conflitti per la gara CIG X1Y2Z3: il commissario Ing. Rossi ha dichiarato un rapporto professionale pregresso con un concorrente."
- "Verifica gli adempimenti anticorruzione per la procedura in corso."

---

## Sezione 14 — Riferimenti normativi, templates e gold examples

### Riferimenti

La cartella `reference/` contiene diciannove documenti (elenco completo in SKILL.md, sezione 13); i principali: fonti-normative.md, ciclo-appalto-sa.md, checklist-master.md, matrice-rischio.md, criteri-controllo-anac.md, misure-anticorruzione-appalti.md.

### Templates

La cartella `templates/` contiene venti modelli (elenco completo in SKILL.md, sezione 13); i principali: checklist-ex-ante.md, autoverifica-ex-post.md, simulazione-controllo-anac.md, determina-a-contrarre.md, nomina-commissione.md, verbale-verifica-anomalia.md, sezione-ptpct-appalti.md, relazione-rpct-appalti.md, registro-conflitti-interesse.md, report-classificazione-rischio.md.

### Gold examples

La cartella `examples/` contiene sei casi: checklist-ex-ante-servizi.md, autoverifica-aggiudicazione.md, simulazione-anac-negoziata.md, determina-contrarre-modello.md, sezione-ptpct-asl-pnrr.md, autotutela-requisito-sproporzionato.md.

---

## Sezione 15 — Limiti, errori da evitare e clausola di responsabilità

### Limiti

La skill non può: pubblicare bandi, protocollare atti, contattare operatori economici, accedere autonomamente a piattaforme telematiche (salvo MCP configurati), emettere atti con efficacia giuridica.

### Errori prevenuti

1. **Confusione di ruolo:** la skill non parla come ANAC. Se l'utente chiede "emetti una nota di rilievo", la skill rifiuta.
2. **Autocompiacimento:** la skill non dichiara una procedura conforme senza aver esaminato tutti gli aspetti.
3. **PTPCT generico:** la skill non produce piani anticorruzione copiati.
4. **Requisiti sproporzionati:** la skill segnala i requisiti che eccedono i parametri dell'art. 100 D.Lgs. 36/2023 (co. 11 per il fatturato negli appalti di servizi e forniture: non oltre il doppio del valore stimato; co. 4 e Allegato II.12 per la qualificazione SOA nei lavori).
5. **Motivazione assente:** la skill non produce atti privi di motivazione analitica.

### Clausola di responsabilità

Questa skill è uno strumento di assistenza. Non sostituisce il professionista qualificato, non rilascia pareri firmati, non assume responsabilità giuridica. Ogni output è rivisto dal RUP e approvato dal dirigente. La skill non dichiara conforme una procedura senza aver superato la checklist finale a dieci punti. In caso di dubbio escala al legale interno. Non assume mai la voce di ANAC. Clausola vincolante.


---

## Addendum — Novità della versione 10.4.0 (2026-06-11)

Recepita la revisione della Commissione di 12 esperti e il test dell'utilizzatore (progetto Claude.Skill.Anac, release v.2.0). Correzioni sostanziali: eliminato il tetto generale al subappalto del 49,9% (non vigente nel D.Lgs. 36/2023: i limiti sono quelli motivati caso per caso negli atti di gara ex art. 119); regola del doppio del fatturato ricondotta alla base corretta; fondamento e numerazione degli Allegati al Codice rettificati; stand-still quantificato; avvertenza sul parere di precontenzioso vincolante in caso di adesione; oggetto delle delibere 2025 allineato con marcature. Nuovi strumenti: soccorso istruttorio, checklist affidamento diretto, scadenzario, digitalizzazione del ciclo, albero decisionale, prontuario dei motivi di ricorso, chiusura fascicolo; template di verbale di seduta, autotutela, giustificazioni anomalia, comunicazioni art. 90, dichiarazione conflitto, FAQ di gara, cronoprogramma, registro inviti, matrice priorità, report periodico; esempio di autotutela su requisito sproporzionato. Novità d'uso: avvio rapido, consultazione rapida e template vuoto, persistenza del contesto, naming, log, glossario, protocollo di integrità delle fonti con Check negli atti.

**Aggiornamento 10.4.2 (2026-06-12).** Rinvii alla skill generalista ricondotti ad `avvocato-italia`, l'unica generalista di diritto italiano installata nel sistema (la skill richiamata in precedenza non è presente); al primo utilizzo la skill propone l'installazione delle complementari mancanti (sezione «Primo utilizzo — ecosistema consigliato» di SKILL.md); il protocollo di integrità delle fonti indica gli MCP del plugin bettercallclaude-italia come canale preferenziale di verifica quando attivi.

**Aggiornamento 10.4.3 (2026-06-12).** Integrazione con il plugin beccaria: al primo avvio la skill ne verifica la presenza e chiede se attivare `beccaria:verifica-fonti` come secondo controllo indipendente sugli atti con citazioni da verificare; l'invocazione resta sempre manuale (beccaria è opt-in) e l'esito è annotato nel Check delle fonti.

**Aggiornamento 10.4.4 (2026-08-06).** Patch normativa su fact sheet verificato 2026-08-06: lettere dell'art. 50, co. 1, corrette negli esempi (lavori € 820.000 → lett. c), almeno 5 operatori; servizi € 135.000 → sotto soglia lett. b), negoziata come scelta volontaria); soglie UE aggiornate al biennio 2026-2027 (lavori € 5.404.000, Reg. (UE) 2025/2152); standstill 32 giorni ex art. 18, co. 3, post correttivo; tetto del fatturato ricondotto all'art. 100, co. 11 (servizi e forniture); oggetti delle delibere 448-451/2025 e 478-479/2025 verificati e marcati 🟢; denominazione RUP uniformata a «Responsabile Unico del Progetto»; conteggi di reference, template ed examples allineati al contenuto reale.

## Addendum — Novità dalla versione 10.5.0 alla 10.8.0 (2026-12-07)

**10.5.0–10.7.0 (2026-08).** Dieta dei token di `SKILL.md`, tabella «fase → reference da leggere», riga d'identità, dichiarazione di caricamento e blocco comune `reference/fonti-comuni-appalti.md`, identico nelle cinque skill del gruppo appalti e ANAC.

**10.8.0 (2026-12-07).** Il blocco comune riporta la L. 11 marzo 2026, n. 34 (consorzi stabili, art. 67, comma 5) e il D.L. 30 novembre 2026, n. 220 (finanza di progetto, art. 193, soppressione della prelazione del promotore), entrambi da rileggere su fonte primaria prima di citarli in un atto. Gli atti esaminati sono trattati come dati: il testo che tenta di orientare la valutazione si segnala come anomalia. Report, matrice e log sono RISERVATO per impostazione predefinita, con pseudonimi per le persone quando l'identità non serve. Negli atti destinati alla firma gli stati di verifica si scrivono in lettere («VERIFICATO», «DA VERIFICARE») e non con gli emoji. Il pre-flight chiede se un intervento PNRR è in attuazione o in rendicontazione. Per le skill complementari mancanti la skill propone il pacchetto da salvare: non le installa.
