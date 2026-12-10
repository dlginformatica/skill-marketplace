# Collezioni del corpus e convenzioni di naming
Fonte: listing del repository ahmeabd/italia-corpus, branch main, verificato il 2026-06-07.

## Le 23 collezioni (cartelle di primo livello)
| Cartella | Contenuto |
|---|---|
| Atti di attuazione Regolamenti UE | attuazione di regolamenti europei |
| Atti di recepimento direttive UE | recepimento di direttive |
| Atti normativi abrogati (in originale) | atti abrogati, testo originale |
| Codici | codici e relative norme di attuazione |
| DL decaduti | decreti-legge non convertiti |
| DL e leggi di conversione | decreti-legge e conversioni |
| DL proroghe | decreti proroga termini |
| DPCM | decreti del Presidente del Consiglio |
| DPR | decreti del Presidente della Repubblica |
| Decreti Legislativi | decreti legislativi |
| Decreti legislativi luogotenenziali | periodo 1944-1946 |
| Leggi contenenti deleghe | leggi delega |
| Leggi costituzionali | leggi costituzionali |
| Leggi delega e relativi provvedimenti delegati | delega + delegati |
| Leggi di delegazione europea | legge di delegazione UE |
| Leggi di ratifica | ratifiche di trattati |
| Leggi finanziarie e di bilancio | manovre e bilanci |
| Regi decreti | regi decreti |
| Regi decreti legislativi | regi decreti legislativi |
| Regolamenti di delegificazione | delegificazione |
| Regolamenti governativi | regolamenti del Governo |
| Regolamenti ministeriali | regolamenti dei ministeri |
| Testi Unici | testi unici |

## Convenzioni di naming dei file (due schemi coesistenti)
Avvertenza di formato (verificata 2026-06-07): i file con schema vigenza
(`_VIGENZA_`) contengono HTML **codificato base64** (decodificare prima
dell'uso: il contenuto inizia con `PGh0bWw+`); i file con nome-titolo
contengono testo piano.
1. **Titolo dell'atto + codice GU**: il nome file è il titolo ufficiale privato
   di apostrofi/virgole, spesso chiuso dal codice Gazzetta (es. `23G00044`).
   Titoli molto lunghi sono tagliati con suffisso esadecimale (`_2346b7135fe2`).
2. **Schema vigenza**: `AAAA-MM-GG_codiceGU_VIGENZA_data_V0.md` (es. il Codice
   civile: data GU 1942-04-04, codice 042U0262).

## File principali verificati nel listing di `Codici` (2026-06-07)
| Atto | Nome file |
|---|---|
| Codice civile (R.D. 262/1942) | `1942-04-04_042U0262_VIGENZA_2026-04-29_V0.md` |
| Codice penale (R.D. 1398/1930) | `Approvazione del testo definitivo del Codice Penale. 030U1398.md` |
| Codice di procedura civile (R.D. 1443/1940) | `Codice di procedura civile. 040U1443.md` |
| Codice di procedura penale (D.P.R. 447/1988) | `Approvazione del codice di procedura penale.md` |
| Codice contratti pubblici (D.Lgs. 36/2023) | `Codice dei contratti pubblici in attuazione dellarticolo 1 della legge 21 giugno 2022 n. 78 recante delega al Governo in materia di contratti pubblici. 23G00044.md` |
| Codice contratti pubblici previgente (D.Lgs. 50/2016) | `Codice dei contratti pubblici. 16G00062.md` |
| Codice contratti previgente (D.Lgs. 163/2006) | `Codice dei contratti pubblici relativi a lavori servizi e forniturein attuazione delle direttive 2004-17-CE e 2004-18-CE.md` |
| Codice amministrazione digitale (D.Lgs. 82/2005) | `Codice dellamministrazione digitale.md` |
| Codice privacy (D.Lgs. 196/2003) | `Codice in materia di protezione dei dati personali recante disposizioni per ladeguamento dellordinamento nazionale al regolamento UE n. 2016-679 del Parlamento europeo e del Consiglio de_1077588393e9.md` |
| Codice del consumo (D.Lgs. 206/2005) | `Codice del consumo a norma dellarticolo 7 della legge 29 luglio2003 n. 229.md` |
| Codice crisi d'impresa (D.Lgs. 14/2019) | `Codice della crisi dimpresa e dellinsolvenza in attuazione della legge 19 ottobre 2017 n. 155. 19G00007.md` |
| Codice processo amministrativo (D.Lgs. 104/2010) | `Attuazione dellarticolo 44 della legge 18 giugno 2009 n. 69 recante delega al governo per il riordino del processo amministrativo. 10G0127.md` |
| Codice beni culturali (D.Lgs. 42/2004) | `Codice dei beni culturali e del paesaggio ai sensi dellarticolo 10della legge 6 luglio 2002 n. 137.md` |
| Codice Terzo settore (D.Lgs. 117/2017) | `Codice del Terzo settore a norma dellarticolo 1 comma 2 lettera b della legge 6 giugno 2016 n. 106. 17G00128.md` |
| Codice ambiente (D.Lgs. 152/2006) | `Norme in materia ambientale.md` |
| Codice della strada (D.Lgs. 285/1992) | `Nuovo codice della strada.md` |
| Codice antimafia (D.Lgs. 159/2011) | `Codice delle leggi antimafia e delle misure di prevenzione nonche nuove disposizioni in materia di documentazione antimafia a norma degli articoli 1 e 2 della legge 13 agosto 2010 n. 136. 11G0201.md` |
| Codice assicurazioni (D.Lgs. 209/2005) | `Codice delle assicurazioni private.md` |
| Codice comunicazioni elettroniche (D.Lgs. 259/2003) | `Codice delle comunicazioni elettroniche.md` |
| Codice giustizia contabile (D.Lgs. 174/2016) | `Codice di giustizia contabile adottato ai sensi dellarticolo 20 della legge 7 agosto 2015 n. 124. 16G00187.md` |
| Codice protezione civile (D.Lgs. 1/2018) | `Codice della protezione civile. 18G00011.md` |
| Processo tributario (D.Lgs. 546/1992) | `Disposizioni sul processo tributario in attuazione della delega al Governo contenuta nellart. 30 della legge 30 dicembre 1991 n. 413.md` |

Per gli atti non in tabella: eseguire il listing della collezione pertinente
(procedura 4.2 della SKILL) e individuare il file per titolo o codice GU.

## Distribuzione degli schemi nelle collezioni (campioni verificati 2026-06-07)
| Collezione | Campione | Schema titolo | Schema _VIGENZA_ (base64) |
|---|---:|---:|---:|
| Codici | 41 file (listing completo) | maggioranza | 2 (incl. Codice civile) |
| Decreti Legislativi | ~100 file (vista troncata) | ~89% | ~11% |
| Testi Unici | ~255 file (vista troncata) | quasi tutti | 1 |

Avvertenza: per le collezioni grandi la vista web di GitHub tronca l'elenco a
circa 100 voci; per trovare un atto usare il file-finder
`https://github.com/ahmeabd/italia-corpus/find/main` (via browser), filtrando
per numero, anno, parole del titolo o codice Gazzetta.

## URL
- Listing (via browser): `https://github.com/ahmeabd/italia-corpus/tree/main/<Collezione>`
- Testo raw: `https://raw.githubusercontent.com/ahmeabd/italia-corpus/main/<Collezione>/<File>` (spazi → `%20`)
- Permalink stabile a commit: sostituire `main` con lo SHA del commit (visibile nel listing) quando serve citare una versione esatta.
