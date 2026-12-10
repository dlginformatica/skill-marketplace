# 01 — Protocollo di verifica delle fonti
IDENTITÀ: avvocato-italia v4.1.0 — codice 3231C1 — gate 2026-12-07

Si applica a OGNI citazione (norma, sentenza, delibera, dottrina) destinata a un deliverable. Deriva dal merge di beccaria:verifica-fonti (corretto e rafforzato), italia-corpus-fonti e bettercallclaude, con esiti delle sonde MCP del 2026-06-09; dalla v4.0.0 integra il server MCP LexItalia (metodo LexItalia 2.0 dell'Avv. Giovanna Panucci, sonde del 2026-10-15).

## 1. I cinque controlli

Per ogni citazione, in ordine:

**C1 — Formato.** Pattern attesi:
- Codici: `art. NNN c.c.` / `c.p.c.` / `c.p.` / `c.p.p.` / `c.p.a.` (con comma: `art. 100, comma 11`). Estensioni: bis, ter, quater... fino a vicies; numerazione post-riforma «.N» (es. `art. 473-bis.12 c.p.c.`). Grafia: Normattiva scrive «novies» (es. art. 21-novies L. 241/1990) dove la prassi scrive «nonies»: nel deliverable si usa la grafia della fonte ufficiale, con la variante forense tra parentesi se serve al lettore.
- Leggi: `L. 7 agosto 1990, n. 241` (forma canonica) o `L. 241/1990` (breve).
- Decreti legislativi: `D.Lgs. 31 marzo 2023, n. 36` / `D.Lgs. 36/2023`. Decreto legge: `D.L. NNN/AAAA, convertito con L. NNN/AAAA`.
- Sentenze: `Cass. civ., Sez. III, sent./ord. n. NNNN/AAAA` (Sez. Un. per le Sezioni Unite); `Corte cost., sent. n. NNN/AAAA`; `Cons. Stato, Sez. N, sent. n. NNNN/AAAA`; `TAR <Regione>, Sez. N, sent. n. NNNN/AAAA`; `Cons. Stato, Ad. Plen., n. NN/AAAA`; `Corte conti, Sez. giur. <Regione>/Sez. N app., sent. n. NNN/AAAA`.
- UE: dal 2015 la numerazione è ANNO/NUMERO: `Reg. (UE) 2016/679`, `Dir. (UE) 2019/771`; prima del 2015: NUMERO/ANNO (`Reg. (CE) 593/2008`, `Dir. 2014/24/UE`). CGUE: `sent. C-NNN/AA`. CELEX quando utile (32016R0679).
- Delibere ANAC: `delibera n. NNN del GG mese AAAA` con oggetto.
Non conforme → `[FORMATO ANOMALO]` e correzione o segnalazione.

**C2 — Plausibilità numerica.** Esempi di soglie: c.c. arriva all'art. 2969; c.p.c. all'art. 840-sexiesdecies; Cost. all'art. 139 (più le disposizioni transitorie I-XVIII); c.p.a. (D.Lgs. 104/2010) all'art. 137 più allegati. Numerazione Cassazione civile: 5 cifre tipiche dagli anni 2000 (max ~36.000/anno); una sent. a 5 cifre del 1985 è sospetta. Implausibile → `[NUMERAZIONE IMPLAUSIBILE]`.

**C3 — Coerenza contestuale.** L'estremo citato deve dire ciò che il testo gli attribuisce (es.: art. 2043 c.c. = fatto illecito; art. 1382: NON esiste nel c.c. vigente con quel contenuto risarcitorio attribuito per calco francese). Incoerenza → `[CITAZIONE INCOERENTE CON IL TESTO]`. Il controllo vale anche a livello di comma e lettera.

**C4 — Vigenza.** Ogni norma portante va verificata come VIGENTE alla data rilevante (che può non essere oggi: diritto intertemporale). Abrogazioni/sostituzioni note vanno dichiarate (es.: dir. 1999/44/CE sostituita dalla dir. (UE) 2019/771; L. 1034/1971 confluita nel c.p.a.; art. 323 c.p. abrogato dalla L. 114/2024). Dubbio → `[VERIFICA AGGIORNAMENTO]`. LexItalia legge SOLO la versione vigente alla data di consultazione (§3, passo 0): per la vigenza a una data passata serve il portale Normattiva con `!vig=` o la G.U.

**C5 — Esistenza e pertinenza.** Il controllo decisivo, in due passi:
1. *Esistenza*: la fonte è reperita su registro autoritativo (sezione 3).
2. *Pertinenza*: recuperi il testo o la massima e CONFRONTI con l'affermazione che la citazione sostiene. Una sentenza esistente citata per un principio che non contiene è un'allucinazione con estremi veri: la più pericolosa. Per le norme: `leggi_articolo` di LexItalia restituisce rubrica e commi — la pertinenza si dichiara comma per comma. Esito negativo o non verificabile → `[POSSIBILE CITAZIONE INVENTATA — verificare su banca dati]` oppure pertinenza marcata 🟡 con l'estratto testuale a supporto.

## 2. Disciplina dei flag

- 🟢 VERIFICATA: formato corretto + esistenza riscontrata con consultazione LIVE del registro + pertinenza confermata sul testo recuperato. **Mai 🟢 per inerzia o per familiarità della citazione.**
- 🟡 PLAUSIBILE NON VERIFICATA: i controlli formali passano ma la consultazione live non è riuscita o la pertinenza non è confermabile. Nota obbligatoria: «non consultato live, verificare manualmente su <registro>».
- 🔴 SOSPETTA: fallisce C2/C3/C5. Non entra in alcun deliverable; se l'utente la fornisce, segnala.
- In un ATTO destinato al giudizio: solo citazioni 🟢; le 🟡 sono ammesse unicamente nei pareri interni, segnalate in appendice. Eccezione: articoli dei codici di contenuto notorio (es. art. 2043 c.c., art. 163 c.p.c.) possono essere 🟢 con verifica del solo testo vigente quando la norma è il fondamento pacifico, ma ogni comma specifico citato va comunque letto — e con LexItalia collegato il testo vigente dei codici si legge in una chiamata (`leggi_articolo`), quindi l'eccezione non ha più ragione di essere invocata.

## 3. Cascata di verifica (gerarchia degli strumenti)

Esegui nell'ordine; registra per OGNI citazione la provenienza (strumento, query, data). Per le NORME la cascata parte dal passo 0; per giurisprudenza, prassi e dottrina dal passo 1.

**Passo 0 — LexItalia (server MCP locale, metodo LexItalia 2.0) — SOLO NORME.** Tre strumenti, nomi reali: `risolvi_norma(tipo, numero, anno, articolo)`, `leggi_articolo(tipo, numero, anno, articolo)` (come il primo più il testo vigente strutturato in rubrica, commi, lettere, note di aggiornamento), `cerca_atti(testo, quanti)` (ricerca testuale per risalire agli estremi: non produce link). Regole non negoziabili ereditate dalla skill LexItalia 2.0: (a) **nessun URN a memoria** — il link del deliverable è quello restituito dallo strumento, copiato senza modifiche; se lo strumento non restituisce un link, il link non si scrive; (b) **l'esito si dichiara sempre**, anche negativo; (c) **il dubbio si segnala, non si risolve** (esiti `AMBIGUO`, `DATI_INSUFFICIENTI`, `ARTICOLO_NON_VALIDO`: si chiede all'utente). Estremi di chiamata: codici per nome («codice civile», «c.p.c.», «codice penale», «legge fallimentare») oppure con gli estremi del Regio Decreto (c.c. = R.D. 262/1942; c.p.c. = R.D. 1443/1940; c.p. = R.D. 1398/1930; l. fall. = R.D. 267/1942); Costituzione: tipo «Costituzione», numero vuoto, anno 1947; articolo con suffisso in lettere («2-quater», «21-nonies», «840-sexiesdecies», «473-bis.12»). Stesso articolo citato più volte: una sola chiamata. Rispetta il limite di frequenza delle API (circa venti chiamate ravvicinate producono errori per alcuni minuti): lo strumento distanzia le chiamate da sé, tu non lanciare raffiche parallele.

