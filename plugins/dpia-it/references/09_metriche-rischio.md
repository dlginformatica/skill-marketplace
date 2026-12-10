# Metriche del rischio ammesse nella DPIA — riferimento per la Modalità C

**Scopo.** La norma impone che probabilità e gravità del rischio siano «determinate
con riguardo alla natura, all'ambito di applicazione, al contesto e alle finalità del
trattamento» e che il rischio sia «considerato in base a una valutazione oggettiva»
(cons. 76 GDPR); le Linee guida WP 248 rev. 01 richiedono che «probabilità e gravità
siano stimate» (allegato 2) senza prescrivere una scala. La skill ammette quindi tre
famiglie di metriche, purché **dichiarate nel documento** (contenuto C28 della
matrice di copertura) in modo da rendere verificabili le stime e la soglia dell'art. 36.

## 1. Regole comuni a tutte le metriche

1. **Due assi**: una scala di **probabilità** (likelihood, verosimiglianza) e una
   scala di **gravità** (severity; nelle fonti ENISA «impatto» o «danno»). Ogni
   livello ha un numero progressivo e un descrittore testuale.
2. **Regola di combinazione** esplicita: una matrice (griglia di livelli di rischio
   per ogni coppia) oppure una formula (prodotto o somma) con soglie di classe.
3. **Livelli di rischio** nominati (almeno tre: basso, medio, alto) e, per ciascuno,
   il giudizio di accettabilità associato.
4. **Soglia ex art. 36**: indicazione di quali livelli di rischio *residuo*
   costituiscono «rischio elevato» ai fini della consultazione preventiva (art. 36,
   par. 1 GDPR: rischio elevato «in assenza di misure adottate dal titolare per
   attenuare il rischio», da leggere con WP 248, cap. III.E: la consultazione è
   dovuta quando i rischi residui restano elevati).
5. **Due stime per rischio**: inerente (prima delle misure, facoltativa ma
   raccomandata) e residua (dopo le misure esistenti e previste, obbligatoria); la
   verifica dell'art. 36 e il giudizio di accettabilità si fanno sulla residua.
6. **Stima per evento**: ogni evento temuto riceve la propria coppia di valori;
   non è ammessa una stima unica «in blocco» per l'intero trattamento (contenuto C32).
7. **Motivazione**: ogni valore è accompagnato da una frase che lo giustifica
   (vulnerabilità degli asset, capacità delle fonti di rischio, carattere
   pregiudizievole degli impatti, reversibilità).

## 2. Metrica CNIL (predefinita della Modalità A; ammessa in Modalità C)

Fonte: CNIL, *PIA 1: Methodology* e *PIA 3: Knowledge bases*, ed. febbraio 2018
(scale a quattro livelli per gravità e probabilità). Le zone di accettabilità sotto
riportate sono la convenzione della skill (`references/03_basi-conoscenza.md`), non
una prescrizione CNIL: la CNIL fornisce la mappa gravità × probabilità e lascia al
titolare la soglia di accettabilità.

| Livello | Gravità (G) | Probabilità (P) |
|---|---|---|
| 1 | Trascurabile: disagi superabili senza difficoltà | Trascurabile: la fonte non sembra in grado di realizzare la minaccia sfruttando le vulnerabilità presenti |
| 2 | Limitata: disagi significativi superabili con qualche difficoltà | Limitata: realizzazione difficile, dati i controlli esistenti |
| 3 | Significativa: conseguenze gravi superabili con serie difficoltà | Significativa: realizzazione possibile |
| 4 | Massima: conseguenze gravi o irreversibili non superabili | Massima: realizzazione facile |

Griglia della skill (righe = probabilità, colonne = gravità):

| P \ G | G1 | G2 | G3 | G4 |
|---|---|---|---|---|
| P1 | verde | verde | giallo | arancio |
| P2 | verde | giallo | arancio | rosso |
| P3 | giallo | arancio | rosso | rosso |
| P4 | arancio | rosso | rosso | rosso |

Giudizi: verde = accettabile; giallo = accettabile con monitoraggio; arancio = da
ridurre con misure pianificate; rosso = non accettabile. **Soglia art. 36**: rischio
residuo con G ≥ 3 e P ≥ 3 (zona rossa a partire dalla coppia 3/3).

Dichiarazione minima nel documento: `| Metrica | CNIL |` nella tabella di
definizione della metrica (par. 6).

## 3. Metrica ENISA (tre livelli di probabilità × quattro livelli di impatto)

