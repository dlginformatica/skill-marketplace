# Template Report di Analisi del Capitolato

## Struttura del Report

Il Report di Analisi deve seguire questa struttura standardizzata. Ogni sezione deve essere compilata con le informazioni estratte dal capitolato. Se un'informazione non è presente nel capitolato, indicare esplicitamente "Non specificato nel capitolato" anziché omettere la voce.

---

## Intestazione

```
═══════════════════════════════════════════════════════════
         REPORT DI ANALISI DEL CAPITOLATO TECNICO
═══════════════════════════════════════════════════════════

Convenzione:     [Denominazione completa]
Codice:          [Codice identificativo CONSIP]
Data Analisi:    [data]
Analista:        Claude AI - Assistente Appalti CONSIP
Versione Report: 1.0
═══════════════════════════════════════════════════════════
```

---

## Sezione A: Identificazione della Convenzione

### Dati Generali
| Campo | Valore |
|-------|--------|
| Denominazione | [nome convenzione] |
| Codice CONSIP | [codice] |
| Stazione Appaltante | CONSIP S.p.A. |
| Base Giuridica | [riferimento normativo] |
| Data Stipula | [data] |
| Durata Convenzione | [mesi/anni] |
| Scadenza per Adesione | [data] |
| Importo Massimale Complessivo | [€] |

### Lotti
Per ciascun lotto:
| Lotto | Descrizione | Aggiudicatario | RTI | Importo Massimale |
|-------|-------------|----------------|-----|-------------------|
| 1 | [descrizione] | [fornitore] | [sì/no, composizione] | [€] |

### Ambito Territoriale
Dettagliare la copertura territoriale per ciascun lotto, se differenziata.

---

## Sezione B: Oggetto e Ambito

### Descrizione dell'Oggetto
Descrizione completa dell'oggetto della convenzione in forma narrativa, riportando fedelmente la formulazione del capitolato.

### Perimetro di Applicazione
Dettaglio di cosa rientra e cosa non rientra nella convenzione.

### Amministrazioni Destinatarie
Tipologie di Amministrazioni che possono aderire (tutte le PA, solo PA centrali, specifiche categorie).

### Esclusioni Esplicite
Elenco puntuale di ciò che il capitolato esplicitamente esclude dalla convenzione.

---

## Sezione C: Caratteristiche Tecniche

### Requisiti Minimi Obbligatori
Per ciascun requisito minimo:
```
ID Requisito: [codice dal capitolato]
Descrizione:  [testo completo del requisito]
Tipo:         [funzionale / prestazionale / di conformità]
Verifica:     [come viene verificato il soddisfacimento]
```

### Requisiti Migliorativi
Per ciascun requisito migliorativo offerto in fase di gara:
```
ID Requisito: [codice]
Descrizione:  [testo]
Punteggio:    [peso nella valutazione di gara]
Offerta:      [cosa ha offerto l'aggiudicatario]
```

### Standard e Certificazioni
Elenco degli standard tecnici e delle certificazioni richieste/offerte.

### Architettura di Riferimento
Descrizione dell'architettura tecnologica prevista dalla convenzione. Se il capitolato include diagrammi architetturali, descriverli testualmente.

---

## Sezione D: Catalogo Servizi/Prodotti

### Mappa dei Servizi
Per ciascun servizio/prodotto nel catalogo:
```
Codice Servizio:  [codice]
Nome:             [denominazione]
Categoria:        [categoria di appartenenza]
Descrizione:      [descrizione dettagliata]
Unità di Misura:  [come viene misurato/conteggiato]
Quantità Minima:  [per singolo ordine]
Quantità Massima: [per singolo ordine]
Modalità:         [on-site / remoto / misto]
Opzioni:          [configurazioni disponibili]
```

### Matrice Servizi-Funzionalità
Tabella che mappa i servizi del catalogo alle funzionalità che erogano.

---

## Sezione E: Modello di Erogazione

