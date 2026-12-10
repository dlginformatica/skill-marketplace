# Template Blueprint di Integrazione

## Scopo

I Blueprint di Integrazione traducono i desiderata fattibili in soluzioni concrete composte da servizi e prodotti della convenzione CONSIP. Ciascun blueprint descrive come uno o più desiderata vengono implementati attraverso le componenti della convenzione, formando l'architettura complessiva della soluzione che confluirà nell'appalto specifico.

---

## Principi di Composizione dei Blueprint

1. **Aggregazione Logica**: raggruppare desiderata correlati nello stesso blueprint quando condividono componenti della convenzione o hanno dipendenze reciproche.

2. **Atomicità Funzionale**: ciascun blueprint deve rappresentare un'unità funzionale coerente e autonomamente comprensibile.

3. **Tracciabilità Bidirezionale**: ogni desideratum deve essere tracciabile a uno o più blueprint, e ogni blueprint deve essere tracciabile ai desiderata che soddisfa.

4. **Conformità Verificabile**: per ogni componente del blueprint, deve essere verificabile la conformità al capitolato della convenzione.

---

## Struttura del Documento dei Blueprint

### Intestazione

```
═══════════════════════════════════════════════════════════
         BLUEPRINT DI INTEGRAZIONE
═══════════════════════════════════════════════════════════

Convenzione:        [denominazione]
Amministrazione:    [nome ente]
Data:               [data]
N. Blueprint:       [n]
Versione:           1.0
═══════════════════════════════════════════════════════════
```

---

### Visione d'Insieme dell'Architettura

Prima dei singoli blueprint, fornire una vista architetturale complessiva:

**Diagramma Logico della Soluzione**
Descrivere testualmente (o con diagramma ASCII/Mermaid se opportuno) l'architettura complessiva della soluzione, mostrando come i diversi blueprint si interconnettono.

**Matrice Blueprint-Desiderata**
| Blueprint | DES-001 | DES-002 | DES-003 | DES-004 | ... |
|-----------|---------|---------|---------|---------|-----|
| BP-001 | ● | | ● | | |
| BP-002 | | ● | | ● | |
| BP-003 | | | ● | | ● |

Legenda: ● = il blueprint soddisfa (totalmente o parzialmente) il desideratum

**Riepilogo Economico**
| Blueprint | Costo Stimato | % sul Totale |
|-----------|-------------|-------------|
| BP-001 | € [importo] | [%] |
| BP-002 | € [importo] | [%] |
| **TOTALE** | **€ [importo]** | **100%** |

---

### Template Singolo Blueprint

```
╔══════════════════════════════════════════════════════════╗
║  BLUEPRINT BP-[nnn]                                      ║
║  [Titolo Descrittivo]                                    ║
╚══════════════════════════════════════════════════════════╝

DESIDERATA SODDISFATTI: DES-[xxx], DES-[yyy], DES-[zzz]
PRIORITÀ COMPLESSIVA:   [la più alta tra i desiderata coinvolti]
STATO:                  [DEFINITO / IN REVISIONE / DA COMPLETARE]


1. DESCRIZIONE
────────────────────────────────────────────────────────────
Sintesi chiara di ciò che il blueprint realizza. Deve rispondere
alle domande: cosa viene implementato, per chi, con quale obiettivo.

Descrivere il valore che il blueprint porta all'Amministrazione
e come si inserisce nell'architettura complessiva della soluzione.


2. ARCHITETTURA DELLA SOLUZIONE
────────────────────────────────────────────────────────────
Descrizione dell'architettura tecnica/logica della soluzione.

Componenti principali:
- [Componente 1]: [ruolo e funzione]
- [Componente 2]: [ruolo e funzione]
- [Componente N]: [ruolo e funzione]

Flussi di dati/processi:
[Componente 1] → [Componente 2] → [Componente 3]
    ↓                                    ↑
[Sistema Esistente A]              [Sistema Esistente B]

Se utile, includere un diagramma in formato Mermaid:
```mermaid
graph LR
    A[Componente 1] --> B[Componente 2]
    B --> C[Componente 3]
    D[Sistema Esistente] --> A
