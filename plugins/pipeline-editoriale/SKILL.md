---
name: pipeline-editoriale
description: >-
  Motore editoriale a contratto e gate, configurabile per progetto: da un input grezzo (notizia, insight da call, tesi, caso cliente, documento da produrre) a bozze pronte per la firma umana su più canali o formati, con memoria, performance e loop di qualità. Usare per contenuti ricorrenti o documenti con controllo editoriale — post LinkedIn, newsletter, note, caroselli, reel, WhatsApp, pareri e note tecniche in .md/.pdf — e quando l'utente dice «pipeline editoriale», «content engine», «piano editoriale», «scrivi il post/la newsletter della settimana», «trasforma questa call in un contenuto», «configura la pipeline per il cliente X», «riproponi il contenuto di due mesi fa», «controlla la tipografia del PDF». Vale anche per una sola stazione (discovery, contratto, revisione, adattamento a un canale, anonimizzazione, verifica OCR). Non per testi una tantum senza canale né revisione.
---

# Pipeline editoriale — motore a contratto e gate

Generalizzazione della tavola «La pipeline di scrittura» (StrategyProject, 2026): otto skill in catena, un compito per stazione, contratto di output dichiarato, diritto di fermare tutto, zero pubblicazioni automatiche. Questa skill conserva quel modello e lo estende: gate sul master prima della moltiplicazione, controlli deterministici separati dal giudizio, pantheon di critica a round, instradamento esplicito dei rientri, memoria con soglie, meta-loop di taratura dei parametri, loop tipografico con verifica OCR per i documenti, tracciabilità con hash e ledger. Tutto ciò che è specifico di un progetto vive in `pipeline.config.yaml`; qui vivono solo la topologia e le regole che non cambiano.

## Perché è costruita così

