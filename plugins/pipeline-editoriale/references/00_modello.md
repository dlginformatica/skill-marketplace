# 00 — Il modello generalizzato e il glossario

## Che cosa generalizza questa skill

La tavola di origine descrive un caso: una pratica di consulenza che pubblica su dieci canali con una sola firma. Spogliata del dominio, descrive una **pipeline generativa a contratto e gate**:

```
01 intake tipizzato → aggancio verificato → 02 CONTRATTO → 03 master → 04 GATE sul master (pantheon)
→ 05 rendering multipli [→ 14 tipografia + OCR se documentale] → 06 instradamento (CTA, dosaggio)
→ 07 REVISIONE contro criteri enumerati → GF FIRMA umana → 12 calendario (coda, SLA; mai pubblicazione)
→ 08 memoria e performance → torna a 01
     ↑ 09 sorgente laterale (lavoro reale, anonimizzato e verificato) → 01
     ↑ 10 meta-loop dei parametri (ogni K contenuti, proposte approvate) → config
```

Le lettere maiuscole sono i gate: possono rimandare tutto indietro. Le stazioni sono funzioni pure rispetto al config: lo stesso orchestratore, con un altro `pipeline.config.yaml`, produce pareri legali in PDF invece di post LinkedIn.

## I sei principi trasferibili

1. **Nessuna generazione senza contratto.** Il contratto è un oggetto (YAML), non un'intenzione: campi obbligatori, tesi contestabile, conseguenza tangibile, formato e canale decisi prima della prima riga.
2. **Una tesi per artefatto.** Un contenuto che dice due cose non ne dice nessuna; una lista simmetrica è quasi sempre il sintomo di una tesi mancante.
3. **La conseguenza è tangibile.** Costo, rischio, spreco, leva, vantaggio: qualcosa che il lettore può perdere o guadagnare. «È importante» non è una conseguenza.
4. **Adattare, non copiare.** Ogni rendering regge da solo, con la struttura del suo canale; la tesi è la stessa, la confezione no.
5. **Ogni azione richiesta al lettore si giustifica o si omette.** La CTA che ha bisogno di una spiegazione non è pertinente.
6. **L'umano è l'unica firma; l'approvato è l'unica memoria.** Il sistema produce bozze; la versione ufficiale è quella che il firmatario pubblica, e solo quella entra in memoria.

## Che cosa aggiunge la generalizzazione

| Aggiunta | Perché | Dove |
|---|---|---|
| Gate sul master prima del fan-out | una bozza debole moltiplicata per dieci canali costa dieci volte | 04 |
| Instradamento esplicito dei verdetti | «riscrivi da capo» deve sapere dove tornare | 07, config `review.verdicts[].route_to` |
| Controlli deterministici separati dal giudizio | conteggi, link, emoji, frasi vietate non meritano attenzione umana | scripts/ |
| Pantheon a doppio livello | critica a round sul contenuto; taratura periodica dei parametri | 04, 10 |
| Soglie di performance dichiarate | «alta/media/bassa» a occhio non retroagisce su nulla | 08, config `memory.performance` |
| Parametri nel config | finestre, dosaggio, limiti di canale invecchiano: si aggiornano senza toccare le istruzioni | config |
| Anonimizzazione verificata | una promessa non è un controllo (R7) | 09, `check_anonymization.py` |
| Ledger, versioning, hash, header | il perché delle scelte deve sopravvivere alla sessione | ogni contenuto |
| Calendario con SLA della firma | il firmatario unico è anche il collo di bottiglia: va misurato, non ignorato | 12 |
| Loop stilografico con OCR | un PDF può tradire il suo .md (glifi, font, tagli): si verifica ciò che si vede | 14 |
| Harness di test | una skill senza prova regredisce in silenzio | evals/ |

## Adattamento a un dominio non editoriale

| Elemento | Dominio content | Dominio document (parere, relazione, capitolato) |
|---|---|---|
| Ingresso | notizia, insight, tesi grezza, caso | quesito, fascicolo, norma sopravvenuta, richiesta del cliente |
| «Perché ora» | attualità, finestra di giorni | scadenza, novità normativa, decisione da prendere |
| Tesi | posizione contestabile | conclusione motivata, contestabile da controparte |
| Contrasto | equivoco smontato | orientamento contrario, interpretazione alternativa |
| Frizione | il lettore si sente capito | il decisore vede il proprio rischio |
| Conseguenza | costo, rischio, leva | esposizione, termine, sanzione, opportunità |
| Hook | principio (dolore, dissonanza…) | apertura: quesito e risposta breve in testa |
| Canali | post, newsletter, reel… | `kind: document`, formati md/pdf/docx |
| CTA | strumento, call, iscrizione | quasi sempre `none`; al più «decisione richiesta» |
| Pillar | temi editoriali | tassonomia delle materie |
| Revisione | nove criteri | stessi criteri più fact-check delle fonti (R5.2, R6) |
| Stazione 14 | facoltativa | obbligatoria |

## Nota sui riferimenti «R»

Nelle schede e negli script compaiono richiami come R3.7, R5.2, R6, R7: sono le regole delle istruzioni operative del committente di questa skill (versioning e forma canonica, quality gate, citazioni, riservatezza). La skill le incorpora nelle proprie regole dure e funziona anche dove quelle istruzioni non sono caricate; il richiamo serve a chi le usa per ritrovare la fonte.

## Glossario

- **Aggancio**: la ragione verificabile per cui il contenuto esce ora (fonte, data, angolo).
- **Contratto**: `contract.yaml` di un contenuto; i campi in `contract.required_fields`.
- **Master**: il testo nel canale più profondo previsto dal contratto; da esso derivano i rendering.
- **Rendering**: la versione per un canale/formato; un file `renderings/<channel_id>.md` (più `.pdf`/`.docx` se documentale).
- **Gate**: punto in cui un contenuto può essere rimandato indietro; 02, 04, 07, GF.
- **Verdetto**: uno di `review.verdicts[].id`; determina la rotta di rientro.
- **Pantheon**: insieme di esperti configurati che criticano (04) o tarano (10); non scrivono.
- **Ledger**: registro per contenuto di assunzioni, verdetti, controlli, firma.
- **Pillar**: tema presidiato, con quota obiettivo; base della gap analysis.
- **Cornice**: la formula ammessa per riproporre un contenuto («ci avevo preso», …).
- **Forma canonica**: il `.md` di ogni rendering documentale; il PDF/DOCX è il rendering al consumatore.
- **Gate deterministico**: `run_gate.py`, l'insieme dei controlli meccanici che precede ogni giudizio.