```


3. COMPONENTI DELLA CONVENZIONE UTILIZZATI
────────────────────────────────────────────────────────────
| # | Componente | Rif. Capitolato | Descrizione | Quantità | UdM | Costo Unit. | Costo Totale |
|---|-----------|----------------|-------------|----------|-----|------------|-------------|
| 1 | [nome] | Art./Par. [x] | [descrizione] | [n] | [udm] | € [prezzo] | € [totale] |
| 2 | [nome] | Art./Par. [x] | [descrizione] | [n] | [udm] | € [prezzo] | € [totale] |
| | | | | | | TOTALE | € [totale] |

Per ciascun componente, indicare:
- Codice del listino convenzione
- Se è un requisito minimo o migliorativo offerto in gara
- Eventuali configurazioni specifiche richieste


4. CONFIGURAZIONE RICHIESTA
────────────────────────────────────────────────────────────
Per ciascun componente che richiede configurazione personalizzata:

Componente: [nome]
┌────────────────────────────────────────────────
│ Parametro         │ Valore Richiesto │ Range Ammissibile │ Rif. Capitolato
│ [parametro 1]     │ [valore]         │ [min-max]         │ [art./par.]
│ [parametro 2]     │ [valore]         │ [min-max]         │ [art./par.]
└────────────────────────────────────────────────

Motivazione delle scelte di configurazione:
[Spiegare perché sono stati scelti questi valori]


5. INTEGRAZIONI
────────────────────────────────────────────────────────────
Per ciascuna integrazione necessaria:

Integrazione: [nome/descrizione]
┌────────────────────────────────────────────────
│ Sistema Sorgente:  [sistema A]
│ Sistema Destinazione: [sistema B]
│ Tipo:              [real-time / batch / event-driven]
│ Protocollo:        [REST API / SOAP / file transfer / ...]
│ Formato Dati:      [JSON / XML / CSV / ...]
│ Frequenza:         [continuo / orario / giornaliero / ...]
│ Volume:            [transazioni/giorno o dimensione dati]
│ Responsabilità:    [chi implementa e mantiene l'integrazione]
│ Prerequisiti:      [cosa deve essere predisposto]
└────────────────────────────────────────────────


6. PIANO DI IMPLEMENTAZIONE
────────────────────────────────────────────────────────────
| Fase | Descrizione | Durata | Inizio | Fine | Deliverable | Dipendenze |
|------|-------------|--------|--------|------|-------------|-----------|
| 1 | [nome fase] | [gg/sett] | [data/relativo] | [data/relativo] | [output] | [prerequisiti] |
| 2 | [nome fase] | [gg/sett] | [data/relativo] | [data/relativo] | [output] | [Fase 1] |

Milestones:
- M1: [descrizione] - [data/relativo]
- M2: [descrizione] - [data/relativo]

Criteri di Accettazione per Fase:
| Fase | Criterio | Metodo di Verifica |
|------|---------|-------------------|
| 1 | [criterio] | [come si verifica] |


7. SLA E INDICATORI
────────────────────────────────────────────────────────────
SLA applicabili a questo blueprint:

| ID SLA | Indicatore | Soglia | Periodo | Penale | Rif. Conv. |
|--------|-----------|--------|---------|--------|-----------|
| SLA-BP[n]-01 | [descrizione] | [valore] | [periodo] | [€/% ] | Art. [x] |

SLA Personalizzati (oltre i minimi della convenzione):
| ID SLA | Indicatore | Soglia Conv. | Soglia Richiesta | Motivazione |
|--------|-----------|-------------|-----------------|-------------|
| [id] | [descrizione] | [minimo conv.] | [richiesto] | [perché] |


8. RISCHI E MITIGAZIONI
────────────────────────────────────────────────────────────
| ID | Rischio | Probabilità | Impatto | Esposizione | Mitigazione | Owner |
|----|---------|-------------|---------|-------------|-------------|-------|
| R-BP[n]-01 | [rischio] | [A/M/B] | [A/M/B] | [A/M/B] | [azione] | [chi] |


9. STIMA ECONOMICA DETTAGLIATA
────────────────────────────────────────────────────────────
| Voce | Tipo | Ricorrenza | Anno 1 | Anno 2 | Anno N | Totale |
|------|------|-----------|--------|--------|--------|--------|
| [componente 1] | [una tantum/ricorrente] | [annuale/mensile] | € | € | € | € |
| [componente 2] | [una tantum/ricorrente] | [annuale/mensile] | € | € | € | € |
| **TOTALE** | | | **€** | **€** | **€** | **€** |

Note sulla stima:
- [ipotesi di calcolo]
- [margini di incertezza]
- [fattori che possono influenzare il costo]

```

---

## Dipendenze tra Blueprint

### Matrice delle Dipendenze

| Blueprint | Dipende da | Tipo Dipendenza | Note |
|-----------|-----------|----------------|------|
| BP-001 | - | Nessuna | Può partire indipendentemente |
| BP-002 | BP-001 | Tecnica | Richiede l'infrastruttura di BP-001 |
| BP-003 | BP-001, BP-002 | Funzionale | Integra i risultati di BP-001 e BP-002 |

### Percorso Critico

Identificare il percorso critico tra i blueprint e indicare la sequenza obbligatoria di implementazione:

```
BP-001 (infrastruttura base)
   ↓
BP-002 (servizi core)
   ↓
BP-003 (integrazioni)    →    BP-004 (formazione)
   ↓
BP-005 (go-live)
```

---

## Validazione Complessiva

### Checklist di Completezza
- [ ] Tutti i desiderata fattibili sono coperti da almeno un blueprint
- [ ] Tutti i blueprint hanno componenti tracciabili al catalogo della convenzione
- [ ] Le stime economiche sono basate sul listino ufficiale
- [ ] Le dipendenze tra blueprint sono coerenti e non circolari
- [ ] Gli SLA sono conformi ai minimi della convenzione
- [ ] Il piano di implementazione complessivo è realistico
- [ ] I rischi sono stati identificati e le mitigazioni definite

### Riepilogo per l'Approvazione

Presentare all'utente:
1. Vista sintetica di tutti i blueprint
2. Stima economica complessiva
3. Cronoprogramma complessivo
4. Principali rischi
5. Eventuali gap residui
