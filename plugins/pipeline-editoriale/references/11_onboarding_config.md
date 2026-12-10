# 11 — Onboarding: l'interrogatorio che scrive il config

## Scopo

Creare `pipeline.config.yaml` per un nuovo progetto (o aggiornarlo per un cambio di scope) con un interrogatorio pesato: si chiede solo ciò che cambierebbe il config, si propone una risposta consigliata con alternativa, si registra ogni assunzione. Il risultato passa da `validate_config.py` prima di essere consegnato. La pagina `assets/config-editor.html` è la via alternativa o complementare: stesso schema, stessa validazione, nel browser.

## Prima di chiedere

Leggi ciò che c'è: istruzioni globali dell'utente (lingua, riservatezza di default), BRIEF/PLAN del progetto se esistono, testi campione della voce, elenco dei canali già attivi, nomi dei clienti per la denylist. Ciò che trovi non si chiede: si dichiara e si conferma in una riga.

## L'albero delle domande (ordine per guadagno informativo)

1. **Dominio, firmatario, lingue** — `project.domain` (content / document / mixed), `project.owner`, `project.language` (principale) e `project.languages` (tutte quelle di consegna: le consegne bilingui sono la norma nei progetti documentali); `typography.ocr.languages` deve coprirle tutte. Cambia tutto il resto. Consigliato: `content` se la maggior parte delle uscite sono canali social/newsletter; `document` per pareri, relazioni, capitolati; `mixed` solo se entrambe sono ricorrenti.
2. **Canali o formati** — quali, con `kind`, `depth`, limiti e posizione della CTA; per i canali documentali `render.formats` (es. `[pdf, docx]` dallo stesso `.md`), e le deroghe per canale quando servono: `language`, `classification` (es. pareri RISERVATO), `signature_sla_hours` (un parere non ha lo SLA di un post), `performance_metric` (esito del parere, non engagement). Parti dai canali effettivamente usati negli ultimi 60 giorni; per ciascuno chiedi solo i limiti che l'utente conosce, il resto dal template con nota nel ledger. Il canale più profondo diventa il master di default.
3. **Voci** — quante e quali (`voices[]`): registro, tratti distintivi, frasi vietate, campioni approvati. Chiedi due o tre testi che l'utente riconosce come «suoi» e uno che rifiuta: i tratti si estraggono da lì. Una sola voce `default: true`. Se i campioni non ci sono (utente assente), `sample_refs` resta vuoto e `validate_config.py` lo segnala come avviso: la voce è inferita dalla descrizione finché non arrivano i testi — voce del ledger obbligatoria.
4. **Pillar** — i temi presidiati e la quota obiettivo (somma 1). Consigliato: 5–7 pillar; più di 9 non sono presidiabili.
5. **Ingressi** — quali tipi di input arrivano davvero, quali richiedono anonimizzazione, quali fonti per la discovery e con quale peso iniziale.
6. **Contratto** — campi obbligatori, tipi di conseguenza, principi di hook: consigliato mantenere i default della tavola; si cambiano solo nel dominio documentale (vedi scheda 02).
7. **Instradamento** — destinazioni (strumenti, diagnostici, call, pagine) con `url` della pagina specifica (senza url il gate segnala link segnaposto) e la condizione di pertinenza; dosaggio come tetto per finestra: consigliato 5/3/1/1 su 7 giorni per chi pubblica quasi ogni giorno; per cadenze basse allungare `window_days` (es. 30 giorni per una newsletter mensile più qualche post) invece di ridurre i numeri sotto 1.
8. **Revisione e gate** — criteri (default: i nove della tavola), soglie, verdetti con rotte; esperti del pantheon con fuoco e veto (default: stratega con veto, editor di voce, lettore-tipo descritto dall'utente, compliance con veto); `max_round` (consigliato 3).
9. **Memoria e performance** — metrica del canale principale e soglie numeriche (chiedi i valori medi degli ultimi mesi: `medium` ≈ mediana, `high` ≈ terzo quartile); se lo storico non c'è, usa soglie provvisorie e registra nel ledger «da tarare dopo N contenuti» (il meta-loop le riproporrà); giorni di rilevazione, riproponibilità, frequenza della gap analysis, cornici ammesse — le cornici vanno riscritte nel registro della voce (quelle del template sono in prima persona: per una voce istituzionale «la previsione si è confermata», «si è confermata in parte», «è andata diversamente»).
10. **Sorgente laterale** — attiva? quali input, quali entità da rimuovere, dove sta la denylist. Se attiva, il tipo di ingresso alimentato deve avere `requires_anonymization: true`.
11. **Calendario** — slot per canale (settimanali con `weekday` o mensili con `day_of_month`), SLA della firma in ore (consigliato 48; per canale con `channels[].signature_sla_hours`), file della coda.
12. **Meta-loop** — ogni quanti contenuti (consigliato 10), esperti, parametri tunable, variazione massima (consigliato 0.2).
13. **Tipografia e OCR** — attiva per i rendering documentali; stile delle virgolette (italiano: caporali «»), trattino (en dash), lingue OCR (tutte quelle di consegna, usate insieme), dpi, similarità minima (consigliato 0.97), round massimi (3).
14. **Tracciabilità** — versioning, hash, ledger, header obbligatorio: consigliato tutto attivo; classificazione di default (USO INTERNO).

Ogni domanda: spiega in una riga l'effetto sul risultato, proponi la consigliata con un'alternativa reale, accetta «non so» scegliendo la consigliata e registrandola in `project.ledger` (nodo → assunzione → perché → come annullarla): è un campo dello schema, non un commento, così sopravvive anche all'editor HTML, che riscrive il YAML senza commenti.

## Chiusura

1. Scrivi il YAML partendo dal profilo d'esempio più vicino — `assets/pipeline.config.template.yaml` (content) o `assets/pipeline.config.example-document.yaml` (mixed: newsletter mensile, post aziendali, pareri bilingui PDF+DOCX) — sostituendo ogni valore del profilo d'esempio (nessun residuo di StrategyProject in un config di un altro progetto: verifica con una ricerca del nome).
2. `python scripts/validate_config.py pipeline.config.yaml`: correggi finché è VALIDO.
3. Mostra all'utente la sintesi in dieci righe (progetto, firmatario, dominio, canali, voci, pillar, dosaggio, SLA, tipografia) e le assunzioni del ledger ad alto impatto (soglie di performance stimate, limiti di canale presi dal template).
4. Salva nella cartella di progetto (`project.project_folder`). Prima di ogni modifica successiva (ritarature del meta-loop, cambi di scope): `python scripts/validate_config.py pipeline.config.yaml --archive "<motivo>"` copia la versione corrente in `config-history/<data>-<motivo>.yaml`; mai sovrascrivere un config esistente senza archivio.

## Aggiornare un config esistente

Non si riparte da zero: si archivia la versione corrente (`validate_config.py --archive`), si chiede solo il delta (nuovo canale, nuova voce, nuovo cliente in denylist, nuova destinazione), si applica, si valida.

## Uso della pagina HTML

Apri `assets/config-editor.html` nel browser (nessuna connessione richiesta: la libreria YAML è inclusa). «Carica profilo d'esempio» mostra il template; «Nuovo vuoto» parte dallo schema; il form è generato dallo schema e il YAML a destra si aggiorna a ogni modifica; «Valida» replica i controlli dello script; «Scarica» produce `pipeline.config.yaml`. Dopo il download, lancia comunque `validate_config.py`: la validazione nel browser è un sottoinsieme (schema e coerenza principali), quella dello script è completa e fa fede. L'editor riscrive il YAML senza i commenti del template: le assunzioni vanno in `project.ledger`, non nei commenti. Se lo schema cambia, rigenera la pagina con `python scripts/build_config_editor.py`.
