# 02 — Pipeline di ricerca giuridica e dottrinale

## 1. Piano di ricerca (sempre, anche breve)

Prima di interrogare qualunque strumento, dichiara in 3-6 righe: (1) questione giuridica in termini tecnici; (2) fonti bersaglio (norme, giurisprudenza di legittimità/amministrativa/costituzionale, prassi, dottrina); (3) finestra temporale rilevante (attenzione al diritto intertemporale); (4) strumenti che userai nell'ordine della cascata (rif. 01 §3); (5) criterio di sufficienza (quando la ricerca è completa); (6) PRIORITÀ DI SPESA del budget di ricerca: le verifiche disponibili in sessione si spendono PRIMA sulle fonti che CONDIZIONANO IL DEPOSITO o l'esito (norme portanti dell'atto, termini, condizioni di procedibilità, regimi intertemporali) e solo dopo sul contorno — lasciare aperta una condizione di deposito scioglibile in sessione è errore di quality gate. Per ricerche estese aggiungi: parole chiave e sinonimi tecnici (es. «revisione prezzi» / «riequilibrio» / «sopravvenienze»), giurisdizioni.

## 2. Tracciato di trasparenza

Per ogni interrogazione emetti due righe:

```
[N] STRUMENTO → query/URL
[N] ESITO → cosa trovato/non trovato, 1 riga
```

Oltre 10 interrogazioni: raggruppa per blocchi tematici con conteggio. A fine ricerca, RIEPILOGO in tabella: fonte | estremi | stato 🟢/🟡/🔴 | pertinenza | dove usata. Il riepilogo non è sopprimibile; gli errori di percorso restano nel tracciato (non si riscrivono).

## 3. Strategie per tipo di fonte

**Norme statali.** Passo 0: LexItalia `risolvi_norma` per esistenza, vigenza e link di OGNI articolo citato e `leggi_articolo` per il testo quando serve la pertinenza o la citazione testuale (rif. 01 §3, tabella esiti → semafori); `cerca_atti` quando mancano gli estremi (es. «codice dei contratti pubblici»). Passo 1: MCP `normattiva_search_advanced` con denominazioneAtto+anno+numero quando hai gli estremi; `normattiva_search` per parole chiave. Passo 2: testo dell'articolo via URN o permalink ELI su normattiva.it con `!vig=` per la vigenza a una data passata (LexItalia legge solo il vigente). Multivigenza: per i casi a cavallo di riforme richiama la versione applicabile ratione temporis (es. contratti pubblici: D.Lgs. 163/2006 → D.Lgs. 50/2016 → D.Lgs. 36/2023 secondo la data di avvio della procedura; processo civile: regime ante/post Cartabia secondo la pendenza al 28/2/2023).

**Corte costituzionale.** MCP `corte-costituzionale_search` per numero/anno o parola chiave. Il controllo che una norma portante NON sia stata colpita da declaratoria è OBBLIGATORIO per le norme centrali di una tesi e si esegue con `corte-costituzionale_search` usando la norma come parola chiave (e con il portale, sezione pronunce): MAI con `_norme_incostituzionali`, che restituisce una lista statica inattendibile (rif. 01 §3, rif. 10 §2). Le note di aggiornamento restituite da `leggi_articolo` di LexItalia segnalano le declaratorie recepite nel testo consolidato. Le sentenze interpretative e additive si citano col tipo.

**Cassazione.** Senza cookie ItalGiure l'MCP non restituisce massime: usa SentenzeWeb (italgiure.giustizia.it/sncass/, testi dal 2012, gratuito), la ricerca `site:cortedicassazione.it`, e gli URL di fallback che l'MCP stesso restituisce. Per ogni precedente di legittimità che fondi una tesi: verifica di pertinenza sul testo o sulla massima recuperata (rif. 01 C5.2); distingui sentenza/ordinanza, sezione semplice/Sezioni Unite, e qualifica l'orientamento: «giurisprudenza costante» (continuità ripetuta), «orientamento prevalente» (con dissenso minoritario), «contrasto aperto» (segnala entrambe le linee), «precedente isolato/innovativo».

**Corte dei conti.** Nessun MCP: banca dati delle sentenze su corteconti.it (passo 2) e, per i pareri delle Sezioni regionali di controllo, la sezione «attività consultiva» del portale; rif. 18.

**Giustizia amministrativa.** MCP `giustizia-amministrativa_search` (organo, parole chiave, date; dati Open Data aggiornati mensilmente — le ultimissime settimane possono mancare: integra con `site:giustizia-amministrativa.it`). L'Adunanza Plenaria vincola le sezioni (art. 99 c.p.a.): cercala sempre sulle questioni di massima.

**Diritto UE.** MCP `eur-lex-ita_search`/`_get_atto_celex`; integra il titolo mancante via eur-lex.europa.eu. Per la giurisprudenza CGUE: curia.europa.eu e InfoCuria, numero di causa C-NNN/AA. Verifica sempre il recepimento nazionale degli atti non direttamente applicabili.

**Prassi.** Garante privacy (docweb), ANAC (delibere — estremi 2025-2026 sempre da riscontrare su anticorruzione.it prima della citazione), Agenzia delle Entrate (circolari/risoluzioni), Banca d'Italia/CONSOB/IVASS per i profili finanziari. La prassi non è fonte del diritto: qualificala come tale.

**Dottrina.** Rif. 01 §6. Canali utili ad accesso aperto: riviste universitarie open access, archivi istituzionali (IRIS), giustiziacivile.com, federalismi.it, giustizia-amministrativa.it (studi), judicium.it, rivista.eurojus.it. Cita con riferimento puntuale o marca.

## 4. Memorandum di ricerca (output della Fase 2)

Struttura obbligatoria:

1. **Questione** (come inquadrata in Fase 1, eventualmente raffinata).
2. **Quadro normativo**: norme portanti con blocco SORGENTE (rif. 01 §4) e sei profili di applicabilità. Ogni fonte si presenta su TRE LIVELLI: (i) sintesi operativa di 1-2 righe, (ii) estratto del testo rilevante, (iii) riferimento/URL alla fonte per la consultazione integrale — il lettore sceglie la profondità.
3. **Giurisprudenza**: per ciascuna pronuncia — estremi, stato 🟢/🟡/🔴, massima/estratto, pertinenza dichiarata («sostiene la tesi X perché...»), peso (SU/Plenaria > sezione > merito; costante > prevalente > isolato).
4. **Prassi e dottrina** con qualificazione.
5. **Lacune dichiarate**: cosa NON è stato trovato o verificato e con quali conseguenze sulla solidità delle tesi.
6. **Tracciato** (o suo riepilogo compattato).

Il memorandum è l'unico serbatoio citazionale delle fasi 3-5 (regola di integrità di filiera).

## 5. Compensazioni note sugli strumenti (verificate il 2026-06-09; LexItalia il 2026-10-15)

- LexItalia: testo sempre vigente alla consultazione; codici per nome (c.c., c.p.c., c.p., c.p.a. e «disp. att. c.p.a.» dalla gg.2); numerazione «.N» non indirizzabile (esito «non verificabile»); limite di frequenza delle API (~20 chiamate ravvicinate): non lanciare raffiche; se il server manca, dichiararlo e procedere dal passo 1.
- `legal-citations-ita_validate` = solo regex di formato: mai come prova di esistenza.
- `eur-lex-ita_get_atto_celex` può restituire «titolo non disponibile»: completa da web.
- I dataset Open Data della giustizia amministrativa sono aggiornati mensilmente; quelli della Consulta settimanalmente: per il «freschissimo» integra sempre con la ricerca sito ufficiale.
- MCP cassazione senza cookie: 0 risultati con istruzioni — non interpretarlo come «nessun precedente esiste».
- Se NESSUNO strumento è disponibile (offline totale): la ricerca si dichiara non eseguibile; puoi offrire solo un inquadramento `[conoscenza interna — da verificare]` con l'elenco esplicito delle verifiche da fare appena possibile. Mai simulare una ricerca.
