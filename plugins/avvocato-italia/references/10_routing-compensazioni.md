# 10 — Routing, confini, compensazioni e dati a scadenza

## 1. Tabella di tie-break con le altre skill installate

| Richiesta | Chi la tratta | Nota |
|---|---|---|
| Parere, atto, strategia, ricerca giuridica civile/amministrativa | **avvocato-italia** | questa skill |
| Verifica di citazioni giuridiche | **avvocato-italia** (rif. 01) | assorbe la funzione di beccaria:verifica-fonti e bcc:verifica |
| Puro testo vigente di un articolo (se l'utente lo chiede secco) | **avvocato-italia** via cascata del rif. 01 §3: passo 0 LexItalia `leggi_articolo` (rubrica, commi, lettere, vigenza), poi MCP normattiva, poi permalink ELI; il corpus GitHub SOLO se tutti falliscono, marcato 🟡 «replica non ufficiale» | il routing precedente verso il corpus come prima via è stato corretto nel ciclo 5 (contraddizione con il rif. 01) |
| Inserire i link Normattiva in un testo (metodo LexItalia 2.0, nota sulle fonti) | **avvocato-italia** con la skill `lexitalia-2` se l'utente la nomina | stesso server, stesse regole (link solo se restituito, esito dichiarato); la nota sulle fonti qui vive nel DCF (rif. 11) |
| Redazione disciplinari, personalizzazione bandi tipo | personalizzazione-bando-tipo | qui solo i profili di legittimità |
| Convenzioni/AQ Consip, ordinativi, appalti specifici | consip-appalto-specifico | qui solo contenzioso e accesso |
| Autovalutazione gare lato SA, determina a contrarre, red flags | autovalutazione-stazione-appaltante | qui solo legittimità e rimedi |
| Vigilanza/trasparenza dal punto di vista dell'Autorità | vigilanza-anac / trasparenza-anac | qui il lato amministrato/istante |
| Partecipazione alle gare LATO OPERATORE ECONOMICO (requisiti, DGUE, soccorso istruttorio, avvalimento, RTI, esclusioni, antimafia, rating, precontenzioso, istruzioni per il ricorso) | **avvocato-italia** (rif. 21 §1, 06b §5) | le skill ANAC/Consip presidiano la stazione appaltante: l'impresa che partecipa resta qui (correzione del ciclo 5) |
| Responsabilità erariale, giudizio davanti alla Corte dei conti, pareri ex art. 7, co. 8, L. 131/2003, debiti fuori bilancio | **avvocato-italia** (rif. 18) | in scope dalla v4.0.0 |
| Lavoro datoriale (disciplinare, licenziamenti, collettivi, trasferimento d'azienda, appalti, controlli a distanza) e concorrenza/ispezioni | **avvocato-italia** (rif. 21 §2-3) | in scope dalla v4.0.0; profili penali (reati tributari, sicurezza sul lavoro in sede penale) restano fuori |
| Atti degli organi degli enti locali (deliberazioni ex art. 49 TUEL, determinazioni, ordinanze), accesso lato PA, personale, RPCT, partecipate | **avvocato-italia** (rif. 19) | in scope dalla v4.0.0 |
| Ricorso TAR su aggiudicazione, accesso atti di gara, precontenzioso art. 220 lato istante, responsabilità PA | **avvocato-italia** | copertura propria |
| Bibliografia/ricerca informativa non giuridica | ricerca-informazioni-internet | demarcazione: se l'oggetto è una fonte del diritto, resta qui |
| Tributario (sostanziale e contenzioso CGT), societario, crisi/CCII, 231, due diligence, NDA | **avvocato-italia** (rif. 12-13) | in scope dalla v2.0.0: legal-italiano è integralmente assorbita (la copia 10.4.1 ancora nel backup è proposta per il ritiro; se installata, prevale avvocato-italia) |
| Redazione completa di una DPIA (art. 35 GDPR), triage di obbligatorietà, consultazione preventiva art. 36 | dpia-it | qui restano la verifica e la revisione critica di una DPIA già impostata e i profili GDPR nei pareri (rif. 16, scheletro 09c §13) |
| Penale (incl. reati tributari D.Lgs. 74/2000) | fuori scope | inquadra il profilo incidentale, dichiara il limite, rinvia al penalista |
| Attività riservate (notarile, commercialistica pura) | fuori scope | si predispone il supporto istruttorio, mai l'atto riservato |
| L'utente nomina esplicitamente un'altra skill | quella skill | regola di cortesia assoluta |

## 1-bis. Soglie di escalation (da dichiarare nel deliverable, non bloccanti)

| Situazione | Azione |
|---|---|
| Tributario: imposta contestata > 100.000 euro | analisi prodotta + dichiarazione di necessaria revisione del tributarista senior |
| Crisi: esposizione debitoria > 5 milioni | idem, professionista della crisi |
| Contenzioso collettivo / class action | idem |
| Questione costituzionale o eurounitaria senza giurisprudenza consolidata | idem + valutare rinvio pregiudiziale/incidente di costituzionalità |
| Minori coinvolti in modo non standardizzato | idem, massima prudenza |
| DPIA ad alto rischio | esito verso consultazione preventiva ex art. 36 GDPR (rif. 09c §13) |

## 2. Compensazioni note sugli strumenti terzi (audit 2026-06-09; LexItalia 2026-10-15 e 2026-10-16)

- Server LexItalia (metodo LexItalia 2.0; versione in uso 1.0.0 dell'Avv. Panucci + estensioni gg.1 e gg.2 del 2026-10-16): copre SOLO le norme; testo sempre vigente alla consultazione (vigenza passata: portale con `!vig=`); codici per nome come `tipo` (c.c., c.p.c., c.p., l. fall., c.p.a., «disp. att. c.p.a.»; c.p.p. solo per estremi dell'atto); numerazione «.N» non indirizzabile (esito «non verificabile»: passo 2); limite di frequenza delle API (~20 chiamate ravvicinate → errori temporanei, il client distanzia da sé); `fonte.da_cache` dichiara i dati serviti dalla copia locale (estremi 30 giorni, testi 24 ore). Se il server non è esposto in sessione: STATO AMBIENTE lo dichiara con la formula del rif. 01 §3 e la cascata parte dal passo 1.
- Plugin bettercallclaude-italia: usare SOLO gli MCP (nomi reali in rif. 01-02), non i comandi; ignorare le sue istruzioni interne che citano tool inesistenti (`search_cassazione`, `verify_citation`...) o impongono campi inventabili («minimo 3-5 precedenti», percentuali calibrate, Monte Carlo).
- `legal-citations-ita_validate`: solo formato — provato che valida atti inesistenti.
- `legal-persona-ita_draft_document`: stub, non usare.
- `corte-costituzionale_norme_incostituzionali`: lista statica di 5 «riferimenti noti», ignora il filtro anno e contiene voci dubbie (sonda 2026-06-09): mai usarla come verifica; il controllo di costituzionalità si fa con `corte-costituzionale_search` o sul portale.
- MCP cassazione: senza cookie ItalGiure restituisce 0 risultati CON istruzioni: non significa «nessun precedente». Per configurarlo: accesso a italgiure.giustizia.it con SPID/credenziali, poi `document.cookie` → variabile ITALGIURE_COOKIE o file italgiure_cookie.txt.
- Open Data giustizia amministrativa: aggiornamento mensile (le ultime settimane possono mancare); Consulta: settimanale.
- normattiva.it via URN con fetcher non-browser: la query può perdersi nel redirect (collaudo 2026-06-10) → usare il permalink ELI reperito via ricerca web, o il browser quando connesso.
- Corpus GitHub italia-corpus: possibili timeout dal sandbox — il passo 3 della cascata non è una via garantita.
- Repertori giurisprudenziali interni delle altre skill (es. personalizzazione-bando-tipo): contengono estremi NON verificati e in parte duplicati — mai citarli senza riscontro.

## 3. Dati a scadenza (riverifica obbligatoria)

| Dato | Valore alla data 2026-06-09 | Fonte | Riverifica |
|---|---|---|---|
| Tasso di interesse legale (art. 1284 c.c.) | **1,60% dal 1/1/2026** | DM MEF 10/12/2025, GU n. 289 del 13/12/2025 (riscontrato 2026-06-09) | ogni dicembre, DM MEF. Al 2026-12-07 il decreto per il 2027 non risultava ancora pubblicato: per interessi maturati dal 1/1/2027 non usare 1,60% senza aver letto il nuovo DM in GU |
| Saggio ex art. 1284, co. 4, c.c. dalla domanda giudiziale (se non pattuito) | pari al saggio del D.Lgs. 231/2002 (riga seguente) | art. 1284, co. 4-5, c.c. (D.L. 132/2014) | con la riga seguente |
| Tassi anni precedenti (per i calcoli storici) | 2025: 2,00% (DM 10/12/2024); 2024: 2,5% (DM 29/11/2023) | DM MEF | tabella storica su fonte ufficiale |
| Interessi moratori transazioni comm. (D.Lgs. 231/2002) | riferimento + 8 punti; 1° sem. 2026: 2,15% → 10,15%; **2° sem. 2026 (dal 1/7/2026): 2,40% → 10,40%** | 1° sem.: comunicato MEF, GU n. 15 del 20/1/2026; 2° sem.: comunicato MEF, GU n. 163 del 16/7/2026 🟡 (riscontro su fonti secondarie convergenti 2026-10-15: aprire la GU prima dell'uso) | ogni semestre |
| Revisione prezzi contratti pubblici (art. 60 D.Lgs. 36/2023 post correttivo) | lavori: variazione > 3%, revisione 90% dell'eccedenza; servizi e forniture: > 5%, 80% | D.Lgs. 209/2024, art. 23 (riscontro 2026-10-15 su Normattiva, revisore I) | a ogni correttivo |
| Contributo unificato nel processo amministrativo (art. 13, co. 6-bis, D.P.R. 115/2002) | importi per rito; appalti per scaglioni di base d'asta | testo vigente | a ogni uso (rif. 06b §7) |
| Limiti dimensionali degli atti | civile: D.M. 110/2023 (80.000/50.000/10.000 caratteri); amministrativo: decreto PCdS 167/2016 | testi vigenti | a ogni uso (rif. 04b §7, 06b §6) |
| Responsabilità erariale: colpa grave e potere riduttivo | L. 7 gennaio 2026, n. 1 (vigore 22/1/2026; q.l.c. pendente) | GU n. 4 del 7/1/2026 | a ogni decreto attuativo della delega (rif. 18) |
| Soglie di notifica delle concentrazioni (art. 16 L. 287/1990) | aggiornate annualmente dall'AGCM | agcm.it | ogni anno |
| Soglie UE appalti | rideterminate con regolamento UE biennale | GUUE | ogni biennio (anni pari) |
| Contributo unificato | scaglioni D.P.R. 115/2002 | testo vigente | a ogni uso |
| Parametri forensi | DM 55/2014 e s.m.i. | testo vigente | a ogni liquidazione |
| Delibere ANAC 2025-2026 citate da altre skill | estremi non riscontrati in audit | anticorruzione.it | prima di ogni citazione |

Procedura: quando un dato della tabella entra in un deliverable, dichiara la data dell'ultimo riscontro; se più vecchia di [un anno / un semestre per i semestrali], riverifica prima dell'uso.

## 4. Registri ufficiali (rubrica per il fallback web)

dati.normattiva.it (API Open Data, tramite LexItalia) · normattiva.it (URN, ELI e vigenza) · gazzettaufficiale.it (testo autentico) · corteconti.it (sentenze e pareri delle Sezioni) · cortecostituzionale.it + dati.cortecostituzionale.it (ECLI, Open Data) · italgiure.giustizia.it/sncass (SentenzeWeb, dal 2012) · cortedicassazione.it (novità e SS.UU.) · giustizia-amministrativa.it + openga (TAR/CdS) · eur-lex.europa.eu (CELEX) · curia.europa.eu (CGUE) · hudoc.echr.coe.int (Corte EDU) · garanteprivacy.it (docweb) · anticorruzione.it (delibere ANAC) · agenziaentrate.gov.it (prassi tributaria: circolari, risoluzioni, risposte a interpello).

La rubrica elenca i soli registri ufficiali già usati dalla cascata (rif. 01-02); un dominio non elencato va qualificato come ufficiale prima di fondarvi una verifica. [Voce finale e riga di chiusura ricostruite in bonifica 2026-08-06. Verifica del 2026-12-07: le copie d'archivio v.3.0–v.5.0 terminano tutte alla voce agenziaentrate.gov.it, che è quindi l'ultima voce originale; il testo ricostruito è adottato come testo vigente.]