Il collo di bottiglia della scrittura assistita non è produrre testo: è impedire che esca testo indistinguibile da quello di chiunque altro, o che dica cose non sostenibili, o che sveli un cliente. Perciò i gate stanno prima della generazione (aggancio all'attualità, contratto con una tesi contestabile) e dopo (gate sul master, criteri enumerati, firma umana). La generazione in mezzo è la parte facile. Il costo di una bozza sbagliata cresce con il numero di rendering che ne derivano: per questo si giudica il master una volta, prima di confezionarlo dieci volte.

## Avvio: carica o crea la configurazione

1. Cerca `pipeline.config.yaml` nella cartella di progetto indicata dall'utente (o nella cartella corrente). Se esiste: `python scripts/validate_config.py pipeline.config.yaml` e, se valido, procedi. Se non valido, mostra gli errori e correggi con l'utente prima di qualunque stazione: una configurazione incoerente produce contenuti incoerenti.
2. Se non esiste: apri `references/11_onboarding_config.md` ed esegui l'onboarding partendo dal profilo d'esempio più vicino (`assets/pipeline.config.template.yaml` per il dominio content; `assets/pipeline.config.example-document.yaml` per studi professionali con pareri bilingui in PDF e DOCX, dominio mixed): interrogatorio pesato, si chiede solo ciò che cambierebbe il config. In alternativa l'utente può compilare `assets/config-editor.html` nel browser ed esportare il YAML; lo schema `assets/pipeline.config.schema.yaml` è la fonte di verità per entrambe le vie.
3. Dichiara all'utente in una riga: progetto, firmatario, dominio (content/document/mixed), canali attivi, voce di default. Da qui in poi ogni valore numerico o di elenco (limiti, finestre, dosaggio, criteri, esperti) si legge dal config, mai da questo file.

## Le stazioni e l'ordine

Ogni stazione ha un ingresso dichiarato, un'uscita dichiarata e una rotta di fallimento. Nessuna salta il gate successivo; nessuna pubblica. Apri la scheda di riferimento della stazione **prima** di eseguirla: contiene procedura, esempi, regola dura e casi di fallimento.

| N. | Stazione | Ingresso → Uscita | Scheda | Script |
|---|---|---|---|---|
| 01 | Intake e discovery | input grezzo → aggancio verificato («perché ora», fonte, angolo) | `references/01_intake_discovery.md` | — |
| 02 | Contratto editoriale | aggancio → `contract.yaml` completo e contestabile | `references/02_contratto.md` | `run_gate.py` (completezza) |
| 03 | Generazione del master | contratto → `master.md`, una tesi sola, nel canale più profondo | `references/03_generazione.md` | `check_symmetry.py` |
| 04 | Gate sul master + pantheon | master → master approvato (round ≤ `gate_master.pantheon.max_round`) | `references/04_gate_master.md` | `pantheon.py prompts` / `tally` |
| 05 | Rendering per canale | master approvato → un rendering per canale del contratto | `references/05_rendering.md` | `check_rendering.py` |
| 06 | Instradamento e CTA | rendering → decisione CTA/nessuna CTA, dosaggio rispettato | `references/06_instradamento.md` | `check_rendering.py` |
| 07 | Revisione finale e verdetti | rendering → verdetto per rendering, rotta di rientro | `references/07_revisione_finale.md` | `run_gate.py` |
| GF | Gate finale — firma umana | rendering «pronto» → approvato dal `project.owner`, o rimandato | `references/07_revisione_finale.md` §Firma | — |
| 08 | Memoria e performance | approvata → registrazione; +N giorni → metrica; +M giorni → riproponibile | `references/08_memoria_performance.md` | `memory.py` |
| 09 | Sorgente laterale | trascrizioni/board → insight anonimizzati → ingresso 01 | `references/09_sorgente_laterale.md` | `check_anonymization.py` |
| 10 | Meta-loop parametri | ogni K contenuti → proposte di modifica del config, da approvare | `references/10_pantheon_parametri.md` | `memory.py weights/gap`, `pantheon.py tuning-prompts`, `validate_config.py` |
| 12 | Calendario | approvata → coda con slot e SLA della firma; mai pubblicazione | `references/12_calendario.md` | `queue.py` |
| 14 | Stilografia e OCR | rendering documentale → .md pulito, PDF/DOCX verificati a video | `references/14_stilografia_ocr.md` | `check_typography.py`, `render_document.py`, `verify_pdf_ocr.py`, `verify_docx.py` |

Il modello generale e il glossario sono in `references/00_modello.md`; leggilo la prima volta che usi la skill in un progetto, e ogni volta che devi adattare la pipeline a un dominio non editoriale (pareri, capitolati, documentazione tecnica): la topologia non cambia, cambiano i campi del contratto e i rendering.

## Entrare a metà catena

L'utente può chiedere una sola stazione («adatta questo post a WhatsApp», «anonimizza questa call», «verifica il PDF»). Esegui la stazione richiesta, ma verifica prima che l'ingresso rispetti il contratto della stazione: un rendering senza master approvato, un master senza contratto, un contratto senza aggancio. Se manca, dillo e proponi di risalire di una stazione; non ricostruire in silenzio ciò che manca.

## Instradamento dei rientri (non negoziabile)

I verdetti di 04 e 07 tornano alla stazione indicata da `review.verdicts[].route_to` nel config. Corrispondenza fra valori di `route_to` e stazioni: `human_gate` → gate finale (firma), `render` → 05, `generate` → 03, `contract` → 02, `discovery` → 01. Default del template: *lima* → `render`, *riscrivi parzialmente* → `generate`, *riscrivi da capo* → `contract`. Al tetto di `gate_master.pantheon.max_round` senza passaggio, la rotta la decide il criterio irrisolto: tesi, contrasto o conseguenza → 02 (il contratto è sbagliato); aggancio giudicato debole dallo stratega → 01. Un veto di compliance (dato personale, nome non autorizzato) rimanda a 09 se il dato viene dal materiale laterale, altrimenti a 02. Nessun rientro è implicito: ogni verdetto è registrato nel ledger del contenuto con criteri mancanti e rotta; «scartato» (`dropped`) è una decisione del firmatario, non un verdetto.

## Deterministico prima del giudizio

Prima di chiedere un giudizio a un revisore (umano o pantheon) esegui `python scripts/run_gate.py pipeline.config.yaml contents/<id>/ --stage contract|master|full`: valida il config, controlla il contratto (campi, riferimenti al config, contestabilità), il master contro il canale master, la presenza di tutti i rendering previsti, i limiti di canale, i segnali AI misurabili, i segnaposto residui, la tipografia e la fedeltà del PDF, l'anonimizzazione del materiale laterale. Un fallimento meccanico si corregge e si rilancia; il revisore non deve mai spendere attenzione su un conteggio di parole. Gli script stampano PASS/FAIL/WARN; con `--json` restituiscono l'esito per il ledger. Un controllo non eseguibile (strumento assente, denylist assente, PDF mancante) è un FAIL, non un avviso: si installa o si fornisce ciò che manca, oppure il firmatario decide di consegnare senza quel controllo e la decisione va nel ledger. I WARN restano e vanno trascritti nel ledger.

## Regole dure (valgono in ogni progetto, non sono nel config)

- Nessuna generazione senza contratto completo; nessun contratto senza un «perché ora» difendibile quando `intake.why_now_required` è vero.
- Una tesi per contenuto. Le liste simmetriche e i titoli-elenco sono il sintomo di una tesi che non c'è: si torna al contratto, non si lima.
- La tesi deve essere contestabile da qualcuno competente e in buona fede; se nessuno può dissentire, è un'ovvietà e non passa 02.
- La conseguenza è sempre tangibile (uno dei `contract.consequence_types`), mai «è importante».
- Si adatta, non si copia: ogni rendering regge da solo, senza aver letto gli altri.
- La CTA si giustifica in una riga o si omette; il dosaggio del config è un tetto, non un obiettivo.
- Casi cliente e materiale laterale entrano solo dopo `check_anonymization.py` in PASS; i nomi reali sono ammessi solo nel formato ospite con autorizzazione scritta registrata nel contratto.
- La firma è una sola (`project.owner`). La skill produce bozze; l'approvazione e la pubblicazione sono atti umani e restano fuori dal sistema. `calendar.auto_publish` è costante `false`.
- La memoria registra la versione approvata, non la bozza. Si ripropone solo con una cornice di `memory.frames` e dopo che 01 ha cercato sviluppi.
- Memoria (`memory.py`), coda (`queue.py`) e round del pantheon (`pantheon.py`) si scrivono con gli script, non a mano: sono i soli formati che il meta-loop e il calendario sanno leggere.
- Ogni contenuto ha un ledger (`assets/ledger.template.md`): assunzioni, verdetti per round, controlli eseguiti, firma con hash SHA-256 per ogni rendering firmato (`scripts/manifest_hash.py` per le release). Ogni rendering documentale ha l'header (titolo, versione, data, autori, hash, classificazione) e la sua forma canonica `.md`.
- Nessuna fonte, cifra o nome inventati: ciò che non è verificato porta `[FONTE DA VERIFICARE]` e blocca la revisione finale finché non è risolto.
- Niente troncamenti, niente toni promozionali o autocelebrativi nei rendering formali; emoji solo entro `limits.emoji_max` del canale.

## Il pantheon, in breve

Due livelli, entrambi configurati e procedurali. Sul contenuto (stazione 04): `pantheon.py prompts` genera un prompt isolato per ciascun esperto di `gate_master.pantheon.experts` (ruolo, fuoco, soli criteri assegnati, nessun voto altrui); ogni prompt si esegue in un contesto separato — un sub-agente per esperto quando il Task tool è disponibile, altrimenti una conversazione distinta per esperto, mai «tutti gli esperti in un colpo» — e restituisce solo il JSON dei voti; `pantheon.py tally` applica la regola di passaggio, i criteri core e i veti, scrive verdetto e rotta nel ledger dei round. Si ripete finché passa o si esaurisce `max_round`. Sui parametri (stazione 10): ogni `parameters_loop.every_n_contents` contenuti approvati, gli esperti di `parameters_loop.experts` rileggono verdetti, performance e copertura dei pillar e propongono modifiche ai soli percorsi in `tunable`, entro `max_change_per_round`; le proposte passano da `validate_config.py` e dall'approvazione umana prima di entrare nel config. Nessun esperto scrive testo: criticano, votano, motivano.

## Quando il dominio è documentale

Con `project.domain: document` o `mixed`, i «canali» sono formati (`kind: document`, `render.formats` fra quelli dello schema: `md`, `pdf`, `docx`, `html`, `txt`, anche più d'uno dallo stesso `.md`); le consegne sono spesso bilingui, quindi `typography.ocr.languages` elenca tutte le lingue presenti (es. `[ita, eng]`), usate insieme dall'OCR, il contratto conserva la tesi ma i campi `hook_type` e `format_channel` prendono il senso di «apertura» e «formato di consegna», i pillar diventano la tassonomia dei temi, la CTA è quasi sempre `none`. La stazione 14 diventa obbligatoria per ogni rendering: `.md` pulito con `check_typography.py --fix`, PDF prodotto con `render_document.py`, verificato con `verify_pdf_ocr.py`; DOCX verificato con `verify_docx.py` (testo estratto, conversione in PDF con LibreOffice, stessa verifica OCR); in loop fino a PASS o `typography.max_round`. Il `.md` è la fonte di verità del contenuto; il PDF è il rendering al consumatore.

## Consegna di ogni contenuto

Al termine, riporta all'utente in poche righe: identificativo del contenuto, tesi in una frase, rendering prodotti con esito del gate deterministico, verdetto della revisione, CTA scelta o «nessuna», voci del ledger ad alto impatto (fonti da verificare, assunzioni), e che cosa serve dal firmatario. Tono sobrio: nessuna autocelebrazione, nessuna emoji, limiti riconosciuti.

## Test della skill

`references/13_test_harness.md` descrive i prompt di prova e le asserzioni in `evals/evals.json`; le fixture in `evals/fixtures/` mostrano un post che passa e uno che fallisce ogni controllo, un insight grezzo e la sua versione anonimizzata, un documento con difetti tipografici, una nota bilingue e un parere bilingue con header RISERVATO. Dopo ogni modifica agli script, allo schema o ai profili d'esempio, rilancia `python evals/run_regression.py` (62 controlli, tutti in PASS alla release su Linux e su Windows 11): l'esito atteso di ogni riga è scritto nella scheda.
