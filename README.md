# skill-dlg — marketplace delle skill di dlginformatica

Repository pubblico, per scelta del titolare del 28 dicembre 2026: tutto ciò che contiene è leggibile da chiunque. Marketplace di plugin di Claude Code che elenca le skill gestite in `D:\Claude\Claude.Gestione.Skills`. Ogni skill è un plugin copiato in `plugins/<nome>/` dalla cartella `sorgente` del proprio repository privato `dlginformatica/skill-<nome>`. Fa eccezione `istruzioni-operative`, copiata da `.claude/skills/istruzioni-operative` del repository pubblico `istruzioni-operative-skill`. Le voci di `marketplace.json` usano percorsi relativi (`./plugins/<nome>`), perché la sincronizzazione GitHub di claude.ai non legge i repository privati indicati come `git-subdir`.

Il file `.claude-plugin/marketplace.json` è generato da `_catalogo\strumenti\genera_marketplace.py --scrivi` a partire dalle schede (`SCHEDA.md`). [DA ADEGUARE: lo strumento scrive ancora voci `git-subdir`; finché non è aggiornato, dopo averlo eseguito vanno ripristinati i percorsi relativi.] Le skill sono raggruppate per materia nel campo `category` (`01-diritto-contenzioso` … `10-metodo-governo-skill`); le ritirate non sono elencate.

## Installazione su un PC

1. Credenziali Git per i repository privati: Claude Code usa quelle già salvate sul PC e non le chiede. Su questo PC il push verso GitHub funziona, quindi esiste una credenziale salvata; su un PC nuovo serve `gh auth login` seguito da `gh auth setup-git`.
2. Aggiunta del marketplace: `/plugin marketplace add dlginformatica/skill-marketplace` in una sessione di Claude Code, oppure `claude plugin marketplace add dlginformatica/skill-marketplace` dal terminale.
3. Installazione di una skill: `claude plugin install <nome>@skill-dlg`, oppure dalla scheda Discover di `/plugin`.
4. Aggiornamento automatico: in `/plugin`, scheda Marketplaces, scegliere `skill-dlg` e attivare l'aggiornamento automatico. Per i marketplace di terzi è spento di default.

## Come arriva un aggiornamento

Una skill si aggiorna sui PC solo quando cambia il campo `version` del suo `plugins/<nome>/.claude-plugin/plugin.json`, copiato da `sorgente/.claude-plugin/plugin.json` del repository della skill. Il campo coincide con l'ultima versione rilasciata registrata nella scheda. Una skill senza versione dichiarata si aggiornerebbe a ogni commit; dall'8 dicembre 2026 tutte ne hanno una.

## Allineamento dei plugin dopo ogni rilascio

I file in `plugins/` sono copie: dopo ogni rilascio di una skill, cioè dopo il push sul ramo predefinito del suo repository, vanno riallineati, altrimenti il marketplace continua a distribuire la versione precedente.

1. Dalla radice di questo repository: `pwsh -File strumenti\allinea-plugin.ps1` per tutti i plugin, oppure `pwsh -File strumenti\allinea-plugin.ps1 -Solo <nome>` per uno solo.
2. Lo script legge `strumenti\origini.json` (repository e cartella d'origine di ogni plugin), copia alla testa del ramo predefinito solo i file tracciati da git, byte per byte, svuotando prima `plugins\<nome>\`, e riscrive `plugins\SHA256SUMS.txt`.
3. Controllare il diff (`git status`, `git diff --stat`), poi commit e push.

Una skill nuova va aggiunta sia a `marketplace.json`, con `"source": "./plugins/<nome>"`, sia a `origini.json`. `plugins/.gitattributes` (`* -text`) impedisce a git di convertire i fine riga delle copie.

## Limiti

- Il marketplace serve Claude Code (terminale e scheda Code dell'app desktop). Le skill caricate nell'account claude.ai e usate da Cowork non si aggiornano da qui: per quelle vale il rapporto di `controlla_aggiornamenti.py`.
- Le skill di terzi (licenze AGPL-3.0, MIT, Apache-2.0) sono distribuite in questo repository pubblico: per ciascuna vanno rispettati i termini della relativa licenza, compresi avvisi di copyright e testo della licenza.

*README del marketplace skill-dlg, 8 dicembre 2026, aggiornato il 28 dicembre 2026, PUBBLICO.*