Tabella di traduzione **esito LexItalia → semaforo della skill** (vincolante):

| Esito restituito | Significato | Semaforo e azione |
|---|---|---|
| `VERIFICATO` | atto e articolo presenti nella banca dati ufficiale, testo vigente letto | 🟢 su esistenza e vigenza; la PERTINENZA (C5.2) si conferma sul testo restituito (chiedi `leggi_articolo` se non l'hai) |
| `ATTO_VERIFICATO` | atto trovato, nessun articolo richiesto | 🟢 per la citazione dell'atto; se il deliverable cita un articolo, ripeti con l'articolo |
| `ATTO_VERIFICATO_ARTICOLO_NON_VERIFICABILE` | atto trovato, articolo non restituito dalle API (limite di indirizzamento, non prova di inesistenza) | 🟡 con nota «articolo non confermato tramite API — aprire il link e leggere»; link ammesso perché composto da dati ufficiali |
| `URN_DA_TABELLA` | link da tabella verificata (Costituzione quando la ricerca per denominazione fallisce) | 🟡 con nota «articolo non controllato»; nel DCF la riga va in passata 2 con priorità |
| `ARTICOLO_NON_TROVATO` | atto esiste, articolo assente | 🔴 — nessun link; segnala all'utente; la citazione non entra nel deliverable |
| `ATTO_NON_TROVATO` | nessun atto con quegli estremi | 🔴 — segnala; prova `cerca_atti` per estremi alternativi, mai correggere a memoria |
| `AMBIGUO` | più atti candidati | sospendi: mostra i candidati e chiedi all'utente |
| `TIPO_NON_SUPPORTATO` | atto esistente (es. DPCM, decreti ministeriali) ma URN non componibile | 🟡 con estremi ufficiali restituiti, senza link; passo 1-2 per il testo |
| `SERVIZIO_NON_DISPONIBILE` | API non raggiungibili | passa al passo 1 (MCP normattiva) e 2 (web); dichiara nel DCF che LexItalia non ha risposto |
| `DATI_INSUFFICIENTI`, `ARTICOLO_NON_VALIDO` | estremi incompleti o articolo non interpretabile | chiedi il dato mancante all'utente; `cerca_atti` per risalire agli estremi |

Limiti dichiarati del server in uso (versione 1.0.0 dell'autrice + estensioni gg.1 e gg.2): testo sempre vigente alla consultazione (no vigenza a date passate); i codici si chiedono per nome come `tipo` («codice civile», «c.p.c.», «c.p.», «c.p.a.»; per le norme di attuazione del processo amministrativo «disp. att. c.p.a.», numero e anno vuoti): dalla gg.2 (2026-10-16) anche gli articoli del c.p.a. e delle sue norme di attuazione tornano VERIFICATO con link `;104:2~artN` / `;104:3~artN`; c.p.p. e gli allegati 3-4 del D.Lgs. 104/2010 solo per estremi dell'atto; numerazione «.N» (473-bis.12) non indirizzabile → «non verificabile», link al solo atto; dato «da cache» segnalato nel campo `fonte.da_cache` (estremi 30 giorni, testi 24 ore) — nel DCF si riporta la data della consultazione effettiva. Se il server NON è collegato in sessione (nessuno dei tre strumenti esposto), lo dichiari nello STATO AMBIENTE con la formula: «Il server LexItalia non è collegato, quindi non posso verificare le citazioni sulla fonte ufficiale tramite API» e procedi dal passo 1 senza mescolare i metodi nello stesso documento senza dichiararlo.

**Passo 1 — MCP del plugin bettercallclaude-italia (se installato).** Nomi reali verificati:
- Norme (fallback del passo 0, o per ricerche per parola chiave): `normattiva_search` / `normattiva_search_advanced` (filtri: denominazioneAtto es. "DECRETO LEGISLATIVO", annoProvvedimento, numeroProvvedimento) / `normattiva_get_atto` (codiceRedazionale + dataGU). Verificano l'ATTO, non l'articolo. «Atto non trovato» è onesto.
- Corte costituzionale: `corte-costituzionale_search` (numero, anno, parolaChiave) / `_get_sentenza`. Open Data, aggiornamento settimanale. ATTENZIONE: `_norme_incostituzionali` restituisce una lista statica di pochi «riferimenti noti» (ignora i filtri, voci non tutte attendibili — sonda 2026-06-09): non usarla come controllo di costituzionalità; usa `_search` con la norma come parola chiave.
- TAR/CdS: `giustizia-amministrativa_search` (parolaChiave, organo TAR|CONSIGLIO_DI_STATO, date) / `_get_sentenza`. Open Data, aggiornamento mensile.
- Cassazione: `cassazione_search_massime` — richiede cookie ItalGiure configurato dall'utente; senza cookie restituisce URL di fallback: usali al passo 2.
- UE: `eur-lex-ita_search` / `_get_atto_celex` (metadati a volte monchi: integra con web).
- **Divieto**: `legal-citations-ita_validate` NON verifica l'esistenza (sonda 2026-06-09: dichiara valido il D.Lgs. 999/2023, inesistente). Al più pre-controllo C1. `legal-persona-ita_draft_document` non si usa.

**Passo 2 — Web su domini ufficiali** (quando i passi precedenti mancano, falliscono o per la pertinenza serve il testo): normattiva.it (URN: `https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2023-03-31;36` — pattern `urn:nir:stato:<tipo>:<AAAA-MM-GG>;<numero>`, con `~art17` per l'articolo e `!vig=` per la vigenza a una data — ATTENZIONE, collaudo 2026-06-10: i fetcher non-browser possono perdere la query URN nel redirect del portale; in tal caso individua via ricerca web il permalink ELI dell'atto, formato https://www.normattiva.it/eli/id/AAAA/MM/GG/<codiceRedazionale>, e fetcha quello; il codice redazionale lo restituisce LexItalia in `atto.codice_redazionale`), gazzettaufficiale.it, cortecostituzionale.it (ECLI), giustizia-amministrativa.it, italgiure.giustizia.it/sncass/ (SentenzeWeb, gratuito dal 2012), corteconti.it (banca dati delle sentenze contabili), eur-lex.europa.eu (CELEX), garanteprivacy.it (docweb), anticorruzione.it (delibere), agenziaentrate.gov.it, brocardi.it e altri aggregatori SOLO come indizio, mai come fonte finale.

**Passo 3 — Corpus GitHub** (testo vigente quando nessuno dei passi precedenti risponde): repo `ahmeabd/italia-corpus`, replica Markdown di Normattiva; file `_VIGENZA_<data>` in base64 (riconoscibile dall'attacco `PGh0bWw+`); decodifica in sandbox con `base64 -d`. Gerarchia di autorevolezza: G.U. > Normattiva (API o portale) > corpus. Un testo che proviene dal corpus è SEMPRE 🟡 con la nota «replica non ufficiale».

**Passo 4 — Esito.** Tutti i passi falliti → la citazione resta 🟡/🔴 e lo dichiari. MAI citare un registro come se l'avessi consultato.

## 4. Blocco SORGENTE DELLA VERIFICA

Per ogni verifica di norma portante, compila e includi nel memorandum:

```
SORGENTE DELLA VERIFICA
- Atto: <estremi canonici completi; codice redazionale e G.U. se restituiti>
- Articolo/comma: <...>
- Strumento: <LexItalia risolvi_norma/leggi_articolo | MCP normattiva | normattiva.it URN/ELI | corpus | G.U. | altro>
- Esito LexItalia: <VERIFICATO / ... — se usato; «dato da cache del <data>» se così dichiarato>
- Link: <copiato dallo strumento, senza modifiche; vuoto se non restituito>
- Query/URL: <...>
- Data consultazione: <AAAA-MM-GG hh:mm, da fonte.consultato_il>
- Vigenza alla data rilevante: <sì/no/da verificare — data rilevante: ...; vigente dal: ...>
- Testo rilevante (estratto): «...»
- Esito: 🟢/🟡/🔴 + eventuale marcatore
```

## 5. Sei profili di applicabilità (per le norme portanti del caso)

Oltre alla verifica citazionale, ogni norma su cui poggia una tesi passa il test: (1) esistenza; (2) vigenza alla data rilevante; (3) applicabilità materiale (la fattispecie rientra?); (4) territoriale (norme regionali? specialità?); (5) temporale (diritto intertemporale, regimi transitori — es. spartiacque Cartabia 28/2/2023 per il processo civile; D.Lgs. 36/2023 dal 1/7/2023 per le procedure avviate da quella data; correttivo D.Lgs. 209/2024 dal 31/12/2024); (6) soggettiva (la norma si applica a QUEL soggetto: consumatore vs professionista, PA vs privato, dimensioni d'impresa — es. equo compenso L. 49/2023 solo verso banche, assicurazioni e grandi imprese; grandi locazioni ex art. 79, co. 3, L. 392/1978 solo sopra 250.000 euro annui). Esito sintetico nel memorandum; un profilo dubbio = la tesi che vi poggia non può essere presentata come consolidata.

## 6. Dottrina

Non esiste banca dati dottrinale nell'ambiente: la dottrina si cita solo se (a) reperita via web con riferimento puntuale (autore, anno, titolo, rivista/volume, pagina o paragrafo) e fonte aperta consultata, oppure (b) marcata `[DOTTRINA DA RISCONTRARE — indicazione di massima]` con autore e tesi descritti prudentemente. Mai «la dottrina prevalente» senza nome: identifica o riconosci di non avere il riferimento. La scala di affidabilità delle fonti web (da 1 a 5, con regola della sotto-stima: nel dubbio il gradino inferiore) si applica anche qui: per la ricerca giuridica soglia minima 4 (fonte istituzionale o rivista scientifica riconosciuta).

## 7. Nota sulle fonti normative (metodo LexItalia) dentro il DCF

Quando almeno una norma è stata verificata con LexItalia, il DCF (rif. 11) riporta per ciascuna: citazione come compare nel testo; estremi ufficiali restituiti (denominazione, data di emanazione, numero, G.U.); esito con le avvertenze dello strumento; servizio interrogato, data e ora di consultazione (`fonte.consultato_il` e, per l'articolo, `fonte.articolo.consultato_il`), con l'indicazione «da cache» se così dichiarato; e chiude con la riga «Dati: Normattiva Open Data (dati.normattiva.it), licenza CC BY 4.0». Negli atti da depositare la nota NON entra nell'atto: vive nel DCF (e, per le risposte in chat, nella coda compatta). Un link nel corpo dell'atto è ammesso solo se restituito dallo strumento con esito `VERIFICATO` o `ATTO_VERIFICATO`.
