# Schema del manifest della capsula

Riferimento della struttura `CAPSULE_MANIFEST.json` (schema `project-capsule/2.1`).
Da leggere quando occorre interpretare o validare una capsula a mano.
Le capsule con schema `project-capsule/1.0` e `2.0` restano leggibili da
`restore.py`: la 1.0 non ha `config_used`, viewer e `components`; la 2.0 non
ha `components`.

## Indice
- [Struttura del bundle .zip](#struttura-del-bundle-zip)
- [Radice del manifest](#radice-del-manifest)
- [source](#source)
- [config_used](#config_used)
- [governance](#governance)
- [environment](#environment)
- [knowledge](#knowledge)
- [components](#components)
- [required_components](#required_components)
- [integrity](#integrity)
- [Voce di file in knowledge.files](#voce-di-file-in-knowledgefiles)

## Struttura del bundle .zip

```
<naming_template>.zip                       (default PROJECT_CAPSULE_<nome>_<timestampUTC>.zip)
├── CAPSULE_MANIFEST.json   indice macchina (questo schema)
├── CAPSULE.md              resa umana leggibile del manifest
├── RESTORE_GUIDE.md        istruzioni di ripristino
├── CAPSULE_VIEWER.html     dashboard offline con manifest iniettato (salvo viewer=false)
├── payload/                file incorporati, percorsi relativi preservati
│   └── <path relativi del progetto>
└── components/             componenti incorporati (v2.1)
    └── <tipo>/<nome>/<file del componente>
```

Accanto al bundle viene scritto un sidecar `<bundle>.zip.sha256` con lo SHA-256
dello zip (formato `HASH  NOMEFILE`, verificabile con `sha256sum -c`).

## Radice del manifest

| Campo | Tipo | Significato |
| --- | --- | --- |
| `schema` | string | Identificativo schema, `project-capsule/2.1`. |
| `capsule_version` | string | Versione del formato capsula. |
| `created_utc` | string | Timestamp creazione, UTC ISO-8601 con `Z`. |
| `created_local` | string | Timestamp creazione, locale con offset. |
| `source` | object | Provenienza della capsula. |
| `config_used` | object | Configurazione di cattura effettivamente applicata. |
| `governance` | object | Regole, classificazione, deroghe, file di governo. |
| `environment` | object | Ambiente software registrato. |
| `knowledge` | object | Inventario file e sintesi conversazioni. |
| `components` | array | Componenti incorporati (skill, allegati, documenti, strumenti). |
| `required_components` | object | Cosa serve al ripristino (metadati: anche cio' che non e' incorporabile, come MCP e plugin). |
| `integrity` | object | Hash radice e conteggi. |
| `notes` | string/null | Contesto libero. |

## source

| Campo | Significato |
| --- | --- |
| `project_name` | Nome simbolico del progetto. |
| `project_root` | Percorso assoluto d'origine (informativo). |
| `client` | Client d'origine (es. Cowork desktop Windows). |
| `model` | Modello che ha generato la capsula. |
| `host` | Nome host della macchina d'origine. |

## config_used

Fotografia della configurazione risolta (profilo + file + CLI) al momento
della cattura. Permette di riprodurre la capsula e di capire cosa e' stato
escluso e perche'.

| Campo | Significato |
| --- | --- |
| `profile` | Profilo base: backup-completo / trasporto-leggero / solo-governo / inventario. |
| `naming_template` | Template del nome bundle con segnaposto. |
| `include` | Glob di inclusione (vuoto = tutto). |
| `exclude` | Glob di esclusione. |
| `exclude_dirs` | Cartelle escluse aggiuntive (per nome). |
| `embed` | Policy per ruolo: `{embed: bool, max_mb: numero}`. |
| `viewer` | Se il viewer HTML e' stato incorporato. |

## governance

| Campo | Significato |
| --- | --- |
| `rules_version` | Versione delle regole generali in vigore (es. v.1.1). |
| `classification` | PUBBLICO / USO INTERNO / RISERVATO / RISERVATISSIMO. |
| `derogations` | Elenco deroghe registrate. |
| `files` | File di governo riconosciuti, con `path`, `sha256`, `bytes`, `encoding`, `line_ending`. |

## environment

| Campo | Significato |
| --- | --- |
| `os` | Sistema operativo e host d'origine. |
| `runtimes` | Interpreti/runtime con versione (python, node, java, ...). |
| `compilers` | Compilatori/toolchain con versione. |
| `libraries` | Librerie inventariate: `name`, `version`, `manager`. |
| `session_mcp_connectors` | MCP/connettori attivi nella sessione d'origine (forniti da Claude). |
| `session_skills_loaded` | Skill caricate nella sessione d'origine. |
| `session_plugins` | Plugin attivi nella sessione d'origine. |
| `probed_utc` | Quando e' stato eseguito il probe. |

## knowledge

| Campo | Significato |
| --- | --- |
| `file_count` | Numero totale di file inventariati. |
| `total_bytes` | Somma dei byte. |
| `files` | Inventario completo (vedi voce sotto). |
| `conversation_synthesis` | `decisions`, `blockers_resolved`, `milestones`, `next_steps`, `open_questions`. |

## components

Lista di componenti incorporati. Ogni voce:

| Campo | Significato |
| --- | --- |
| `type` | `skill` / `attachment` / `document` / `tool` / `conversation` (trascrizione ed elementi della conversazione, modo migrazione). |
| `name` | Nome del componente (sanificato per filesystem e zip). |
| `origin_path` | Percorso d'origine assoluto (informativo). |
| `note` | Annotazione libera o null. |
| `missing_at_capture` | `true` se il percorso non esisteva alla cattura (nessun file incorporato). |
| `file_count`, `total_bytes` | Conteggi dei file del componente. |
| `files` | Voci `{path, bytes, sha256}` con path relativo al componente; il contenuto e' in `components/<type>/<name>/<path>`. |

Al ripristino: estrazione verificata in `<target>/components/<type>/<name>/`
(saltabile con `--no-components`); per le skill, `--install-skills <DIR>`
installa o aggiorna i pacchetti nella cartella skill indicata con backup dei
file sostituiti.

## required_components

Elenchi testuali, ciascuno una checklist al ripristino:
`skills`, `plugins`, `mcp_connectors`, `folders`. Restano i metadati di
riferimento per cio' che non e' incorporabile come file (server MCP, plugin).

## integrity

| Campo | Significato |
| --- | --- |
| `manifest_sha256` | SHA-256 del manifest serializzato con chiavi ordinate, escluso questo blocco. |
| `file_count` | Ridondanza di controllo. |
| `total_bytes` | Ridondanza di controllo. |

## Voce di file in knowledge.files

| Campo | Significato |
| --- | --- |
| `path` | Percorso relativo POSIX rispetto alla radice del progetto. |
| `name` | Nome del file. |
| `role` | `governance` / `code` / `document` / `data` / `binary` / `other`. |
| `bytes` | Dimensione in byte. |
| `sha256` | Hash SHA-256 esadecimale. |
| `encoding` | Encoding rilevato sul primo MiB, o `binary`. |
| `line_ending` | `CRLF` / `LF` / `CR` / `mixed` / `none` / `n/a` (sul primo MiB). |
| `embedded` | `true` se il contenuto e' incluso in `payload/`. |

## Validazione minima al ripristino

`restore.py` rifiuta (exit 3) i manifest che non soddisfano: schema fra quelli
supportati; `source.project_name` presente; `knowledge.files` lista di voci con
`path` relativo sicuro (niente assoluti, `..` o lettere di unita') e `sha256`
di 64 caratteri esadecimali; `file_count` coerente col numero di voci; se
presente, blocco `components` con `type` ammesso, `name` presente e voci
`files` con path sicuri e hash a 64 esadecimali.
