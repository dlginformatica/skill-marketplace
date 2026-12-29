# 05. Problemi

| Sintomo | Causa e rimedio |
|---|---|
| «contiene già altri file» | Indicare una sottocartella nuova della chiavetta |
| «Impronta diversa da quella attesa» | Scaricamento alterato o rete che modifica i file: cambiare rete e ripetere `crea`. Non usare il file |
| «Scaricamento non riuscito» | Rete o proxy che blocca `downloads.claude.ai` |
| `AVVIA.bat` si chiude o PowerShell rifiuta lo script | Il computer vieta gli script o i programmi da chiavetta: è una scelta dell'amministratore, non aggirarla |
| Windows avvisa di un programma sconosciuto | Controllare con `verifica`; se è integra, il file è quello di Anthropic |
| «montaggio noexec» su Linux | Il sistema non esegue programmi da quel supporto: copiare la cartella sul disco o rimontarla |
| «non contiene Claude Code per …» | Aggiungere quel sistema con `crea --sistemi …` |
| «nessuna risposta da http://127.0.0.1:20128» | OmniRoute è spento o su un'altra porta: `omniroute avvia`, poi `configura --indirizzo` se la porta è diversa |
| «chiave rifiutata» | Chiave sbagliata, revocata o scaduta: crearne un'altra nel pannello |
| Errore 404 da OmniRoute, modello non trovato | Nessun fornitore collegato, oppure nome del modello errato |
| Errori 400 con campi non riconosciuti | Il fornitore non accetta funzioni recenti di Claude Code: provare un altro modello |
| Il modello risponde ma non modifica i file | Non sa usare gli strumenti: sceglierne un altro |
| La conversazione lunga si interrompe | `--contesto` troppo alto per quel modello: abbassarlo con `configura` |
| «Not logged in» | Uso `account`: digitare `/login` |
| «porta già usata» | Un altro OmniRoute è acceso: controllarlo con `omniroute controlla`, o scegliere `--porta` |
| `"protetto": false` | OmniRoute avviato senza protezioni: spegnerlo e avviarlo con lo script |
| npm non riuscito | Leggere le ultime righe mostrate; quasi sempre rete, proxy o spazio insufficiente |
| Password del pannello dimenticata | L'utente segue «Ha dimenticato la password?» nella pagina d'accesso |

Il registro di OmniRoute è `server.log`, nella cartella `.omniroute-usb-pronta`.
