IDENTITÀ: handoff v2.1.0 — codice 4E4660 — gate 2026-12-07

<!-- TEMPLATE handoff — skill v2.1.0.
     Modalità RAPIDA: L0 + sezioni 4, 5, 8, 13, 14 (numeri invariati, le altre si omettono).
     Modalità COMPLETA: L0 + sezioni 1-14.
     Sostituire OGNI segnaposto tra parentesi quadre; rimuovere questo commento. -->

> Scritto il [YYYY-MM-DD HH:MM] Europe/Rome. Ogni affermazione era vera in quel momento ma può essere cambiata: verifica lo stato (rami, PR, issue, file, installazioni) prima di agire.

<!-- ============ L0 — BLOCCO DI RIPRESA (leggi SEMPRE questo per primo) ============ -->
```yaml
handoff:
  modalita: "rapida | completa"
  versione_skill: 2.1.0
  progetto: "[nome simbolico]"
  data: "[YYYY-MM-DD HH:MM] Europe/Rome"
  classificazione: USO INTERNO
  stato: "[una riga]"
  prossimo_passo: "[una riga]"
  esecutore: "agente | RICHIEDE UTENTE"
  blocker: "[n] — [sintesi, oppure: nessuno]"
  focus_prossima_sessione: "[una riga]"
  persistenza: "cartella di progetto | NON PERSISTITO (solo allegato in chat)"
  fatti_volatili_da_ricontrollare:   # contro la staleness (D): un timestamp non basta
    - "[fatto volatile] — riverifica: [come]"
  protocollo_ripresa: "1) leggi L0; 2) riverifica i fatti volatili; 3) riepiloga all'utente in due righe e chiedi conferma (R8.2); 4) solo allora esegui il prossimo passo"
  come_leggere: "L0 sempre; L1 per agire; L2 solo se serve"
```
<!-- ================================================================================ -->

# Handoff — [Nome simbolico progetto]

**Autore (agente uscente):** [modello/sessione]

## 1. Obiettivo del lavoro  `[L1]`

[Una o due frasi: il risultato finale atteso. Non la cronaca.]

## 2. Modello mentale, DoD, invarianti, mappa difetto→principio  `[L1]`  <!-- F -->

**Modello mentale:** [1-3 frasi sull'astrazione centrale.]
**Definition of Done:**
- [criterio osservabile di "finito"]
**Invarianti (sempre veri; violarli = errore):**
- [vincolo]
**Mappa difetto→principio** (una riga ciascuna):
- [regola/principio] ← [difetto o esigenza che l'ha generato]

## 3. Continuità collaborativa  `[L1]`  <!-- G: anti-ricicli -->

**Stile di collaborazione / meta-preferenze**  `[osservata in questa sessione — confermare con l'utente]`
- [come l'utente vuole lavorare: proattività, concisione, asticella qualità]

**Decisioni chiuse — NON riaprire** (riaprire solo con un motivo nuovo dichiarato)
- [questione] → **DECISO dall'utente:** [esito] ([data])
  <!-- facoltativo, solo se esiste una condizione concreta: — **rivedere se:** condizione verificabile -->

## 4. Stato attuale  `[L1]`

**Completato:** [milestone — rif. assoluto/URL]
**In corso:** [cosa è a metà, dove — assoluto]
**Non iniziato:** [cosa resta, per priorità]

## 5. Prossimo passo immediato  `[L1]`

> **Azione:** [una sola azione concreta]
> **Esecutore:** [agente] / [RICHIEDE UTENTE]
> **Criterio di completamento:** [osservabile]
> **Criterio di fallimento:** [osservabile → piano B]

## 6. Correzioni e vicoli ciechi  `[L1]`  <!-- D -->

**Fatti corretti** (vecchio → nuovo, MAI ripetere il vecchio come valido)
- [errato] → [corretto] (il [data], perché [motivo])
**Vicoli ciechi / approcci abbandonati** (non ritentare)
- [approccio] — abbandonato perché [motivo]
**Assunzioni rivelatesi false**
- [assunzione] → smentita da [evidenza]

[Se nulla: "Nessuna correzione o vicolo cieco rilevante".]

## 7. Blocker e ipotesi da validare  `[L1]`

**Blocker** (R2.4)
- **Blocker:** [descrizione] — Opzione A: [opzione] — Opzione B: [opzione] — Raccomandazione: [quale e perché] — Costo della scelta sbagliata: [conseguenza]
**Ipotesi da validare** (F)
- **Ipotesi:** [affermazione] — **come testarla:** [azione/osservazione]

[Se nulla: "Nessun blocker; nessuna ipotesi aperta".]

## 8. Contesto minimo / non ricaricare  `[L1]`  <!-- E -->

**Da aprire (solo questi):** [percorso assoluto] — [perché]
**Da NON rileggere:** l'intera conversazione; [file/artefatto [SUPERATO]] — [motivo]

## 9. Decisioni e razionale  `[L2]`

| Decisione | Razionale | Quando |
|-----------|-----------|--------|
| [scelta]  | [perché]  | [data] |

## 10. Note d'ambiente (gotcha tecnici)  `[L2]`

- [strumento/comportamento] → [soluzione]   [Se nessuno: "Nessun gotcha rilevante".]

## 11. Contesto Cowork  `[L2]`

- **Cartella:** [assoluto, o "nessuna cartella collegata"]
- **MCP / connettori in uso:** [nome — a cosa serve qui]
- **Artifact:** [titolo — URL o percorso]
- **Scheduled task:** [ID — cadenza — scopo]
- **Skill caricate:** [elenco]

## 12. Artefatti di riferimento  `[L2]`

[Percorsi ASSOLUTI o URL, mai contenuto ricopiato. Tag [verificato]/[assunto].]

- BRIEF / PLAN / deliverable / commit: [assoluti o URL]
- Regole committente (se citate per sigla): [assoluto di CLAUDE.md]

## 13. Skill suggerite per continuare  `[L2]`

| Skill | Perché invocarla ora |
|-------|----------------------|
| `[nome-skill]` | [motivo] |

## 14. Note critiche / assunzioni fragili  `[L2]`

[Almeno un punto (R5.3): assunzioni fragili e scelte dell'agente non confermate
dall'utente. Solo se ricorrono: esito dell'autoupdate diverso da INVARIATO; avvisi
del validatore lasciati aperti, con il motivo. Non riportare esiti regolari
(INVARIATO, VALIDO) né l'elenco delle sezioni omesse.]

---

*Generato dalla skill `handoff` v2.1.0. R7 (GDPR): nessun dato personale. Documento
unico e vivo: aggiornare questo file (archiviando prima la copia), non crearne di nuovi.*
