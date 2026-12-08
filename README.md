# skill-dlg — marketplace delle skill di dlginformatica

Marketplace di plugin di Claude Code che elenca le skill gestite in `D:\Claude\Claude.Gestione.Skills`. Ogni skill è un plugin che punta alla cartella `sorgente` del proprio repository privato `dlginformatica/skill-<nome>` (sorgente `git-subdir`). Fa eccezione `istruzioni-operative`, che punta a `.claude/skills/istruzioni-operative` del repository pubblico `istruzioni-operative-skill`.

Il file `.claude-plugin/marketplace.json` non va scritto a mano: lo genera `_catalogo\strumenti\genera_marketplace.py --scrivi` a partire dalle schede (`SCHEDA.md`). Le skill sono raggruppate per materia nel campo `category` (`01-diritto-contenzioso` … `10-metodo-governo-skill`); le ritirate non sono elencate.

## Installazione su un PC

1. Credenziali Git per i repository privati: Claude Code usa quelle già salvate sul PC e non le chiede. Su questo PC il push verso GitHub funziona, quindi esiste una credenziale salvata; su un PC nuovo serve `gh auth login` seguito da `gh auth setup-git`.
2. Aggiunta del marketplace: `/plugin marketplace add dlginformatica/skill-marketplace` in una sessione di Claude Code, oppure `claude plugin marketplace add dlginformatica/skill-marketplace` dal terminale.
3. Installazione di una skill: `claude plugin install <nome>@skill-dlg`, oppure dalla scheda Discover di `/plugin`.
4. Aggiornamento automatico: in `/plugin`, scheda Marketplaces, scegliere `skill-dlg` e attivare l'aggiornamento automatico. Per i marketplace di terzi è spento di default.

## Come arriva un aggiornamento

Una skill si aggiorna sui PC solo quando cambia il campo `version` del suo `sorgente/.claude-plugin/plugin.json`. Il campo coincide con l'ultima versione rilasciata registrata nella scheda. Una skill senza versione dichiarata si aggiornerebbe a ogni commit; dall'8 dicembre 2026 tutte ne hanno una.

## Limiti

- Il marketplace serve Claude Code (terminale e scheda Code dell'app desktop). Le skill caricate nell'account claude.ai e usate da Cowork non si aggiornano da qui: per quelle vale il rapporto di `controlla_aggiornamenti.py`.
- Le skill di terzi (licenze AGPL-3.0, MIT, Apache-2.0) sono elencate per uso personale del titolare in un repository privato; non vanno redistribuite fuori dai termini delle rispettive licenze.

*README del marketplace skill-dlg, 8 dicembre 2026, USO INTERNO.*
