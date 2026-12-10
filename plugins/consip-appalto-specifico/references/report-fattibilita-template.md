# Template Report di Fattibilità

## Scopo

Questo template guida la valutazione sistematica della fattibilità di ciascun desideratum dell'Amministrazione alla luce delle previsioni del capitolato della Convenzione CONSIP. L'obiettivo è produrre un quadro chiaro e completo che consenta all'Amministrazione di prendere decisioni informate sulla composizione dell'appalto specifico.

---

## Intestazione

```
═══════════════════════════════════════════════════════════
              REPORT DI FATTIBILITÀ
═══════════════════════════════════════════════════════════

Convenzione:        [denominazione]
Amministrazione:    [nome ente]
Data:               [data]
Desiderata Totali:  [n]
Versione Report:    1.0
═══════════════════════════════════════════════════════════
```

---

## Quadro Riepilogativo

### Dashboard di Fattibilità

| Stato | Conteggio | Percentuale | Desiderata |
|-------|-----------|-------------|-----------|
| ✅ FATTIBILE | [n] | [%] | DES-001, DES-003, ... |
| ⚠️ PARZIALMENTE FATTIBILE | [n] | [%] | DES-002, DES-005, ... |
| ❌ NON FATTIBILE | [n] | [%] | DES-007, ... |
| 🔍 DA VERIFICARE | [n] | [%] | DES-009, ... |

### Matrice Fattibilità vs Priorità

|  | CRITICA | ALTA | MEDIA | BASSA |
|--|---------|------|-------|-------|
| ✅ Fattibile | [n] | [n] | [n] | [n] |
| ⚠️ Parziale | [n] | [n] | [n] | [n] |
| ❌ Non Fattibile | [n] | [n] | [n] | [n] |
| 🔍 Da Verificare | [n] | [n] | [n] | [n] |

La combinazione priorità CRITICA + stato NON FATTIBILE rappresenta una situazione di allarme che richiede immediata attenzione e discussione con l'Amministrazione.

---

## Analisi di Fattibilità per Desideratum

Per ciascun desideratum, compilare la seguente scheda:

### Desideratum FATTIBILE

```
════════════════════════════════════════════════════
ANALISI DI FATTIBILITÀ - DES-[nnn]
════════════════════════════════════════════════════
Titolo:     [titolo del desideratum]
Priorità:   [CRITICA / ALTA / MEDIA / BASSA]
Stato:      ✅ FATTIBILE

ANALISI DI CONFORMITÀ
┌─────────────────────────────────────────────────
│ Riferimento Capitolato:    [articolo/paragrafo specifico]
│ Grado di Copertura:       TOTALE
│ Personalizzazione:        [SÌ/NO]
│ Entro Margini Previsti:   SÌ
└─────────────────────────────────────────────────

MODALITÀ DI IMPLEMENTAZIONE
[Descrizione dettagliata di come il desideratum viene soddisfatto
attraverso i servizi/prodotti della convenzione]

STIMA ECONOMICA
| Voce di Costo | Rif. Listino | Quantità | Costo Unit. | Costo Totale |
|--------------|-------------|----------|------------|-------------|
| [voce] | [codice] | [n] | € [prezzo] | € [totale] |
| TOTALE | | | | € [totale] |

RISCHI
- [rischio 1 - livello impatto]
- [rischio 2 - livello impatto]

DIPENDENZE
- [dipendenza da DES-xxx]
- [dipendenza esterna]

NOTE
[eventuali osservazioni aggiuntive]
════════════════════════════════════════════════════
```

### Desideratum PARZIALMENTE FATTIBILE

```
════════════════════════════════════════════════════
ANALISI DI FATTIBILITÀ - DES-[nnn]
════════════════════════════════════════════════════
Titolo:     [titolo del desideratum]
Priorità:   [CRITICA / ALTA / MEDIA / BASSA]
Stato:      ⚠️ PARZIALMENTE FATTIBILE

ANALISI DI CONFORMITÀ
┌─────────────────────────────────────────────────
│ Riferimento Capitolato:    [articolo/paragrafo]
│ Grado di Copertura:       PARZIALE
│ Personalizzazione:        SÌ
│ Entro Margini Previsti:   PARZIALMENTE
└─────────────────────────────────────────────────

PARTE REALIZZABILE
[Descrizione di ciò che la convenzione consente di realizzare]

PARTE NON REALIZZABILE
[Descrizione di ciò che la convenzione non consente di realizzare,
con indicazione specifica del motivo (vincolo tecnico, vincolo
contrattuale, assenza del servizio nel catalogo, ecc.)]

ALTERNATIVE PROPOSTE
1. [Alternativa A: descrizione, vantaggi, limitazioni]
2. [Alternativa B: descrizione, vantaggi, limitazioni]

GAP RESIDUO
[Descrizione delle esigenze non coperte nemmeno dalle alternative]

SUGGERIMENTO
[Come colmare il gap: acquisto separato, sviluppo interno, 
altra convenzione, procedura autonoma, ecc.]

STIMA ECONOMICA (per la parte realizzabile)
| Voce di Costo | Rif. Listino | Quantità | Costo Unit. | Costo Totale |
|--------------|-------------|----------|------------|-------------|
| [voce] | [codice] | [n] | € [prezzo] | € [totale] |
| TOTALE | | | | € [totale] |

RISCHI
- [rischio 1 - livello impatto]

DIPENDENZE
- [dipendenza]
════════════════════════════════════════════════════
```

