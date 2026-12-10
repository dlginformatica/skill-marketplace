# Schema della configurazione (capsule.config.json)

Riferimento dello schema `project-capsule-config/2.1`, gestito da
`scripts/capsule_config.py` e costruibile con `assets/configurator.html`.
Le configurazioni `project-capsule-config/2.0` restano accettate: il campo
`components` e' semplicemente assente (lista vuota).

## Risoluzione a tre strati

La configurazione effettiva nasce dal merge, dal piu' debole al piu' forte:

1. **Profilo predefinito** — uno fra `backup-completo`, `trasporto-leggero`,
   `solo-governo`, `inventario`.
2. **File di configurazione** (`--config`) — ogni campo presente sovrascrive il
   profilo; i dizionari si fondono in profondita', gli altri tipi sostituiscono.
3. **Flag CLI di capture.py** — `--profile`, `--name`, `--max-embed-mb`
   (applica la soglia a tutti i ruoli), `--exclude` (cartelle aggiuntive),
   `--no-viewer`, `--classification`, `--components FILE` (lista JSON di
   componenti, sommata a quelli della config), e le scorciatoie
   retrocompatibili `--embed all|governance|none`.

Il campo `profile` esplicito passato via CLI prevale su quello scritto nel file.
Le chiavi che iniziano con `_` (es. `_doc`) sono documentazione e vengono
ignorate.

## Campi

| Campo | Tipo | Default | Significato |
| --- | --- | --- | --- |
| `schema` | string | `project-capsule-config/2.1` | Identificativo dello schema (accettato anche il 2.0). |
| `profile` | string | `backup-completo` | Profilo base. |
| `project_name` | string/null | null | Nome simbolico; null = nome cartella radice. |
| `classification` | string | `USO INTERNO` | PUBBLICO / USO INTERNO / RISERVATO / RISERVATISSIMO. |
| `naming_template` | string | `PROJECT_CAPSULE_{name}_{timestamp}` | Nome del bundle; segnaposto ammessi `{name}`, `{timestamp}`, `{profile}`; obbligatori `{name}` e `{timestamp}`. |
| `include` | string[] | `[]` | Glob di inclusione; vuoto = tutto il progetto. |
| `exclude` | string[] | `[]` | Glob di esclusione (vince sull'inclusione). |
| `exclude_dirs` | string[] | `[]` | Nomi di cartella da saltare, oltre ai default (.git, node_modules, __pycache__, .venv, ...). |
| `components` | object[] | `[]` | Componenti da incorporare, vedi sotto. |
| `embed` | object | vedi profili | Policy per ruolo, vedi sotto. |
| `viewer` | bool | true | Incorpora `CAPSULE_VIEWER.html` nel bundle. |
| `probe.python_libs` | bool | true | Inventaria i pacchetti pip installati. |
| `probe.node_globals` | bool | true | Inventaria i pacchetti npm globali. |
| `restore.backup` | bool | true | Default: backup dei file sovrascritti al ripristino. |
| `restore.backup_dir` | string | `.capsule-backup` | Nome semplice della cartella di backup (niente separatori o `..`). |

## Componenti da incorporare

Ogni voce di `components`:

| Campo | Tipo | Significato |
| --- | --- | --- |
| `type` | string | `skill` / `attachment` / `document` / `tool` / `conversation` (usato dal modo migrazione per trascrizione ed elementi). |
| `name` | string | Nome (alfanumerici, trattini, punti, spazi); diventa la cartella `components/<type>/<name>/` nel bundle. |
| `path` | string | Percorso assoluto a un file o a una cartella; le cartelle sono percorse con le esclusioni standard. |
| `note` | string? | Annotazione facoltativa (es. a cosa serve il componente). |

Un percorso inesistente alla cattura non blocca lo script: produce un avviso
su stderr e una voce `missing_at_capture` nel manifest. Server MCP e plugin
non sono incorporabili come file: vanno censiti in `required_components` del
contesto di sessione.

## Policy di embed per ruolo

`embed` contiene una voce per ciascuno dei sei ruoli: `governance`, `code`,
`document`, `data`, `binary`, `other`. Ogni voce:

| Campo | Tipo | Significato |
| --- | --- | --- |
| `embed` | bool | Se incorporare il contenuto dei file di quel ruolo nel payload. |
| `max_mb` | numero >= 0 | Soglia per singolo file; oltre soglia il file resta inventariato (hash, encoding, line ending) ma non incorporato. |

## Semantica dei glob

I pattern usano `fnmatch`: `*` e `?` con classi `[...]`. Ogni pattern viene
provato sia sul percorso relativo POSIX completo (es. `docs/note/a.md`) sia sul
solo nome file (`a.md`). In `fnmatch` l'asterisco attraversa anche `/`, quindi
`docs/*` copre l'intero sottoalbero `docs/` e `*.md` copre tutti i Markdown a
qualunque profondita'. L'esclusione prevale sull'inclusione.

## Profili predefiniti

| Profilo | governance | code | document | data | binary | other |
| --- | --- | --- | --- | --- | --- | --- |
| `backup-completo` | si, 25 MB | si, 25 MB | si, 25 MB | si, 25 MB | si, 25 MB | si, 25 MB |
| `trasporto-leggero` | si, 25 MB | si, 5 MB | si, 5 MB | no | no | no |
| `solo-governo` | si, 25 MB | no | no | no | no | no |
| `inventario` | no | no | no | no | no | no |

## Validazione

`python capsule_config.py --config FILE [--profile NOME]` stampa la
configurazione risolta (exit 0) o gli errori puntuali con il percorso del campo
(exit 2). `capture.py` esegue la stessa validazione e si rifiuta di partire con
una config invalida. Il configuratore HTML replica le stesse regole lato client;
lo script resta l'arbitro finale.
