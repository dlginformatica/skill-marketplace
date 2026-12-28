# 08. Problemi

| Segnale | Causa e rimedio |
|---|---|
| `prepara` chiede Node.js | Con un Node.js più vecchio ripeti con `--con-node`; se manca, l'utente lo installa da nodejs.org |
| npm si interrompe | Rete o proxy: ripeti, riprende da capo in modo pulito. Se cita «unsafe permissions», usa lo script e non npm a mano: imposta i permessi richiesti |
| «non parte come amministratore (root)» | Esegui con un utente normale; in un contenitore creane uno |
| «risponde già un altro server» | È un Paperclip dell'utente: chiedi quale usare; `--porta` oppure `PAPERCLIP_API_URL` |
| Avvio non riuscito | Leggi la fine di `server.log`; spesso la porta è occupata o manca spazio |
| Codice 3 | Non è un errore: manca il sì dell'utente |
| «Company ID is required» | Ci sono più aziende: aggiungi `-C AZIENDA` |
| Errore 422 | Dati non validi: rileggi `--help` e il messaggio; gli identificativi sono UUID |
| Errore 401 o 403 | Mancano i permessi: di' quale azione è bloccata e chi può farla; non cercare altre strade |
| 403 `cloud_managed` | L'istanza è gestita da un fornitore: l'importazione è disattivata |
| 500 su `teams` | Catalogo assente in questa versione: capitolo 06 |
| L'agente fallisce con «must not be group- or world-writable» | Programma installato a mano con permessi aperti al gruppo: reinstalla con lo script, che li imposta |
| `run list` mostra `failed` | Quasi sempre manca l'accesso al modello: l'utente lo configura nel pannello. Intanto metti in pausa l'agente |
| L'agente non parte | Accesso al modello mancante, pausa, budget, approvazione; poi `cli -- run list` e `run log` |
| La spesa resta a zero | L'agente usa un abbonamento: il budget non lo misura |
| `doctor` segnala la porta occupata | Normale a server acceso |

Se il problema resta, riporta all'utente il messaggio esatto e che cosa hai provato. Non cancellare la cartella dei dati per «ripartire».
