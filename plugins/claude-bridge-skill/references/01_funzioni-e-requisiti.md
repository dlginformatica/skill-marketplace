# Funzioni e requisiti: mappa RF-01…RF-75

Fonte: specifica funzionale di Claude Bridge 4.0.0 (`05_specifica-funzionale.md`, requisiti
RF-01…RF-75). Stato nella skill:

- **S**: con la sola skill, tramite il motore incluso;
- **C**: con la sola skill, anche tramite cartella condivisa;
- **P**: in parte; il limite è indicato;
- **A**: richiede l'app installata.

Comandi da lanciare come `python scripts/cbs.py …`. P è un peer: un PC abbinato in rete
oppure una cartella abbinata.

## Requisiti d'uso (RF-01…RF-30)

| RF | Requisito | Stato | Comandi nella skill |
| --- | --- | --- | --- |
| RF-01 | Abbinamento sicuro: PIN monouso, impronta TLS fissata, segreto per coppia | S, C | rete: `init`, `pin` (con `run` in primo piano), `connect IP --pin`; cartella: `cartella crea` e `cartella abbina --codice` (segreto di 256 bit, firma HMAC) |
| RF-02 | Ricerca automatica in LAN e Tailscale, ritrovamento del partner | S | `discover`; il ritrovamento è automatico in `connect`. Non serve con la cartella |
| RF-03 | Trasferimento completo in entrambe le direzioni | S, C | `push-project`, `pull-project`; `--once` per una copia una tantum |
| RF-04 | Sync a tre vie, bidirezionale, a richiesta o continuo | S, C, P | `sync`; continuo con `watch` o `run` solo finché il processo è aperto (permanente: A) |
| RF-05 | Riscrittura dei percorsi assoluti | S, C | automatica; il motore la applica anche verso la cartella |
| RF-06 | Prenotazione e passaggio di consegne | S, C | `own status\|take\|enable\|disable`, `handoff` |
| RF-07 | Nessuna perdita: copie di conflitto, cestino, versioni, blocco delle cancellazioni di massa | S, C | automatico; vedi `conflicts`, `versions`, `restore` |
| RF-08 | Anteprima e avanzamento | S, C | `--preview` su `sync`, `push-project`, `pull-project` e `merge`; avanzamento a riga di comando |
| RF-09 | Catalogo dei progetti qui e sull'altro PC, condivisione su richiesta | S, P | `catalog list [--peer]`, `catalog add`; via cartella il catalogo è quello pubblicato con `cartella ambiente`; la condivisione su richiesta (`catalog share`) richiede la rete |
| RF-10 | Conflitti guidati, versioni, cestino | S, P | `conflicts`, `resolve --keep original\|copy\|both`, `versions`, `restore`; il confronto colorato a finestra è A |
| RF-11 | Notifiche | P | `notify` (notifiche di Windows) funziona con le operazioni avviate dalla skill; quelle in sottofondo sono A |
| RF-12 | Pausa e fasce orarie del sync continuo | S | `pause`, `resume`, `hours` (efficaci con `watch` o `run` in primo piano) |
| RF-13 | Limite di banda | S | `bandwidth KB/s`: vale per la rete, non per la cartella |
| RF-14 | Più progetti in un comando | S, C | `push-project A B C`, `pull-project A B`, `sync` senza `--project` |
| RF-15 | Verifica completa con SHA-256 | S, C | `verify PROGETTO --peer P` |
| RF-16 | Esportazione e importazione zip verificabile | S | `export`, `import` |
| RF-17 | Apertura della cartella o di Claude Code | S | `open PROGETTO [--claude]` |
| RF-18 | Registro dei sync e log | S | `status`; i file sono in `~/.claude-bridge/` (`journal`, `log`) |
| RF-19 | Ripresa dei trasferimenti interrotti | S, P | in rete sì; con la cartella un oggetto copiato a metà si riscrive per intero al giro successivo |
| RF-20 | Esclusioni con anteprima | S | `project excluded NOME [--try MODELLO]`, `project set` |
| RF-21 | Errori spiegati | S | automatico: «causa probabile» e «cosa fare» |
| RF-22 | Proposta di avvio automatico e avviso di server spento | A | `service install` è bloccato; con la skill il server gira solo con `run` o `serve` in primo piano |
| RF-23 | Avviso di versioni diverse | S | automatico in `connect` e `sync` |
| RF-24 | Aggiornamento da file e invio all'altro PC | A | `update` è bloccato; la skill si aggiorna dal marketplace |
| RF-25 | Scelta del partner, più di due PC | S, C | `--peer`; più PC possono condividere la stessa cartella |
| RF-26 | Diagnosi | S | `doctor`; i controlli su servizio e autostart segnalano l'assenza dell'app |
| RF-27 | Unione di progetti senza perdite, con anteprima e rapporto | S, C | `merge ORIGINE DEST`, `merge P:ORIGINE DEST`, `merge CARTELLA DEST`, `--into`, `--preview` |
| RF-28 | Ricostruzione delle librerie | S | `deps snapshot`, `deps restore --apply` |
| RF-29 | Comandi rapidi `/cb-*` e skill per l'agente | P | la skill stessa sostituisce il menu; `comandi show` mostra il menu, `comandi install` è A |
| RF-30 | Riga di comando, finestra, installatore, avvio automatico | P | riga di comando completa sì; finestra, installatore e avvio automatico sono A |

