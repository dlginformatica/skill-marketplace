# 04. Dove finiscono dati e chiavi

| Dato | Dove si trova | Protezione |
|---|---|---|
| Domande, risposte e file letti da Claude Code | Presso il fornitore del modello | Le condizioni di quel fornitore |
| Gli stessi testi, passando da OmniRoute | In chiaro sul computer, in `.omniroute-usb-pronta/dati/call_logs` | Si evita con l'opzione del capitolo 02, passo 5 |
| Conversazioni di Claude Code | In chiaro sulla chiavetta, in `dati/claude` | Nessuna: usare una chiavetta cifrata |
| Chiave digitata all'avvio | Solo in memoria | Sparisce alla chiusura |
| Accesso claude.ai (`account`) | Chiavetta; sui Mac, portachiavi del computer | Chi trova la chiavetta può usarlo |
| Chiavi dei fornitori | Cifrate nel database di OmniRoute | La chiave di cifratura è nella stessa cartella |

`omniroute controlla` indica in `conversazioni_registrate` quanti file di conversazione sono già presenti. Per eliminarli l'utente spegne OmniRoute e cancella la cartella `call_logs`.

## Chiavetta

- Con dati di lavoro usare BitLocker To Go, un volume VeraCrypt o una chiavetta con cifratura propria. BitLocker non si apre su Linux e macOS senza programmi aggiuntivi.
- `dati/chiave.txt` evita di digitare la chiave ogni volta, ma la lascia leggibile a chiunque trovi la chiavetta. Lo crea solo l'utente, se accetta il rischio, con una chiave a spesa limitata.
- **Chiavetta persa**: revocare subito la chiave dal pannello del fornitore o di OmniRoute; con `account`, chiudere le sessioni dalle impostazioni di claude.ai.
- `verifica` confronta programmi e lanciatori con le impronte. Eseguirla dal proprio computer dopo l'uso su macchine non fidate: un controllo fatto dalla chiavetta stessa non proverebbe nulla.

## Dati personali

Prima di inviare dati personali a un fornitore servono una base giuridica e, se tratta dati per conto dell'utente, un contratto di nomina a responsabile (Reg. (UE) 2016/679, artt. 6 e 28); se il fornitore è fuori dallo Spazio economico europeo valgono anche gli artt. 44-49. I servizi gratuiti raramente offrono queste garanzie. In dubbio, usare dati inventati o pseudonimi.

## Vulnerabilità di OmniRoute

- **CVE-2026-88062** (GHSA-hf57-cqmx-p4gr): esecuzione di comandi da remoto, segnalata come sfruttata. L'avviso del progetto la dà corretta dalla 3.8.49; il GitHub Advisory Database indica vulnerabili le versioni fino alla 3.8.50 e nessuna correzione. La 3.8.56 è successiva a entrambe. In ogni caso, con le protezioni dello script il punto d'accesso interessato rifiuta le richieste senza credenziali (401), mentre senza protezioni le accetta.
- `npm audit` segnala 9 problemi nelle dipendenze, uno dei quali alto (dompurify), senza correzione in avanti.
- Non aprire OmniRoute alla rete, neanche con le funzioni di tunnel del pannello.

## Che cosa è stato tolto dall'originale

| Funzione | Motivo |
|---|---|
| Dashboard sulla porta 3000 | Mostra e lascia cambiare la chiave, senza password, a chiunque sia nella stessa rete |
| «Limitless Mode» | Salta tutte le richieste di permesso |
| Aggiornamento quotidiano automatico | Scarica l'ultima versione senza controllarne l'impronta |
| Chiave salvata sulla chiavetta | Leggibile da chi la trova |
| `install-engine.ps1` | Residuo che installa il pacchetto di un altro progetto |
| Consiglio di usare Kiro | OmniRoute stesso lo segna come contrario alle condizioni d'uso (`tos: avoid`) |
