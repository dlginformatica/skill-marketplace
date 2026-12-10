# Profilo "Ufficio IT" — procedura di conduzione

Caricare questo file solo quando il profilo è attivo (compilatore = ufficio di gestione
dei sistemi informativi; trattamento che riguarda infrastrutture, posta elettronica,
rete, accessi amministrativi, videosorveglianza; richiesta sulla conservazione dei
log). Il profilo si somma alla Modalità A: le sette fasi restano quelle di SKILL.md.

## Procedura

1. **Fase 0** — crea il fascicolo con `python3 scripts/dpia_tool.py init "<nome>" --profilo it ...`:
   il documento include l'Allegato D (inventario dei log, dal template
   `templates/profilo-it-inventario-log.md`).
2. **Fase 2** — oltre alla tabella dei dati, compila l'inventario: un servizio per riga
   con categoria ammessa (ads, posta, navigazione, videosorveglianza, dossier-sanitario,
   perimetro, nis2, traffico-fornitore, applicativo, sistema, rete, altro), durata in
   giorni (o "indefinita"), possibilità di controllo a distanza, natura di strumento di
   lavoro (art. 4, comma 2), garanzie dell'art. 4 esistenti (accordo, autorizzazione,
   nessuna, non applicabile), norma di settore, ruoli che accedono. Chiedi i servizi a
   blocchi: sistemi e accessi amministrativi; rete e sicurezza; posta e collaborazione;
   applicativi; sicurezza fisica e telefonia.
3. **Verifica** — esegui `python3 scripts/dpia_tool.py log-compliance <inventario o DPIA>.md`
   e incolla la tabella degli esiti di `ESITO_log-compliance.md` nell'Allegato D (il
   testo generato è già privo di riferimenti allo strumento); completa la riga finale
   che collega ogni esito DIFFORME alla misura del piano d'azione 6.1 che lo supera;
   elimina la riga di istruzione fra parentesi quadre del template. Ogni DIFFORME
   diventa una misura del piano e, se incide sulla sicurezza dei dati, entra nella
   valutazione dei rischi (Fase 5); la voce "tracciabilità (log)" della Fase 4 è
   valutata con questi esiti: un log conservato oltre il lecito è una misura che
   genera a sua volta un rischio.
4. **Art. 4 l. 300/1970** — se lo strumento segnala servizi che richiedono le garanzie
   del comma 1, presenta all'utente la bozza `BOZZA_accordo-sindacale-art4.md` (dal
   template `templates/accordo-sindacale-art4.md`) e registra nel piano d'azione
   l'adempimento "accordo sindacale o autorizzazione della sede territoriale
   dell'Ispettorato nazionale del lavoro" come condizione per l'avvio; spiega che il
   testo va negoziato con le rappresentanze e non è un parere legale.
5. **Motivazione** — per ogni esito cita il riferimento verificato di
   `references/06_profilo-it-conservazione-log.md` (estremi completi, non i codici
   B1-B12) e la data di verifica delle fonti; per i log degli accessi al dossier
   sanitario vale il minimo di 24 mesi (B12).

## Regole che il documento deve rispettare

- L'Allegato D riporta la tabella degli esiti per esteso, senza nomi di funzioni o
  file di lavoro (principio 9 di SKILL.md; controllo V-INTERNO).
- Gli esiti DIFFORME e il corpo del documento non si contraddicono: ogni difformità ha
  la misura che la supera nel piano 6.1, oppure una motivazione esplicita.
- Le convenzioni dello strumento (1 mese = 30 giorni, 1 anno = 365 giorni, "24 ore" =
  1 giorno) sono dichiarate nell'esito e vanno mantenute nel documento.
