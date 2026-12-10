# Modo AMBIENTE (backup/restore integrali e sync multi-computer)

Obiettivo: trasferire l'ambiente Claude da un computer a un altro, su
qualunque OS, e tenere allineati piu' computer. Script: `claude_env.py`
(comandi `inventory`, `backup`, `restore`, `sync`).

PERIMETRO DA DICHIARARE SEMPRE ALL'UTENTE prima di agire: la skill
garantisce l'identita' dei FILE, verificata per hash — progetti, istruzioni
globali, skill installate, configurazioni dei client (Claude Code
`~/.claude`, Claude Desktop/Cowork), agenti, comandi. NON sono trasportabili
e restano passi manuali con checklist generata: login all'account (i token
sono legati a macchina e portachiavi), ri-approvazioni di sicurezza
(cartelle, connettori), installazione delle app. Le conversazioni cloud
seguono l'account: al login ci sono gia'.

## Backup

1. `python claude_env.py inventory [--roots-file roots.json]` — mostra cosa
   verrebbe catturato su questo computer (la mappa per OS e' in
   `assets/env-map.json`, estendibile con `--map`).
2. Dichiara con l'utente le radici di progetto in `roots.json`
   (`[{name, path}]`).
3. `python claude_env.py backup --out <DIR> --roots-file roots.json` →
   `ENV_CAPSULE_<host>_<ts>.zip` + sidecar. ATTENZIONE: i file di
   configurazione possono contenere segreti; sono inclusi e censiti nel
   manifest e la capsula e' RISERVATA — dillo all'utente e raccomanda
   custodia adeguata (decisione committente 2026-06-10).

## Restore (sull'altro computer)

1. Dry-run: `python claude_env.py restore --env-capsule <ZIP>
   --projects-dir <DIR>` — piano di rimappatura sui percorsi dell'OS di
   destinazione, nessuna scrittura. Presentalo all'utente.
2. Con conferma: aggiungi `--apply` (e `--overwrite` solo su richiesta: i
   file diversi gia' presenti vengono prima salvati in `.capsule-backup\`).
3. Consegna `POST_RESTORE_CHECKLIST.md` generata accanto ai progetti e
   accompagna l'utente nei passi manuali (app, login, ri-approvazioni). La
   ripresa del lavoro si verifica aprendo un progetto e riepilogando
   STATUS.md.

## Sync fra piu' computer

Canale: una cartella di trasporto qualunque (USB, NAS, cartella
OneDrive/Dropbox/Drive). Ogni computer ha un nome macchina stabile.

```
python claude_env.py sync --transport "<CARTELLA>" --machine "<NOME-PC>" \
  --roots-file roots.json [--apply]
```

Dry-run di default con piano PUSH/PULL/DELETE/CONFLICT. Regole che applichi
e spieghi: modifiche disgiunte viaggiano nei due sensi; modifiche
concorrenti allo stesso file = conflitto senza perdita (la piu' recente al
posto canonico, l'altra accanto come `.__conflict-<macchina>`, propagate a
tutti i computer: la composizione finale spetta all'utente, aiutalo);
cancellazioni via tombstone con copia nel cestino locale
`.claude-envsync/trash/`; un lock impedisce sync simultanei (mai lanciarne
due insieme; se il trasporto e' una cartella cloud, attendere che la
sincronizzazione cloud sia completa prima del sync sull'altro computer).
Exit 1 segnala conflitti gestiti: presentali sempre.
