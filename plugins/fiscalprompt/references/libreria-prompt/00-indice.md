# Libreria prompt FiscalPrompt — indice

Questa libreria raccoglie 120 prompt professionali organizzati in 10 macro-aree fiscali.
Ogni prompt segue lo stesso schema fisso in sei campi: RUOLO PROFESSIONALE, CONTESTO
OPERATIVO, OBIETTIVO PRECISO, STRUTTURA DELLA RISPOSTA, VINCOLI PROFESSIONALI, LIVELLO DI
APPROFONDIMENTO.

## Come usare questa libreria

Quando una richiesta dell'utente corrisponde (anche solo per argomento) a uno dei prompt
elencati qui sotto, apri il file dell'area corrispondente e usa il prompt trovato come
scheletro operativo: adotta lo stesso ruolo professionale, la stessa struttura di
risposta e gli stessi vincoli, sostituendo i placeholder tra parentesi quadre con i dati
forniti dall'utente (mai inventarli — se mancano, chiedili o lasciali come placeholder
espliciti).

Questi prompt sono un punto di partenza collaudato, non un guscio rigido: se la richiesta
dell'utente si discosta leggermente, adatta la struttura invece di forzarla. E
soprattutto, i vincoli propri di questa skill restano sempre sovraordinati: verifica
delle fonti secondo `../fonti-verificate.md`, coerenza temporale delle norme e stato
della riforma secondo `../riforma-fiscale-stato.md`, etichette di certezza secondo
`../metodologia-ricerca.md`, avvertenza professionale finale, e consegna in .docx/.xlsx
secondo il corpo di SKILL.md. I "VINCOLI PROFESSIONALI" elencati in ogni prompt (es. "non
inventare norme") vanno quindi letti come un rinforzo dello stesso principio, non come
un'alternativa.

## Macro-aree e file

1. **Ricerca Fiscale e Sintesi** (FP-RFS-01 … 12) → `01-ricerca-fiscale-e-sintesi.md`
2. **Adempimenti e Dichiarazioni** (FP-AD-01 … 12) → `02-adempimenti-e-dichiarazioni.md`
3. **Imposte Dirette** (FP-ID-01 … 12) → `03-imposte-dirette.md`
4. **IVA e Imposte Indirette** (FP-IVA-01 … 12) → `04-iva-e-imposte-indirette.md`
5. **Accertamento e Riscossione** (FP-AR-01 … 12) → `05-accertamento-e-riscossione.md`
6. **Contenzioso Tributario** (FP-CT-01 … 12) → `06-contenzioso-tributario.md`
7. **Bilancio e Principi Contabili** (FP-BIL-01 … 12) → `07-bilancio-e-principi-contabili.md`
8. **Società e Operazioni Straordinarie** (FP-SOC-01 … 12) → `08-societa-e-operazioni-straordinarie.md`
9. **Crisi d'Impresa** (FP-CRI-01 … 12) → `09-crisi-impresa.md`
10. **Lavoro e Previdenza** (FP-LP-01 … 12) → `10-lavoro-e-previdenza.md`

Se una richiesta non corrisponde a nessun prompt della libreria, non è un problema: segui
semplicemente la metodologia generale di SKILL.md e dei riferimenti principali. La
libreria serve a dare struttura e coerenza in più, non a limitare la skill ai soli casi
elencati.
