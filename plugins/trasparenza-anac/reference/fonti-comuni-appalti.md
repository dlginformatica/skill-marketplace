# Blocco comune — dati normativi condivisi delle skill appalti e ANAC

<!-- SORGENTE UNICA: questo file e' generato da fonti-comuni/appalti-comuni.md del progetto.
     NON modificarlo dentro un bundle: la modifica andrebbe persa alla prossima generazione e
     farebbe divergere le cinque copie. Si corregge il sorgente e si rigenera. -->

Questo blocco e' **identico, byte per byte, in cinque skill**: `autovalutazione-stazione-appaltante`, `vigilanza-anac`, `trasparenza-anac`, `consip-appalto-specifico`, `personalizzazione-bando-tipo`. Contiene i dati che cambiano nel tempo e che, prima della release v.11.0, vivevano in cinque copie separate scritte a mano: alla prossima variazione delle soglie UE la correzione andava fatta cinque volte, e bastava dimenticarne una.

**Su questi valori questo file e' la fonte autorevole.** Se un altro punto della skill riporta un numero diverso, vale quello scritto qui, e la divergenza va segnalata. I valori citati altrove nei testi hanno valore illustrativo.

**Ultimo aggiornamento del blocco: 7 dicembre 2026** (sezione 8). **Ogni valore resta soggetto alla verifica di vigenza** prevista dalla skill che lo usa: uno stato 🟢 dice che il dato e' stato riscontrato sulla fonte ufficiale alla data indicata, non che sia vigente oggi.

## 1. Soglie di rilevanza europea — biennio 2026-2027

Regolamento delegato (UE) 2025/2152 della Commissione, del 22 ottobre 2025, applicabile dal **1° gennaio 2026** 🟢 (verificato su EUR-Lex, 2026-08-06):

| Ambito | Soglia |
|---|---:|
| Lavori | € 5.404.000 |
| Forniture e servizi — autorita' governative centrali | € 140.000 |
| Forniture e servizi — amministrazioni sub-centrali | € 216.000 |

Regolamenti gemelli della stessa data: **(UE) 2025/2151** per le concessioni, **(UE) 2025/2150** per i settori speciali.

Prossima revisione attesa: biennio 2028-2029, con regolamento delegato pubblicato di norma nell'autunno precedente. **Alla pubblicazione del nuovo regolamento questo blocco va aggiornato nel sorgente e rigenerato**, non corretto dentro i bundle.

## 2. Codice dei contratti pubblici — riferimenti stabili

- **D.Lgs. 31 marzo 2023, n. 36** — Codice dei contratti pubblici.
- **D.Lgs. 31 dicembre 2024, n. 209** — correttivo al Codice.
- Allegati con numerazione composita per libro (I.1, I.2, … II.12, … V.3): l'allegato **II.12** disciplina il sistema di qualificazione degli esecutori di lavori, ed e' la sede a cui rinviare per la qualificazione SOA. Non va confuso con l'**art. 100, comma 11**, che riguarda i requisiti di capacita' economico-finanziaria e tecnico-professionale 🟢 (accertato 2026-08-06).
- **Art. 50** — procedure per l'affidamento sotto soglia: le lettere del comma 1 distinguono le fasce di importo e il numero minimo di operatori da consultare. La lettera applicabile va sempre riscontrata sul testo vigente prima di citarla in un atto: e' uno dei punti piu' spesso ricordati a memoria in modo impreciso.

## 3. Trasparenza e banca dati nazionale

- **Pubblicita' legale degli atti tramite la BDNCP dell'ANAC: obbligatoria dal 1° gennaio 2024** 🟢 (accertato 2026-08-06). **Non esiste una soglia di importo che esenti dalla trasmissione**: l'obbligo non ha franchigia per valore.
- **D.Lgs. 14 marzo 2013, n. 33** — trasparenza. **Art. 47**: sanzione amministrativa pecuniaria **da € 500 a € 10.000** a carico della **persona fisica** responsabile della mancata comunicazione 🟢 (accertato 2026-08-06).
- **Attenzione — articoli inesistenti.** Nel D.Lgs. 33/2013 **non esistono** un «art. 12-bis» ne' un «art. 44, comma 2-bis» 🟢 (accertato 2026-08-06). Sono comparsi in testi sottoposti ad audit e vanno respinti: una citazione a un articolo inesistente e' l'errore piu' facile da smascherare e il piu' dannoso per la credibilita' di un atto.

## 4. Bandi tipo ANAC vigenti

| Bando tipo | Ambito | Atto di approvazione |
|---|---|---|
| **BT1/2023 aggiornato** | Servizi e forniture sopra soglia UE, procedura aperta, OEPV | Delibera ANAC n. 365/2025, efficace dal 24/10/2025 |
| **Bando tipo n. 2/2026** | Servizi di architettura e ingegneria | **Delibera ANAC n. 153 del 15 aprile 2026** 🟢 (accertato 2026-08-06) |
| **BT3/2018** | Servizi di architettura e ingegneria di importo pari o superiore a € 100.000, procedura aperta, OEPV; adottato sotto il D.Lgs. 50/2016, va adeguato al Codice | Delibera ANAC n. 723 del 31 luglio 2018 🟡 (riscontrato su fonti secondarie e sulla pagina ANAC dei chiarimenti, 2026-12-07) |

