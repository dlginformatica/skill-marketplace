# Schema del modo AMBIENTE (capsula, roots, trasporto e stato del sync)

Riferimento delle strutture usate da `scripts/claude_env.py`.

## Mappa d'ambiente (assets/env-map.json, schema claude-env-map/1.0)

Per ogni namespace (`claude_code`, `claude_desktop`) i percorsi candidati per
`windows` / `darwin` / `linux` con variabili espanse (`~`, `%APPDATA%`,
`$XDG_CONFIG_HOME`); il primo esistente vince. Più: `exclude_dirs` ed
`exclude_files` (cache e file di lock, esclusi dalla cattura e dal sync),
`secret_name_patterns` e `secret_content_regex` (censimento dei sospetti
segreti: scansione dei primi 64 KiB dei file di testo). La mappa è
estendibile: copia modificata passata con `--map`.

## roots.json

Radici di progetto dichiarate dall'utente, per backup e sync:

```
[
  {"name": "progetto-lavoro", "path": "D:\\progetti\\lavoro"},
  {"name": "istruzioni",      "path": "~/Documents/claude/Projects/Istruzioni"}
]
```

`name` (sanificato) diventa il namespace nel payload e nel mirror; `path`
ammette `~` e variabili d'ambiente.

## Capsula d'ambiente (ENV_CAPSULE_*.zip, schema claude-env/1.0)

```
ENV_CAPSULE_<host>_<timestampUTC>.zip      (+ sidecar .sha256)
├── env-manifest.json
├── env/<namespace>/<file…>               claude_code, claude_desktop
└── projects/<nome>/<file…>               radici dichiarate
```

`env-manifest.json`: `schema`, `created_utc`, `classification` (sempre
`RISERVATO`: i config possono contenere segreti, inclusi e censiti per
decisione del committente 2026-06-10), `source` {host, os, platform},
`secret_policy`, `sections` (per ciascuna: kind `env`/`project`, name,
origin, file_count, total_bytes, files con `{path, sha256, bytes, mtime,
secret_suspect}`), `totals` (con `secret_suspects`).

Validazione al restore (exit 3 se viola): schema atteso; path relativi
sicuri; hash a 64 esadecimali.

## Restore: rimappatura

Ogni sezione `env` va al percorso del namespace sull'OS di destinazione
(primo candidato della mappa, anche se ancora inesistente); ogni sezione
`project` va in `--projects-dir/<nome>` (flag obbligatorio se la capsula
contiene progetti). Dry-run di default; `--overwrite` con backup in
`.capsule-backup/<ts>/`; `POST_RESTORE_CHECKLIST.md` generata dal template
con i tre passi manuali (app, login, ri-approvazioni) e due verifiche.

## Trasporto del sync

```
<trasporto>/claude-envsync/<set>/
├── mirror/<root>/<file…>      copia canonica condivisa
├── state.json                 stato del mirror (schema claude-envsync-state/1.0)
├── machines/<macchina>.json   snapshot per macchina (claude-envsync-snapshot/1.0)
└── lock                       titolare e timestamp (TTL 1 ora)
```

`state.json.files[chiave]`: `{sha256, bytes, mtime, by, at}` oppure tombstone
`{deleted: true, by, at}`. La chiave è `<root>/<path-relativo>`.
`machines/<m>.json.files[chiave]`: `{sha256}` — ciò che la macchina aveva
all'ultima sincronizzazione (la "base" del confronto a tre vie).

## Algoritmo a tre vie (per chiave)

| Locale vs base | Mirror vs base | Azione |
| --- | --- | --- |
| invariato | invariato | nulla |
| cambiato | invariato | PUSH (o PUSH-DELETE con tombstone) |
| invariato | cambiato | PULL (o PULL-DELETE: file nel cestino `.claude-envsync/trash/<ts>/`) |
| cambiato | cambiato, stesso hash | allineamento dello snapshot |
| cambiato | cancellato (o viceversa) | CONFLICT-RESURRECT: la modifica sopravvive |
| cambiato | cambiato, hash diversi | CONFLICT: la versione più recente al posto canonico, l'altra accanto e nel mirror come `.__conflict-<scrittore>`; exit 1 |

Scritture atomiche (temp + rename); nessuna eliminazione diretta: solo
tombstone più cestino. Il lock rifiuta un sync `--apply` se un'altra macchina
ne ha uno attivo da meno di un'ora.
