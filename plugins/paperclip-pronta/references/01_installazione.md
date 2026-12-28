# 01. Installazione, avvio, dati

## Che cosa fa lo script

`prepara` installa `paperclipai` 2026.1221.0 e le sue dipendenze (circa 885 pacchetti) nelle versioni fissate in `dati/package-lock.json`; npm confronta l'impronta di ogni pacchetto scaricato. Al 28 dicembre 2026 npm segnala 8 vulnerabilità note nelle dipendenze (3 medie, 5 alte), senza una correzione proposta che non sia tornare a una versione vecchia. Durante l'installazione alcuni pacchetti eseguono i propri script (base dati inclusa, esbuild, strumenti degli agenti): è il funzionamento normale di npm, ma è codice di terzi.

| Dove | Che cosa |
|---|---|
| `~/.paperclip-pronta/programma` | Il programma, circa 4 GB |
| `~/.paperclip-pronta/node` | Node.js privato, solo con `--con-node` |
| `~/.paperclip-pronta/dati` | Aziende, base dati, chiave dei segreti, copie |
| `~/.paperclip-pronta/server.log` | Registro dell'ultimo avvio |

`PAPERCLIP_PRONTA_HOME` cambia la cartella. L'installazione è separata da un eventuale Paperclip dell'utente in `~/.paperclip`, che non viene toccato.

## Avvio

- Altra porta: `avvia --porta 3200`.
- Telemetria: Paperclip la tiene accesa per impostazione predefinita; lo script la spegne con `PAPERCLIP_TELEMETRY_DISABLED=1` e `DO_NOT_TRACK=1`. Chi avvia Paperclip in altro modo deve impostarle da sé.
- Su Linux non funziona da amministratore (root): la base dati inclusa lo rifiuta.
- Il server resta acceso dopo la conversazione, non dopo il riavvio del computer.

## Usare un Paperclip esistente

Imposta `PAPERCLIP_API_URL`. Se richiede l'accesso, l'utente crea una chiave nel pannello e la mette lui stesso in `PAPERCLIP_API_KEY`. Serve comunque `prepara`, perché i comandi usano il programma installato. Se le versioni differiscono, alcuni comandi possono non corrispondere: confronta `cli -- health` con `stato`.

## Copie e ripristino

`cli -- db:backup` salva la base dati compressa in `dati/instances/default/data/backups`. Non comprende i file allegati né la chiave dei segreti: per una copia completa ferma il server e copia tutta la cartella `dati`. Trattala come riservata.

## Aprirlo ad altre persone

La modalità locale non ha accesso con password. Per la rete servono la modalità `authenticated`, un indirizzo HTTPS e account veri: è un'installazione da server, da fare con la guida ufficiale (`docs/deploy/` del repository), non con questo script. Non proporre di cambiare solo l'indirizzo d'ascolto.

## Aggiornare o togliere

Non usare `update`: la versione è bloccata e si aggiorna con una nuova versione di questa skill. Prima di aggiornare fai una copia di `dati`, perché la nuova versione può modificare la base dati senza ritorno.
Per togliere tutto: `ferma`, copia ciò che serve, poi l'utente cancella `~/.paperclip-pronta`. La cancellazione elimina anche le aziende: chiedi conferma.