**Lavori.** Non risulta un bando tipo ANAC per i lavori adottato sotto il D.Lgs. 36/2023 [DA VERIFICARE su anticorruzione.it alla data della pratica]. Fino alla release 10.8.0 / 1.5.0 questa tabella attribuiva per errore il BT3/2018 ai lavori: il BT3/2018 riguarda i servizi di architettura e ingegneria.

**Rapporto tra Bando tipo n. 2/2026 e BT3/2018** per i servizi di architettura e ingegneria tra € 100.000 e la soglia UE: [DA VERIFICARE sulla delibera n. 153/2026 e sulla nota illustrativa se il nuovo bando tipo sostituisce il BT3/2018 anche in quella fascia].

**Denominazione da non sbagliare.** Il bando tipo per i servizi di architettura e ingegneria e' il **n. 2/2026**, non «BT2/2025»: la consultazione pubblica si e' aperta nel 2025, l'adozione definitiva e' del 15 aprile 2026. La forma errata era presente nelle skill fino alla release v.9.0.

## 5. Termini e valori ricorrenti

- **Termine dilatorio (standstill): 32 giorni** dall'ultima comunicazione del provvedimento di aggiudicazione, salvo le esclusioni previste 🟢 (accertato 2026-08-06).
- **Tasso di interesse legale: 1,60% dal 1° gennaio 2026** (DM MEF 10 dicembre 2025). **Da riverificare ogni dicembre**: il decreto che lo fissa per l'anno successivo esce a ridosso di fine anno. Al 7 dicembre 2026 il decreto per il 2027 non risultava ancora pubblicato [DA VERIFICARE in Gazzetta Ufficiale dopo la pubblicazione del DM MEF di dicembre 2026]: per gli interessi maturati dal 1° gennaio 2027 il valore 1,60% non va usato senza riscontro.

## 6. Regolamenti di vigilanza e whistleblowing

- **Delibere ANAC 448-451/2025 dell'11 novembre 2025** — regolamenti di vigilanza: 448 contratti pubblici; 449 prevenzione della corruzione; 450 obblighi di pubblicazione; 451 inconferibilita' e incompatibilita' 🟢 (verificato su anticorruzione.it, 2026-08-06).
- **Delibere ANAC 478-479/2025 del 26 novembre 2025** — whistleblowing ex D.Lgs. 24/2023: 478 Linee guida n. 1-2025 sui canali interni; 479 modifica della delibera 311/2023 sulle segnalazioni esterne 🟢 (verificato su anticorruzione.it, 2026-08-06).

## 7. Gerarchia delle fonti, in una riga

Norma primaria, poi regolamento e allegati, poi delibere e linee guida ANAC, poi pareri di precontenzioso e giurisprudenza come orientamento. **Una delibera ANAC non e' equiparabile a una norma di legge; un parere di precontenzioso orienta e non vincola erga omnes.** La motivazione di un atto e' tanto piu' solida quanto piu' e' ancorata alla norma primaria.

## 8. Novita' normative successive alla release v.11.0 (aggiornamento 2026-12-07)

- **Legge 11 marzo 2026, n. 34** (legge annuale sulle piccole e medie imprese), GU Serie Generale n. 68 del 23 marzo 2026, in vigore dal 7 aprile 2026. **Art. 5**: modifica l'**art. 67, comma 5, D.Lgs. 36/2023**, estendendo ai **consorzi stabili** la disciplina gia' prevista per i consorzi tra societa' cooperative e tra imprese artigiane; i consorzi stabili possono qualificarsi con i requisiti propri o con quelli delle consorziate secondo l'allegato II.12 🟡 (riscontrato su fonte secondaria qualificata il 2026-12-07; testo dell'articolo da rileggere su Normattiva prima di citarlo in un atto). Rilevante per i controlli sui requisiti dei consorzi e per i modelli di dichiarazione.
- **Decreto-legge 30 novembre 2026, n. 220** (disposizioni urgenti per la continuita' di interventi e attivita' amministrative nel settore delle infrastrutture e dei trasporti e in materia di societa' pubbliche), GU n. 279 del 30 novembre 2026, in vigore dal 1° dicembre 2026. **Art. 1**: sostituisce l'**art. 193 D.Lgs. 36/2023** (finanza di progetto a iniziativa privata) e l'**art. 6-bis dell'allegato I.7**; elimina il **diritto di prelazione del promotore**, anche nelle procedure in corso, in risposta alla procedura d'infrazione 2018/2273 🟡 (riscontrato su fonti secondarie il 2026-12-07). [DA VERIFICARE sul testo in GU: regime transitorio esatto, sorte del rimborso delle spese del promotore, eventuali modifiche in sede di conversione. Il termine di conversione scade il 29 gennaio 2027.] Fino alla conversione ogni atto che richiami l'art. 193 va redatto sul testo del decreto-legge e ricontrollato dopo la legge di conversione.
- **Legge 30 dicembre 2025, n. 199** (legge di bilancio 2026): eventuali disposizioni in materia di contratti pubblici [DA VERIFICARE su Normattiva: il blocco non ne riporta il contenuto perche' non e' stato riscontrato su fonte primaria].

**Regola d'uso.** Le voci 🟡 di questa sezione sono state accertate su fonti secondarie qualificate: possono orientare l'analisi, ma prima di citarle in un atto a uso esterno va letto il testo su Gazzetta Ufficiale o Normattiva e la marcatura va sciolta.
