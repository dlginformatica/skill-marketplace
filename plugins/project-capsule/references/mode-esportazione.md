# Modo ESPORTAZIONE (skill e plugin in zip installabili)

Obiettivo: trasformare la cartella di una skill o di un plugin in un
pacchetto installabile dalla GUI di Cowork (Impostazioni → Capabilities) o
dalla card in chat.

```
python export_skill.py --source "<CARTELLA>" --out "<DIR>"
                       [--name N] [--kind auto|skill|plugin] [--also-skill]
```

Rilevamento e selezione: `--list [--scan-dir DIR]` elenca le skill
installate cercando in ~/.claude/skills, ~/.agents/skills, nello specchio
skill-installate/ del progetto e nelle cartelle indicate (righe
SKILL=nome|percorso). LE SKILL INTERNE A COWORK NON SONO FILE SU DISCO:
quando l'utente chiede di rilevarle/esportarle/salvarle o dice «specchia le
skill installate», TU (che le vedi in sessione nel mount delle skill) le
copi in <progetto>/skill-installate/, una cartella per skill; da li'
diventano rilevabili, esportabili e includibili nei backup. Rinfresca lo
specchio a ogni richiesta: e' una copia, non un collegamento. `--source` e' ripetibile per
esportare in serie le selezionate. Nella GUI le due schede Esporta e
Ambiente backup hanno il selettore «Rileva skill installate» con spunta
multipla; nel backup d'ambiente la selezione diventa `--skills nome...`
(solo le spuntate; il resto dell'ambiente invariato).

Lo script valida prima di impacchettare (regole del formato skill in sola
stdlib: frontmatter, name kebab-case ≤ 64, description ≤ 1024 senza
parentesi angolari, SKILL.md unico, UTF-8 senza BOM; per i plugin, struttura
riconoscibile e ogni SKILL.md interno) e si rifiuta di produrre pacchetti
invalidi: riporta gli errori puntuali da correggere. Exit 0 valido, 1 con
avvertenze, 2 errori. Sorgenti tipiche: skill in sviluppo dell'utente, skill
estratte da una capsula (components/skill/) o dal namespace claude_code di
una capsula d'ambiente. Dove possibile, dopo l'export verifica anche col
validatore ufficiale di skill-creator se presente in sessione.