## Requisiti tecnici del motore (RF-31…RF-51)

Sono soddisfatti dal motore incluso senza modifiche (stato S). Valgono anche verso la
cartella, salvo dove indicato.

| RF | Contenuto | Nota per la cartella |
| --- | --- | --- |
| RF-31, RF-32 | Scritture atomiche dei file di stato; predefiniti al caricamento | anche i file della cartella si scrivono con file temporaneo e rinomina |
| RF-33 | Validazione delle chiavi | invariata |
| RF-34 | Inventario con impronte e cache | la cartella espone lo stesso inventario `{h,s,m}` |
| RF-35 | Esclusioni (`fnmatch`) | invariata |
| RF-36 | Voce del progetto in `~/.claude.json`, senza chiavi volatili | invariata |
| RF-37, RF-38 | Forma canonica e regole di riscrittura dei percorsi | nella cartella si conserva la forma canonica |
| RF-39, RF-40 | Certificato autofirmato e impronta fissata | non applicabili alla cartella: la sostituisce la firma HMAC di ogni riga |
| RF-41 | Firma delle risposte | analogo: righe, progetto, ambiente e catalogo firmati |
| RF-42, RF-44 | Aggiornamento dell'indirizzo e ritrovamento | non applicabili alla cartella: il ritrovamento è disattivato per i peer «cartella» |
| RF-43 | Scrittura con stato atteso (compare-and-swap) | verificato sulla piega dei registri; se due PC scrivono senza vedersi, la seconda scrittura diventa copia di conflitto |
| RF-45, RF-46 | Blocco delle cancellazioni di massa; versioni e cestino | invariati |
| RF-47 | L'anteprima è lo stesso algoritmo a secco | invariata |
| RF-48…RF-50 | Unione: forma canonica, idempotenza, controlli prima di scrivere | invariati |
| RF-51 | Errori con causa e rimedio | invariato; i messaggi della cartella sono già spiegati |

## Ambienti (RF-52, RF-53)

| RF | Requisito | Stato | Comandi |
| --- | --- | --- | --- |
| RF-52 | Profilo e confronto degli ambienti | S, C | `env show`, `env check --peer P`; senza rete: `ambiente esporta --file F` e `ambiente confronta --file F`; cartella: `cartella ambiente --peer P` sull'altro PC |
| RF-53 | Allineamento per unione, senza togliere nulla, senza segreti salvo consenso | S, C | `env apply --peer P --preview`; `ambiente applica --file F --preview`, poi `--yes` dopo il sì dell'utente; `env secrets` |

