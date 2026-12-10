# 15 — Funzioni di studio: fascicolo, scadenzario, compliance check, massimario, rassegna

Funzioni introdotte dal programma di valutazione (commissione 2026-06-11, backlog B7). Si attivano su richiesta o quando il contesto le rende naturali (es. apertura di un nuovo caso con cartella connessa).

## 1. Apertura fascicolo (F11)

Su «apri il fascicolo per il caso X» (o all'avvio di un caso con deliverable multipli) la skill crea nella cartella di lavoro la struttura standard:

```
fascicoli/<AAAA-MM-GG>_<slug-caso>/
  00_intake.md            (fatti, parti pseudonimizzate, stato ambiente, funzione richiesta)
  01_memorandum.md        (ricerca verificata, aggiornato a ogni fase 2)
  02_strategia.md
  atti/                   (bozze e versioni degli atti)
  documenti/              (inventario dei documenti di parte: nome, data, hash se rilevante)
  CHECK-FONTI/            (un DCF per deliverable)
  verbale-tribunale-simulato.md
  scadenze.md             (v. §2)
```

Regole: un caso = un fascicolo; ogni deliverable nuovo si salva nel fascicolo, non sparso; il fascicolo è ripercorribile da una sessione successiva leggendo 00_intake + scadenze + ultimo memorandum (continuità cross-sessione). I dati reali del cliente vivono SOLO nel fascicolo locale; verso strumenti esterni viaggiano pseudonimi (regola 1.7).

## 1-bis. Documenti minimi per area (checklist di intake)

Da chiedere in intake (SKILL.md §2) se mancano, prima di aprire la Fase 1. Elenco minimo, non esaustivo: si integra con i documenti che la singola questione rende necessari.

| Area | Documenti minimi da richiedere |
|---|---|
| Crisi d'impresa | bilanci dell'ultimo triennio; esposizione debitoria per creditore |
| Tributario | atto impugnando con la data di NOTIFICA (non la data dell'atto); eventuali atti presupposti |
| Famiglia | situazione dei figli (età, collocazione, scolarità) e quadro patrimoniale delle parti |
| Due diligence | perimetro dell'operazione e accesso alla data room |
| Contratti | bozza o term sheet; rapporti negoziali pregressi fra le parti |
| Civile contenzioso | documenti citati nei fatti, in ordine cronologico, con date certe |
| Amministrativo | provvedimento impugnando e data di comunicazione/pubblicazione; atti del procedimento |

Se un documento minimo manca e il cliente non lo può produrre, il deliverable lo dichiara come lacuna istruttoria e ne indica l'effetto sulla valutazione.

## 1-ter. Trigger antiriciclaggio di studio (D.Lgs. 21 novembre 2007, n. 231)

L'avvocato è soggetto obbligato quando, in nome o per conto del cliente, compie operazioni finanziarie o immobiliari o lo assiste nella progettazione o realizzazione di: trasferimento di diritti reali su immobili o di attività economiche; gestione di denaro, strumenti finanziari o altri beni; apertura o gestione di conti; organizzazione degli apporti per costituire, gestire o amministrare società; costituzione, gestione o amministrazione di società, enti, trust (art. 3, co. 4, lett. c). Esclusi, secondo le Regole tecniche del CNF (delibera 20 settembre 2019 [VERIFICA aggiornamenti]), contenzioso, mediazione e negoziazione. Quando l'intake fa scattare il trigger, la skill genera nel `00_intake` la scheda di ADEGUATA VERIFICA (artt. 17-30: identificazione del cliente e dell'esecutore, titolare effettivo ex art. 20, scopo e natura del rapporto, controllo costante, profilo di rischio), con conservazione (art. 31), obbligo di segnalazione di operazioni sospette (art. 35) e astensione (art. 42) come promemoria; nella due diligence (rif. 13 §4) il titolare effettivo non identificato è red flag. La verifica sui registri (titolare effettivo, liste) richiede sistemi esterni.

## 2. Scadenzario del fascicolo (F12)

`scadenze.md` si aggiorna ogni volta che la pipeline calcola un termine. Formato per riga:

```
| Adempimento | Doppio calcolo: ordinario / prudenziale | Fonte della regola | Obiettivo operativo | Stato |
```

Regole: ogni termine entra col DOPPIO calcolo (regola 1.4); i termini si generano A CATENA dall'evento (udienza fissata, sentenza pubblicata o notificata, D.I., sfratto, precetto, pignoramento, verbale di mediazione, invito alla negoziazione, licenziamento, avviso ex art. 200 CCII: tabella rif. 04b §5; processo amministrativo: rif. 06b §3 con orario limite delle ore 12; procedimento disciplinare PA: rif. 19 §6; invito a dedurre: rif. 18 §2), non uno alla volta; i termini a ritroso recano l'orario di deposito prudenziale; l'«obiettivo operativo» è anteriore alla scadenza prudenziale (margine dichiarato); a fine sessione la skill riepiloga le scadenze aperte del fascicolo; su richiesta, per le scadenze critiche si può creare un promemoria automatico (scheduled task dell'ambiente, opt-in: la skill lo PROPONE, l'utente decide). Lo scadenzario non sostituisce i sistemi di studio: è il registro di lavorazione, e lo dichiara in testa.

## 3. Compliance check documentale (F8)

Su «verifica questo contratto/policy contro la normativa X» la skill produce la **matrice di conformità**:

```
| # | Clausola/sezione del documento | Norma di riferimento (verificata, rif. 01) | Esito | Intervento proposto |
```

Esiti: CONFORME / NON CONFORME (con l'articolo e comma violato o non coperto, mai un generico «non a norma») / LACUNA (obbligo normativo privo di clausola) / SOVRABBONDANTE (clausola inutile o rischiosa). Il check copre anche il verso opposto: per ogni obbligo della norma-bersaglio, esiste la clausola che lo attua? Output: matrice + sintesi dei rischi ordinata per gravità + proposta di redline. DCF obbligatorio come per ogni deliverable. Basi tipiche: GDPR per le privacy policy e i DPA (art. 28: contenuti minimi elencati), cod. cons. per i B2C, D.Lgs. 231/2002 per i termini di pagamento B2B, L. 247/2012 e CDF per gli accordi con i clienti dello studio.

## 4. Massimario di studio (F2-bis)

Mitigazione del limite strutturale «niente banca dati proprietaria»: la skill costruisce e mantiene, PER LE MATERIE RICORRENTI dello studio, una raccolta locale di massime VERIFICATE.

Struttura: `massimario/<materia>.md`, una voce per pronuncia:

```
### Cass. civ., Sez. ..., sent./ord. GG/MM/AAAA, n. NNNN  [stato: 🟢 verificata il AAAA-MM-GG su <fonte>]
Massima: «...» (estratto testuale o sintesi fedele, con distinzione dichiarata)
Principio utile per: <questione tipo>
Usata nei fascicoli: <riferimenti>
```

Regole NON derogabili: nel massimario entrano SOLO pronunce passate dal protocollo rif. 01 con esito 🟢 (verde da consultazione live) — il massimario è un acceleratore di riuso, MAI una fonte primaria: a ogni riuso si dichiara la data dell'ultima verifica e, se più vecchia di 12 mesi su questione viva, si riverifica l'attualità dell'orientamento; vietato citare «dal massimario» senza lo stato; le voci smentite da pronunce successive si marcano SUPERATA, non si cancellano (memoria dell'evoluzione). Vincolo architetturale (panel T1): in contesto si carica SOLO il file della materia rilevante, mai l'intero massimario; ogni file resta sotto ~30 KB (oltre, si sdoppia per sotto-materia).

## 4-bis. Playbook delle clausole (per gli uffici interni, rif. 17)

Distinto dal massimario (che raccoglie SOLO pronunce verificate): `playbook/<tipo-contratto>.md`, una voce per clausola — posizione standard dell'ente, fallback negoziale ammesso, red line non negoziabile, motivazione giuridica (con fonti secondo rif. 01 se normative), casi d'uso. Il rif. 20 §3 fornisce il playbook di partenza pre-popolato per fornitura, servizi/SLA, appalto privato e licenza software e la modalità «redline» (clausola → rilievo → testo proposto → impatto): l'ufficio lo sovrascrive con le proprie posizioni; il compliance check (rif. 15 §3) lo usa come secondo metro accanto alla norma. Stesse regole architetturali del massimario: in contesto solo il file del tipo contrattuale rilevante.

## 5. Rassegna periodica delle fonti (F9, opt-in)

Su richiesta espressa, la skill propone la creazione di un task pianificato dell'ambiente (es. settimanale) che produce la **rassegna fonti dello studio**: novità in GU per le materie seguite, delibere ANAC, provvedimenti del Garante, comunicati MEF rilevanti (tassi!), con DCF compatto. Regole: la rassegna è un report informativo, non un parere; ogni voce porta il link alla fonte ufficiale; i dati a scadenza del rif. 10 §3 vengono ricontrollati a ogni rassegna e gli scostamenti SEGNALATI (è il meccanismo che mantiene fresca la skill stessa). La skill non crea il task senza conferma esplicita dell'utente.

## 7. Compensi: preventivo e nota spese (funzione F, studio legale)

**Preventivo** (art. 13, co. 5, L. 31 dicembre 2012, n. 247, come modificato dalla L. 124/2017; art. 27 CDF): obbligatorio in forma scritta a ogni incarico; distingue oneri ipotizzabili, spese (anche forfettarie) e compenso, indica il livello di complessità e gli scenari (stragiudiziale, giudizio, impugnazione) con i parametri del D.M. 10 marzo 2014, n. 55 e s.m.i. (da ultimo D.M. 13 agosto 2022, n. 147 [VERIFICA aggiornamenti]) per scaglione di valore e fase. **Nota spese** (art. 75 disp. att. c.p.c.): per fasi — studio, introduttiva, istruttoria/trattazione, decisionale — con valori medi, aumenti e riduzioni motivati, spese generali al 15%, CPA e IVA, esborsi documentati; si allega alla comparsa conclusionale o si deposita prima della decisione; i parametri si riscontrano sul testo vigente con LexItalia prima di ogni calcolo (dato a scadenza, rif. 10 §3). Lato impresa (convenzioni con i legali esterni, equo compenso L. 49/2023): rif. 20 §1. Modello: rif. 09a §27.

## 8. Telemetria leggera

Quando l'ambiente lo consente, il DCF e il verbale del tribunale simulato registrano in coda una riga di telemetria: round eseguiti, ricerche per strumento (riuscite/fallite), stima qualitativa dello sforzo (basso/medio/alto). Serve alla valutazione CAT4 dei cicli di qualità e alla manutenzione della skill; non è mai un dato del cliente.