### Processo di Erogazione
Descrizione del flusso di erogazione dalla richiesta alla chiusura, inclusi:
- Fasi del processo
- Tempi previsti per ciascuna fase
- Attori coinvolti
- Punti di controllo

### Tempi di Attivazione
| Servizio/Prodotto | Tempo di Attivazione | Note |
|-------------------|---------------------|------|
| [nome] | [giorni/ore] | [condizioni] |

### Struttura Organizzativa del Fornitore
Ruoli previsti dal capitolato nella struttura organizzativa del fornitore (responsabile del servizio, project manager, team leader, figure tecniche).

### Escalation
Livelli di escalation previsti e relativi tempi di risposta.

---

## Sezione F: Struttura Economica

### Listino Prezzi
| Codice | Descrizione | UdM | Prezzo Unitario (IVA esclusa) | Note |
|--------|-------------|-----|-------------------------------|------|
| [cod] | [descrizione] | [unità] | € [prezzo] | [condizioni] |

### Modalità di Calcolo
Descrizione delle regole per il calcolo dei corrispettivi, inclusi eventuali meccanismi di sconto volume, fascie di prezzo, o formule di calcolo.

### Condizioni Economiche Particolari
Eventuali sconti, condizioni agevolate, meccanismi di indicizzazione o revisione prezzi.

### Modalità di Pagamento
Termini di pagamento, modalità di fatturazione, documenti richiesti per il pagamento.

---

## Sezione G: Penali e SLA

### Tabella SLA
| ID SLA | Descrizione | Metrica | Soglia | Periodo Misurazione |
|--------|-------------|---------|--------|-------------------|
| [id] | [descrizione] | [come si misura] | [valore soglia] | [frequenza] |

### Tabella Penali
| Violazione | Penale | Modalità Calcolo | Tetto Massimo |
|-----------|--------|-----------------|---------------|
| [SLA violato] | [importo/percentuale] | [formula] | [limite] |

### Monitoraggio
Strumenti e procedure di monitoraggio degli SLA previsti dal capitolato.

### Rendicontazione
Frequenza, formato e contenuto dei report di rendicontazione.

---

## Sezione H: Clausole Contrattuali Rilevanti

Per ciascuna clausola rilevante, riportare:
- Riferimento (articolo/paragrafo del capitolato)
- Contenuto sintetico
- Implicazioni per l'Amministrazione aderente
- Eventuali attenzioni/criticità

Clausole da analizzare obbligatoriamente:
- Recesso e risoluzione
- Riservatezza e NDA
- Protezione dati personali (GDPR - ruoli, responsabilità, misure)
- Proprietà intellettuale dei deliverable
- Subappalto (limiti, condizioni)
- Garanzia definitiva
- Assicurazione
- Clausole sociali
- Trasparenza e anticorruzione

---

## Sezione I: Documentazione e Normativa

### Allegati al Capitolato
| Allegato | Titolo | Contenuto Sintetico |
|---------|--------|-------------------|
| [id] | [titolo] | [descrizione] |

### Normativa di Riferimento
Elenco della normativa citata nel capitolato, organizzata per categoria (appalti, settoriale, sicurezza, privacy).

### Template e Modelli Forniti
Elenco dei modelli/template forniti da CONSIP per l'adesione.

---

## Executive Summary

Al termine dell'analisi, produrre un sommario esecutivo di massimo 2 pagine che includa:

1. **Sintesi della Convenzione**: cosa offre, a chi si rivolge, con quali modalità
2. **Punti di Forza**: aspetti particolarmente vantaggiosi della convenzione
3. **Criticità**: aspetti potenzialmente problematici o limitanti
4. **Opportunità per l'Amministrazione**: come l'Amministrazione può trarre il massimo vantaggio
5. **Raccomandazioni**: suggerimenti per l'adesione e la personalizzazione
6. **Elementi di Attenzione**: aspetti che richiedono particolare cautela nella fase di appalto specifico
