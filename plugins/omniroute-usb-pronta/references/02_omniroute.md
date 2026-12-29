# 02. OmniRoute sul computer

OmniRoute è un programma libero che offre un solo indirizzo a Claude Code e inoltra le richieste ai fornitori collegati, passando al successivo se uno non risponde. Qui si usa la versione 3.8.56.

## Installare e avviare

```
python scripts/chiavetta.py omniroute prepara
python scripts/chiavetta.py omniroute avvia
```

L'installazione scarica circa 3 GB da npm, senza eseguire gli script dei pacchetti. Se Node.js manca, lo installa l'utente da nodejs.org; se c'è ma è vecchio, `prepara --con-node` ne mette una copia nella sola cartella di lavoro.

Programma e dati stanno in `~/.omniroute-usb-pronta` (su Windows `%USERPROFILE%\.omniroute-usb-pronta`). Un OmniRoute già presente non viene toccato: se occupa la porta 20128, usa `avvia --porta 20130` e poi `configura --indirizzo http://127.0.0.1:20130`.

Lo script avvia OmniRoute con tre protezioni che il programma da solo non ha: ascolto limitato a questo computer, chiave obbligatoria, password casuale già al primo avvio. Poi prova ad accedere senza credenziali; se ci riesce, spegne tutto.

## Primo accesso, a cura dell'utente

1. Aprire `http://127.0.0.1:20128`. La password è in `password-iniziale.txt`, nella cartella indicata dallo script.
2. **Configurazione → Sicurezza**: cambiare la password, poi cancellare il file. I riavvii successivi useranno quella nuova. La scritta «Password predefinita: CHANGEME» nella pagina d'accesso qui non vale.
3. **Fornitori**: aggiungerne uno con la propria chiave API. Per un servizio non in elenco: «Aggiungi compatibile con OpenAI» (o quella Anthropic), con indirizzo e chiave.
4. **Gestore API → Crea chiave API**: la chiave completa si vede una sola volta. È quella da scrivere all'avvio della chiavetta. Lasciare spento «Accesso alla gestione».
5. Aprire la chiave appena creata, scheda **Comportamento**, attivare «**Privacy del carico utile senza registrazione**» e salvare. Senza questo passo OmniRoute conserva in chiaro sul computer il testo di ogni conversazione.
6. Facoltativo: nella scheda **Connessioni**, limitare la chiave ai soli fornitori scelti.

## Scegliere il modello

| Valore di `--modello` | Effetto |
|---|---|
| `auto/best-coding` (predefinito) | OmniRoute sceglie tra i modelli dei fornitori collegati |
| `prefisso/nome` | Sempre quel modello; il nome si legge nel pannello, in **Modelli e combo** |

Per dati che devono andare a un solo fornitore non usare `auto`: indica il modello preciso. Con `auto` il fornitore può cambiare da una richiesta all'altra. Senza fornitori collegati, `auto` risponde con errore 404: nella prova non si è rivolto da solo a servizi gratuiti. L'elenco mostra però anche modelli utilizzabili senza chiave, gestiti da terzi sconosciuti: evitali.

Il modello deve saper usare gli strumenti (function calling), altrimenti Claude Code risponde ma non lavora sui file.

Indica con `--contesto` quanti token accetta il modello, come dichiarato dal fornitore. Il valore iniziale è 128000. Se è più alto del vero, le conversazioni lunghe si interrompono con un errore.

## Controllare e spegnere

```
python scripts/chiavetta.py omniroute controlla
python scripts/chiavetta.py omniroute ferma
```

`controlla` funziona anche su un OmniRoute installato in altro modo, con `--indirizzo`. Dopo il riavvio del computer va riacceso con `avvia`. Per disinstallarlo: `ferma`, poi l'utente cancella la cartella `.omniroute-usb-pronta`, che contiene anche fornitori, chiavi e registri.

## Costi e condizioni

I fornitori a consumo addebitano ogni richiesta, e Claude Code ne fa molte: fissare un limite di spesa presso il fornitore. Le offerte gratuite elencate nel pannello cambiano spesso e hanno limiti propri; non promettere che un servizio sia gratuito o illimitato senza averlo verificato quel giorno.