## Funzioni della 4.0 (RF-54…RF-75)

| RF | Requisito | Stato | Comandi |
| --- | --- | --- | --- |
| RF-54 | Simulazione di ogni operazione con fedeltà e rimedi | S, C | `simulate sync\|push\|pull PROGETTO --peer P`, `simulate harness PROGETTO --verso X`, `simulate account '*' --da A --a B`, `simulate chats ZIP`; `--md FILE` per il rapporto, `--mitiga` per i rimedi automatici |
| RF-55 | Punti di ripristino | S, C | automatici; `rollback PROGETTO --elenco\|--anteprima\|--si` |
| RF-56 | Interruzione sicura | S | Ctrl+C: le operazioni completate restano registrate |
| RF-57 | Passaggio di consegne in un comando | S, C | `handoff PROGETTO --peer P -m "nota"` |
| RF-58 | Profili di trasferimento | S | `project set NOME --profile tutto\|solo-codice\|solo-conversazioni\|leggero` |
| RF-59 | Scelta delle conversazioni | S | `sessions PROGETTO --solo ID…\|--aggiungi\|--togli\|--tutte` |
| RF-60 | Ricerca nelle conversazioni, qui e sul partner | S, P | `chats search TESTO`; `--peer` solo in rete |
| RF-61 | Più account sullo stesso PC | S | `account list\|new\|add\|policy` |
| RF-62 | Migrazione fra account senza credenziali | S | `account migrate --da A --a B --anteprima`, poi `--si` |
| RF-63 | Archivio delle chat di claude.ai | S | `account chats import ZIP [--collega PROGETTO]`, `account chats search` |
| RF-64 | Esportazione verso 8 harness | S | `harness list`, `harness export PROGETTO --verso X\|tutti --anteprima` |
| RF-65 | Capsula project-capsule 2.1 | S | `capsule export\|import\|info` |
| RF-66 | Casella su cartella condivisa con buste firmate | S | `mailbox set\|send\|list\|receive` con due PC abbinati in rete almeno una volta (la busta si firma con il segreto della coppia); senza alcun abbinamento di rete, usare il punto di scambio `cartella`, che copre lo stesso bisogno con il sync completo |
| RF-67 | Collaudo reale con il partner | P | `selftest --peer P` richiede la rete; per la cartella c'è `cartella stato` e il collaudo della skill (`tests/`) |
| RF-68 | Server MCP | P | `mcp serve` e `mcp show` sì; `mcp install` è A (percorso stabile) |
| RF-69 | Aggiunta automatica dal catalogo | S | `auto-add` (proposta e aggiunta a comando) |
| RF-70 | Icona nell'area di notifica | A | `tray` bloccato |
| RF-71 | Scadenza della prenotazione | S, C | automatica; con la cartella il «segno di vita» è l'ultimo sync che legge la cartella |
| RF-72 | File in uso rimandati | S | attivo nel sync continuo (`watch`, `run`) |
| RF-73 | Memoria e notifiche del file system | S, P | in rete; con la cartella si fa sempre il giro completo |
| RF-74 | Unione a tre vie dei testi | S, C | automatica |
| RF-75 | Nomi Windows, segreti riconosciuti dal valore, formati inattesi | S, C | automatici; `env secrets` |

## Riepilogo

- Sono interamente disponibili con la sola skill 61 requisiti su 75, contando i tecnici
  RF-31…RF-51 come gruppo soddisfatto dal motore.
- Sono parziali 11 requisiti: RF-04, RF-09, RF-10, RF-11, RF-19, RF-29, RF-30, RF-60,
  RF-67, RF-68, RF-73.
- Richiedono l'app 3 requisiti: RF-22, RF-24 e RF-70. La parte grafica di RF-30 è
  conteggiata fra i parziali.
- Il conteggio è un'assunzione di lettura: qui «parziale» vuol dire che la funzione
  essenziale c'è e manca un accessorio dell'app.
