# ATTRIBUZIONE — camera-di-consiglio-amministrativa

## Da dove viene

Questa skill deriva da `camera-di-consiglio` dell'**Avv. Giovanna Panucci**, che si ringrazia
per averla ideata, provata e resa disponibile con licenza MIT. Sono suoi: l'idea di simulare un
collegio italiano al posto di una giuria; la procedura dal fascicolo alla consegna; lo studio
alla cieca; i metodi di lettura diversi per ciascun giudice; l'obbligo di scrivere la migliore
motivazione di ogni soluzione prima di scegliere; il verbale dei voti; le regole comuni per gli
agenti.

- **Repository di provenienza:** <https://github.com/avvocatopanucci/camera-di-consiglio>
- **Versione di riferimento:** commit `809ba98d46d04fda661f83681f181596bef0debc` del 15
  novembre 2026, nella variante locale `2026.11.15-dlg.3`.
- **Licenza:** MIT. Il testo, con la nota di copyright dell'autrice, è nel file `LICENSE`.

## Di chi è l'adattamento

L'adattamento al processo amministrativo è di **Gaetano Giarrusso**, che lo ha chiesto e
diretto, e di **Claude (Anthropic)**, che lo ha scritto in Cowork. La skill è per uso privato e
non è ridistribuita. L'autrice non ha visto né approvato questo adattamento: gli errori che
contiene non le sono imputabili.

## Che cosa è nuovo rispetto alla skill di partenza

| File | Origine |
|---|---|
| `SKILL.md` | Riscritto sulla traccia di quello di partenza. Nuovi: varianti, passo 4-bis, graduazione e assorbimento, pronunce consentite, varianti `straordinario` e `gerarchico` |
| `references/regole-amministrativo.md` | Nuovo. Sostituisce `regole.md` |
| `references/metodo-giurisprudenza.md` | Nuovo |
| `references/ruoli-amministrativo.md` | Derivato da `ruoli.md`: struttura e più formule sono dell'autrice; nuovi i ruoli di amministrazione e controinteressato e i metodi di lettura |
| `references/codice/` | Nuovo: dati di Normattiva |
| `references/precedenti-metodo/` | Nuovo: due sentenze dal sito della giustizia amministrativa |

## Dati inclusi

- **Codice del processo amministrativo e norme di attuazione** (D.Lgs. 2 luglio 2010, n. 104,
  allegati 1 e 2) e **articoli 276 c.p.c. e 118 disp. att. c.p.c.**: Normattiva Open Data
  (dati.normattiva.it), collezione «Codici», formato vigente, esportazione Akoma Ntoso,
  scaricata il 19 novembre 2026. Licenza CC BY 4.0. Testo estratto senza modifiche di
  contenuto. Copia di consultazione: non si aggiorna da sola e può essere incompleta.
- **Sentenze dell'Adunanza plenaria n. 5 del 2015 e n. 2 del 2026**: testi integrali dal sito
  ufficiale della giustizia amministrativa, scaricati il 19 novembre 2026 con lo script della
  skill `ricerca-giustizia-amministrativa`. Contengono i nomi delle parti e dei difensori come
  pubblicati dal sito.

## Limiti di questa versione (0.3.1)

- **Collaudo su un solo caso.** Il 10 dicembre 2026 la 0.3.0 è stata collaudata su un caso
  inventato («Ampliamento Alfa»: diniego di permesso di costruire plurimotivato, preavviso di
  rigetto omesso, perizia depositata tardi, regolamento presupposto non impugnato, condanna al
  rilascio), variante `tar` + `rapida`, dieci agenti, in un ambiente senza LexItalia. La
  procedura è arrivata alla sentenza; il collaudo ha trovato quattro difetti di istruzione,
  corretti in questa versione. Non sono state collaudate le varianti `consiglio-di-stato`,
  `straordinario` e `gerarchico`, la discussione, le repliche, il passo 4-bis, l'ordinanza
  istruttoria e la difesa contro testi anomali nel fascicolo. Rapporto in
  `revisione/COLLAUDO_2026-12-10.md` del catalogo.
- **Validazione delle regole.** Il 10 dicembre 2026 il titolare della skill ha dichiarato
  validate le regole. La dichiarazione è registrata come tale: non sostituisce il collaudo e non
  indica chi ha condotto la verifica né su quali parti.
- **Revisione e collaudo di chi ha scritto la skill.** La versione 0.2.0 corregge i difetti trovati rileggendo
  la 0.1.0 dal punto di vista del magistrato, del difensore dell'amministrazione e del difensore
  del ricorrente; la 0.3.0 applica le correzioni dell'analisi 1.1 (azione di adempimento, atti
  presupposti non impugnati, misure dell'art. 26, termini di deposito, riassunzione dopo la
  rimessione, atti come dati, riservatezza, requisiti dello script ga.py). Rilettura e analisi
  sono di chi ha scritto la skill.
- **Il c.p.a. è verificato dal vivo solo in parte.** Il 7 dicembre 2026 sono stati letti dal
  vivo con LexItalia gli artt. 5, 6, 26, 29, 30, 31, 34, 35, 73, 76, 101 e 105. I nove letti per
  la 0.2.1 coincidono con la copia salvo differenze grafiche; gli artt. 29, 30 e 31 confermano i
  testi delle correzioni 0.3.0. Gli altri articoli sono letti sulla copia del 19 novembre
  2026. L'art. 21-octies della legge 7 agosto 1990, n. 241, è stato letto dal vivo.
- **Ricorsi amministrativi.** Del D.P.R. 1199 del 1971 sono stati letti dal vivo gli artt. 1,
  5, 6, 8, 9, 10, 13 e 14. Composizione e ordine di voto del collegio che esprime il parere sul
  ricorso straordinario sono scelte di simulazione. La variante `gerarchico` non simula un
  collegio, perché la legge non ne prevede uno.
- **Metodo.** Le regole su ordine delle questioni, graduazione e assorbimento vengono da due
  sentenze. Non sono documentati: ordine tra ricorso principale e incidentale nelle gare,
  limiti del sindacato sulla discrezionalità, valore degli argomenti che l'amministrazione
  porta in giudizio senza che siano nel provvedimento, liquidazione di danno e spese.
- **Termini.** Le date del fascicolo sono confrontate con i termini degli artt. 29, 41 e 45
  c.p.a. senza calcolare sospensioni e proroghe; i depositi in vista dell'udienza sono confrontati
  con i termini dell'art. 73, comma 1, senza calcolare la sospensione feriale.
- **Trigger.** In una prova con due giudici ciechi su 49 frasi la skill è stata scelta in
  tutte le 21 frasi attese e in nessuna delle altre, comprese quelle che usano le formule di
  `camera-di-consiglio` su un caso amministrativo. Il corpus è di chi ha scritto la skill, e
  `camera-di-consiglio` non contiene l'esclusione reciproca.
- **Varianti escluse.** Fase cautelare, forma semplificata, rito appalti, ottemperanza,
  Adunanza plenaria.
