# 03. Usare la chiavetta

## Avvio

**Windows**: doppio clic su `AVVIA.bat`. Per lavorare in una cartella del computer, trascinarla sopra `AVVIA.bat`; altrimenti si usa `lavoro`, sulla chiavetta.

**Linux e macOS**, da terminale:

```
cd /percorso/della/chiavetta/ClaudeCode
./avvia.sh
./avvia.sh ~/Documenti/progetto
```

Dopo la cartella si possono aggiungere le opzioni di Claude Code, per esempio `--continue` per riprendere l'ultima conversazione o `-p "domanda"` per una sola risposta.

All'avvio viene chiesta la chiave, che non appare sullo schermo e non viene salvata. Con `omniroute` e `altro` il collegamento si prova subito: se la chiave è sbagliata o il servizio è spento, un messaggio lo dice. Con `account` la prima volta si digita `/login`.

La riga che appare prima dell'avvio mostra uso, indirizzo, modello e cartella: controllarla.

## Su un computer altrui

1. Chiedere il permesso al proprietario: nei computer aziendali eseguire programmi da chiavetta è spesso vietato.
2. Con `omniroute` non funziona, a meno che OmniRoute sia acceso su quel computer. Usare `account` o `anthropic`.
3. Non digitare chiavi su un computer di cui non ci si fida: un programma malevolo può leggere tastiera e memoria.
4. Alla fine uscire con `/exit`. Con `account`, prima digitare `/logout`: sui Mac l'accesso viene conservato nel portachiavi del computer, non sulla chiavetta.
5. Espellere la chiavetta prima di toglierla.

Restano fuori dalla chiavetta i file modificati nella cartella scelta e le normali tracce del sistema operativo, come l'elenco dei programmi aperti. Non è uno strumento per lavorare senza lasciare tracce.

## Differenze dall'installazione normale

- Aggiornamento automatico e traffico non essenziale sono spenti.
- Le impostazioni personali di Claude Code presenti nel computer ospite non vengono lette; quelle del progetto (`CLAUDE.md`, `.claude/`) sì, e anche quelle imposte dall'amministratore.
- Con un gateway mancano alcune funzioni legate all'account, come il controllo remoto.
- Su Windows, senza Git, i comandi passano da PowerShell.
- Da una chiavetta lenta il primo avvio può richiedere alcuni secondi.