Fonte: ENISA, *Handbook on Security of Personal Data Processing*, dicembre 2017,
sez. 2.1.2 (tab. 1, livelli di impatto), sez. 2.1.3 (tab. 3, probabilità di
accadimento della minaccia), sez. 2.1.4 (tab. 6, valutazione del rischio); la
stessa impostazione è nelle *Guidelines for SMEs on the security of personal data
processing*, dicembre 2016. Le definizioni dei livelli di impatto coincidono con
quelle della gravità CNIL.

Impatto (I) — quattro livelli:

| Valore | Livello | Descrizione (trad. dalla tab. 1 ENISA) |
|---|---|---|
| 1 | Basso | Gli individui possono incontrare disagi minori che supereranno senza problemi (tempo speso a reinserire informazioni, fastidi, irritazioni). |
| 2 | Medio | Gli individui possono incontrare disagi significativi che potranno superare nonostante alcune difficoltà (costi aggiuntivi, rifiuto di accesso a servizi, paura, incomprensione, stress, disturbi fisici lievi). |
| 3 | Alto | Gli individui possono incontrare conseguenze significative che dovrebbero poter superare pur con serie difficoltà (appropriazione indebita di fondi, inserimento in liste nere da parte di istituti finanziari, danni alla proprietà, perdita del lavoro, citazione in giudizio, peggioramento della salute). |
| 4 | Molto alto | Gli individui possono subire conseguenze significative o irreversibili che potrebbero non superare (incapacità di lavorare, disturbi psicologici o fisici di lungo periodo, morte). |

Probabilità di accadimento della minaccia (P) — tre livelli:

| Valore | Livello | Descrizione (trad. dalla tab. 3 ENISA) |
|---|---|---|
| 1 | Basso | È improbabile che la minaccia si materializzi. |
| 2 | Medio | C'è una ragionevole possibilità che la minaccia si materializzi. |
| 3 | Alto | È probabile che la minaccia si materializzi. |

Combinazione (tab. 6 ENISA; i livelli di impatto Alto e Molto alto confluiscono in
una sola colonna):

| P \ I | Basso (1) | Medio (2) | Alto / Molto alto (3-4) |
|---|---|---|---|
| Basso (1) | rischio basso | rischio medio | rischio medio |
| Medio (2) | rischio medio | rischio medio | rischio alto |
| Alto (3) | rischio medio | rischio alto | rischio alto |

Giudizi della skill: basso = accettabile; medio = accettabile con monitoraggio o da
ridurre secondo la decisione motivata del titolare; alto = non accettabile senza
misure ulteriori. **Soglia art. 36**: rischio residuo di livello *alto*.

Dichiarazione minima nel documento: `| Metrica | ENISA |`.

**Varianti in uso.** Alcune DPIA italiane che dichiarano la metodologia ENISA
adottano una griglia 3 × 3 diversa dalla tab. 6 (per esempio: probabilità bassa
sempre rischio basso; probabilità media con impatto alto rischio medio; solo
probabilità alta con impatto medio o alto rischio alto). Tali griglie sono più
indulgenti della tab. 6 ENISA e vanno dichiarate come **metrica personalizzata**
(par. 4), non come «ENISA»: lo strumento calcola i livelli con la griglia dichiarata
e segnala, con avviso, lo scostamento dalla tab. 6.

## 4. Metrica personalizzata

Ammessa quando il titolare adotta una metrica aziendale (ad es. derivata da ISO/IEC
27005 o da un framework interno). Requisiti:

1. da 2 a 5 livelli per asse, ciascuno con numero e descrittore;
2. combinazione: **matrice** (una riga per ogni livello di probabilità con tanti
   valori quanti i livelli di gravità) oppure **prodotto** o **somma** con soglie di
   classe (es. prodotto ≤ 2 basso, 3-5 medio, ≥ 6 alto);
3. livelli di rischio nominati e giudizio di accettabilità per ciascuno;
4. indicazione dei livelli che valgono come «rischio elevato» ai fini dell'art. 36;
5. se la metrica deriva da un documento interno, citarlo (titolo, versione, data).

Lo strumento rifiuta metriche in cui nessun livello è dichiarato «elevato» (la soglia
art. 36 non sarebbe verificabile) e metriche in cui una combinazione con entrambi
gli assi al massimo non è «elevato» (incoerenza evidente).

## 5. Corrispondenze tra metriche (per la migrazione di DPIA esistenti)

