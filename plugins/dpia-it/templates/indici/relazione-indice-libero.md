# Indice libero o ereditato da una DPIA esistente — formato e regole

*Guida della Modalità C per il caso in cui il committente impone un proprio indice
(modello aziendale, schema di gruppo, indice di una DPIA precedente da aggiornare).
La forma è libera; i vincoli riguardano solo ciò che rende il documento verificabile.*

## 1. Vincoli di forma minimi

1. **Titolo** di primo livello (`# …`) e, subito sotto, la **tabella di intestazione**
   con i campi `Trattamento valutato`, `Titolare del trattamento`, `Versione del
   documento`, `Data`, `Redatto da`, `Classificazione`, `Base metodologica`,
   `Metrica del rischio` (contenuto C42). Campi aggiuntivi sono ammessi.
2. **Intestazioni Markdown** per ogni capitolo (`##`, `###`); se il documento usa
   parti, ciascuna è un'intestazione di primo livello che inizia con `Parte` seguito
   dal numero romano. I capitoli numerati ricevono la chiave descritta in
   `references/08_matrice-copertura.md`, par. 5; quelli non numerati sono
   referenziati per titolo tra virgolette.
3. **Capitolo della metrica** con la tabella `| Parametro | Valore |`
   (`references/09_metriche-rischio.md`, par. 6).
4. **Tabella dei rischi** con intestazioni riconoscibili (`09_metriche-rischio.md`,
   par. 7), anche se il resto dell'analisi è in prosa.
5. **Allegato «Mappa di copertura»** come ultimo allegato, con tutte le righe
   C01…C45.

Tutto il resto (ordine dei capitoli, titoli, presenza di tabelle, lunghezza) è
deciso dal committente.

## 2. Procedura per un indice ereditato

1. Importare l'indice: elencare i capitoli nell'ordine originale, conservando titoli
   e numerazione (se la DPIA precedente è un PDF o un DOCX, estrarre l'indice e
   verificare che ogni capitolo abbia un'intestazione Markdown dopo la conversione).
2. Far generare la proposta di mappa: `python3 scripts/dpia_tool.py copertura
   --proponi <file.md>`; lo strumento abbina i capitoli ai contenuti C01…C45 per
   titolo e per indicatori di presenza e produce una mappa con stato `da confermare`.
3. Confermare la mappa riga per riga con il compilatore: per ogni contenuto
   decidere il capitolo che lo ospita (o aggiungerne uno) e lo stato; le righe di
   classe C non pertinenti ricevono `non applicabile` con motivazione.
4. Redigere o integrare i capitoli finché tutte le righe M risultano `coperto`.
5. Eseguire `python3 scripts/dpia_tool.py controlla <file.md>` (quality gate).

## 3. Esempio minimo (indice aziendale a cinque capitoli)

```
# Piattaforma di prenotazione — Valutazione d'impatto sulla protezione dei dati

| Campo | Valore |
|---|---|
| Trattamento valutato | Prenotazione e accesso ai servizi tramite app |
| Titolare del trattamento | Committente |
| Versione del documento | v. 1.0 |
| Data | 15/11/2026 |
| Redatto da | Ufficio privacy; funzione IT |
| Classificazione | USO INTERNO |
| Base metodologica | Modello di gruppo MG-DPIA-02; art. 35-36 GDPR; WP 248 rev. 01 |
| Metrica del rischio | personalizzata |

## 1. Il trattamento
## 2. Perché il trattamento è lecito e proporzionato
## 3. I rischi per le persone
### 3.1 Come misuriamo il rischio
### 3.2 Scenari e stime
## 4. Le misure
## 5. Pareri, decisione e riesame

# Allegati
## Allegato — Mappa di copertura
| ID | Contenuto | Capitoli | Stato | Note |
|---|---|---|---|---|
| C01 | Identificazione del trattamento e dei soggetti | 1 | coperto | |
| C02 | Motivazione dell'obbligo di DPIA | 2 | coperto | |
| … | … | … | … | … |
| C26 | Controllo a distanza dei lavoratori | — | non applicabile | gli interessati sono clienti, non lavoratori |
| … | … | … | … | … |
| C45 | Pubblicazione | 5 | assente | avviso accettato: decisione rinviata al riesame |
```

Nell'esempio il capitolo `3.1` ospita la tabella della metrica e `3.2` la tabella
dei rischi; la riga C45 (classe R) resta `assente` e genera un avviso non bloccante.

## 4. Casi tipici di non conformità di un indice ereditato

| Situazione | Effetto nel quality gate | Rimedio |
|---|---|---|
| Nessun capitolo motiva l'obbligo di DPIA (C02) | difetto bloccante | aggiungere un capitolo o un paragrafo di triage con riferimenti all'art. 35, par. 3, all'elenco del Garante o ai criteri WP 248 |
| Stima del rischio unica per tutto il trattamento (C32) | difetto bloccante | distinguere almeno i tre eventi temuti con stime separate |
| Metrica citata per nome ma senza scale né soglia (C28) | difetto bloccante | inserire la tabella `| Parametro | Valore |` |
| Opinione degli interessati non menzionata (C39) | difetto bloccante | raccogliere l'opinione o motivare per iscritto la mancata raccolta |
| Misure previste senza responsabile e termine (C35) | avviso | completare il piano d'azione |
| Riesame non disciplinato (C41) | difetto bloccante | aggiungere periodicità, eventi e responsabile |
