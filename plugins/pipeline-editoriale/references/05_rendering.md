# 05 — Rendering per canale o formato

## Scopo

Stessa tesi, confezioni diverse. Ogni rendering è scritto per il suo canale (`channels[]` del config: `kind`, `depth`, `structure`, `limits`, `rules`, `cta_position`, `voice`) e regge da solo, senza che il lettore abbia visto gli altri. Il master approvato è la fonte; i rendering non aggiungono tesi, evidenze o cifre che il master non ha.

## Ingresso

Master in stato `gate_master_passed`; l'elenco dei rendering dal contratto (`fields.format_channel.renderings`).

## Procedura per ogni canale

1. **Leggi il canale nel config**: `depth` dice quanto del master può entrare (1 = una frase o una domanda, 5 = tutto e di più); `structure` è la sequenza attesa; `limits` sono vincoli meccanici; `rules` sono vincoli testuali; `voice` può differire dal master (es. voce istituzionale sul canale aziendale: si riscrive nella voce, non si «traduce»).
2. **Riduci per profondità, non per taglio.** Un canale a profondità 1 non è il master accorciato: è la tesi in forma nativa del canale (una domanda su WhatsApp aperto, una frase che regge senza contesto sulla quote card, un teaser con link su Substack Note).
3. **Segui la struttura del canale**, non quella del master. Il carosello procede per slide con un concetto ciascuna; il reel è parlato, con i tempi indicati; il post LinkedIn apre con l'hook e chiude in un colpo.
4. **Posiziona la CTA come richiede `cta_position`**: `first_comment` → il corpo non contiene link, il primo commento sì (file `renderings/<channel>.comment.md`); `body_end` → una sola CTA in fondo; `link_is_cta` → il link è la CTA, nient'altro; `none` → nessun invito, nessun link. La decisione se la CTA ci sia è di 06; qui si rispetta la forma.
5. **Esegui i controlli**: `python scripts/check_rendering.py pipeline.config.yaml <channel_id> renderings/<channel_id>.md [--cta-comment …]` e `check_symmetry.py`. Correggi ogni FAIL.
6. **Se il canale è documentale** (`kind: document` o `render` presente): produci il `.md` canonico con header (sei campi; classificazione uguale a `channels[].classification` o, in mancanza, a `project.classification`: il gate la confronta se `traceability.header_required`), poi passa per la stazione 14 (tipografia, rendering, OCR) prima di 06.
7. Salva `renderings/<channel_id>.md`; stato del contratto: `rendered` quando tutti i rendering previsti esistono.

## Canale master e rendering

Il master è scritto nel canale `format_channel.master`. Se quel canale è anche un'uscita (quasi sempre: il post LinkedIn è master e rendering), va elencato anche in `format_channel.renderings`, e `renderings/<canale>.md` è la versione da pubblicare (di norma identica al master approvato, più il primo commento se `cta_position: first_comment`). Se il master serve solo da fonte (es. newsletter mai pubblicata), non si elenca e `run_gate.py` lo controlla comunque contro i limiti del suo canale. Un canale documentale con `render.formats: [pdf, docx]` produce, dallo stesso `.md`, tutti i formati elencati, ciascuno verificato.

## Convenzioni dei file

- `renderings/<channel_id>.md` — il rendering (per reel: lo script parlato con i tempi in testa alle sezioni; per carosello: slide separate da `---` o intestazioni `## Slide N`; per quote card: la frase, poi una riga `CAPTION:` e la caption).
- `renderings/<channel_id>.comment.md` — il primo commento, se `cta_position: first_comment`.
- `renderings/<channel_id>.pdf|.docx` — il rendering documentale, accanto al `.md` canonico. Il PDF è verificato con OCR e il DOCX con `verify_docx.py` (struttura, testo, conversione in PDF e OCR), entrambi dalla scheda 14 e da `run_gate.py`.
- Per le quote card `lines_max` conta solo le righe prima di `CAPTION:`; `caption_lines_max` quelle dopo. Per i reel la durata è stimata dalle parole (circa 2,4 parole al secondo) ed è un avviso: il cronometro fa fede.

## Uscita

Un file per canale, ciascuno in PASS ai controlli deterministici.

## Regola dura

Non si copia tra canali. Si adatta, o non si pubblica su quel canale. Un rendering che è il master incollato con un taglio fallisce il criterio «voce» del canale anche se passa i conteggi.

## Fallimento e rotta

- Limiti non rispettati dopo due riscritture → il canale non è adatto a questa tesi: si toglie dal contratto con nota nel ledger, non si forza.
- Il rendering ha bisogno di un'evidenza che il master non ha → torna a 03 (il master era incompleto), non si inventa qui.
- Voce di canale diversa dal master e il testo suona «tradotto» → riscrivere dal contratto nella voce del canale.

## Nel dominio documentale

I «canali» sono formati: `md` (canonico), `pdf`, `docx`. La profondità è la stessa per tutti; cambia la resa. Ogni formato non-md ha il suo `.md` con la stessa radice (forma canonica): il contenuto è identico, le differenze sono solo di rendering, verificate in 14.