### Desideratum NON FATTIBILE

```
════════════════════════════════════════════════════
ANALISI DI FATTIBILITÀ - DES-[nnn]
════════════════════════════════════════════════════
Titolo:     [titolo del desideratum]
Priorità:   [CRITICA / ALTA / MEDIA / BASSA]
Stato:      ❌ NON FATTIBILE

MOTIVO DI NON FATTIBILITÀ
[Spiegazione chiara e dettagliata del motivo per cui il
desideratum non è realizzabile nell'ambito della convenzione.
Citare specificamente i vincoli del capitolato che impediscono
la realizzazione.]

CATEGORIA DI NON FATTIBILITÀ
[ ] Servizio non presente nel catalogo della convenzione
[ ] Vincolo tecnico del capitolato
[ ] Vincolo contrattuale/normativo
[ ] Superamento dei limiti quantitativi
[ ] Incompatibilità con l'architettura della convenzione
[ ] Altro: [specificare]

ALTERNATIVA PIÙ VICINA NELLA CONVENZIONE
[Se esiste un servizio simile ma non identico, descriverlo
e indicare il grado di approssimazione]

SUGGERIMENTO PER SODDISFARE L'ESIGENZA
1. [Opzione extra-convenzione: altra gara, MePA, procedura autonoma]
2. [Opzione di rinuncia motivata]
3. [Opzione di differimento]

IMPATTO DELLA NON FATTIBILITÀ
[Conseguenze per l'Amministrazione della mancata copertura
di questo desideratum]
════════════════════════════════════════════════════
```

---

## Stima Economica Complessiva

### Quadro Economico

| Categoria | Importo | Note |
|-----------|---------|------|
| Desiderata Fattibili | € [totale] | [n] desiderata |
| Desiderata Parzialmente Fattibili (parte coperta) | € [totale] | [n] desiderata |
| **TOTALE CONVENZIONE** | **€ [totale]** | |
| Costi Extra-Convenzione Stimati (gap) | € [stima] | indicativo |
| **TOTALE COMPLESSIVO STIMATO** | **€ [totale]** | |

### Confronto con Budget

| Voce | Importo |
|------|---------|
| Budget Disponibile | € [importo] |
| Stima Convenzione | € [importo] |
| Delta | € [+/-importo] |
| Copertura Budget | [%] |

Se il delta è negativo, proporre scenari di riduzione (es. ridimensionamento quantitativo, rinuncia a desiderata a bassa priorità, attivazione graduale).

---

## Mappa delle Dipendenze

Visualizzare le dipendenze tra desiderata:

```
DES-001 ──→ DES-003 (prerequisito tecnico)
DES-002 ──→ DES-005 (condivisione infrastruttura)
DES-004 ──→ [Sistema esterno X] (integrazione)
```

Identificare catene critiche di dipendenze che potrebbero creare rischi.

---

## Registro dei Rischi

| ID Rischio | Descrizione | Probabilità | Impatto | Desiderata Coinvolti | Mitigazione |
|-----------|-------------|-------------|---------|---------------------|-------------|
| R-001 | [descrizione] | [A/M/B] | [A/M/B] | DES-xxx | [azione] |

---

## Raccomandazioni

### Raccomandazioni Immediate
Azioni da intraprendere subito (es. richiesta chiarimenti al fornitore, verifica con CONSIP, acquisizione informazioni mancanti).

### Raccomandazioni per l'Appalto Specifico
Come strutturare l'appalto specifico alla luce dell'analisi di fattibilità.

### Raccomandazioni per il Gap Management
Come gestire i desiderata non fattibili o parzialmente fattibili fuori dalla convenzione.

### Piano di Prioritizzazione Suggerito
Se il budget non copre tutti i desiderata fattibili, suggerire una prioritizzazione basata su rapporto valore/costo e criticità.