| Concetto | CNIL | ENISA | Note |
|---|---|---|---|
| Gravità 1 / 2 / 3 / 4 | Trascurabile / Limitata / Significativa / Massima | Basso / Medio / Alto / Molto alto | descrittori sovrapponibili uno a uno |
| Probabilità | 4 livelli | 3 livelli | conversione CNIL → ENISA: P1 → Basso, P2 → Medio, P3 e P4 → Alto; la conversione inversa non è univoca (ENISA Alto può valere P3 o P4): va riesaminata rischio per rischio |
| Soglia art. 36 | G ≥ 3 e P ≥ 3 residui | rischio residuo «alto» | nella tab. 6 ENISA il rischio alto comprende anche P2 × I ≥ 3, caso che in CNIL è arancio: la metrica ENISA è più severa su questo punto |

Una DPIA migrata da una metrica all'altra dichiara la conversione applicata nel
capitolo della metrica e nel CHANGELOG.

## 6. Dichiarazione della metrica nel documento (formato riconosciuto dallo strumento)

Nel capitolo dedicato alla metrica (contenuto C28) compare una tabella a due colonne
con intestazione `| Parametro | Valore |`. Righe riconosciute (le prime due sono
obbligatorie per le metriche nominate; tutte per la personalizzata):

```
| Parametro | Valore |
|---|---|
| Metrica | personalizzata |
| Fonte | Procedura interna di gestione del rischio, v. 2.1, 12/01/2026 |
| Probabilità | 1 Basso; 2 Medio; 3 Alto |
| Gravità | 1 Basso; 2 Medio; 3 Alto; 4 Molto alto |
| Combinazione | matrice |
| Riga P1 | basso; basso; basso; basso |
| Riga P2 | basso; medio; medio; medio |
| Riga P3 | medio; alto; alto; alto |
| Livelli di rischio | basso = accettabile; medio = da monitorare; alto = non accettabile |
| Rischio elevato (art. 36) | alto |
```

Per `Combinazione = prodotto` (o `somma`) le righe `Riga P*` sono sostituite da
`| Soglie | basso ≤ 2; medio 3-5; alto ≥ 6 |`. Per `| Metrica | CNIL |` o
`| Metrica | ENISA |` le altre righe sono facoltative: se presenti devono coincidere
con le definizioni dei par. 2 e 3, altrimenti lo strumento segnala l'incoerenza e
chiede di dichiarare la metrica come personalizzata.

La tabella di intestazione del documento (contenuto C42) riporta il campo
`| Metrica del rischio | <nome> |` con lo stesso nome.

## 7. Tabella dei rischi riconosciuta dallo strumento

In Modalità C i rischi possono essere esposti in prosa, ma **almeno una tabella**
deve consentire la verifica meccanica. Intestazioni riconosciute (confronto senza
distinzione di maiuscole e accenti; l'ordine delle colonne è libero):

| Colonna | Intestazioni ammesse | Obbligatoria |
|---|---|---|
| Identificativo o nome del rischio | `Rischio`, `Evento temuto`, `ID` | sì |
| Gravità inerente | `Gravità`, `Impatto`, `Danno`, `G`, `I`, `D` (anche con suffisso `inerente`) | sì (è letta come residua se le colonne residue mancano e la tabella è dichiarata «dopo le misure») |
| Probabilità inerente | `Probabilità`, `P` (anche con suffisso `inerente`) | sì |
| Gravità residua | `Gravità residua`, `Impatto residuo`, `G res.`, `D res.` | raccomandata |
| Probabilità residua | `Probabilità residua`, `P res.` | raccomandata |
| Livello di rischio | `Livello`, `Rischio residuo`, `Livello residuo`, `R` | facoltativa (se presente è confrontata con il valore calcolato) |
| Misure | `Misure`, `Misure di trattamento` | raccomandata |

I valori di gravità e probabilità sono accettati come numero (`3`) o come
descrittore della metrica dichiarata (`Alto`); descrittori non appartenenti alla
metrica generano un difetto. Quando due tabelle distinte espongono la stima
inerente e quella residua, la prima deve essere introdotta da un'intestazione o
didascalia contenente «inerente» (o «prima delle misure») e la seconda «residuo»
(o «dopo le misure»).

## 8. Esempio di capitolo «Metrica del rischio» in forma discorsiva

> La metodologia adottata è quella proposta da ENISA nel *Handbook on Security of
> Personal Data Processing* (2017). Il rischio R è funzione della probabilità P che
> una minaccia si materializzi (tre livelli: basso, medio, alto) e dell'impatto I
> sugli interessati (quattro livelli: basso, medio, alto, molto alto); la
> combinazione segue la tabella 6 del manuale, riportata di seguito. Si considera
> «elevato», ai fini dell'art. 36 GDPR, il rischio residuo di livello alto.
>
> | Parametro | Valore |
> |---|---|
> | Metrica | ENISA |
> | Rischio elevato (art. 36) | alto |

Segue, nel capitolo dei rischi, la tabella con una riga per evento temuto.
