# Registro delle ritarature (memory/tuning-log.md)

Un blocco per round del meta-loop (stazione 10). Il blocco si scrive alla chiusura del round, dopo la decisione del firmatario, e non si modifica più: un ripensamento è un round nuovo. La stessa sintesi (parametri, motivazioni, campione) va nel CHANGELOG del progetto con la voce «ritaratura n. K del AAAA-MM-GG».

## Ritaratura n. K — AAAA-MM-GG

| Campo | Valore |
|---|---|
| Contenuti dall'ultimo round | N (soglia `parameters_loop.every_n_contents`) |
| Campione | file JSON di `memory.py weights` e `memory.py gap` (percorso), numerosità per fonte/hook, contenuti esclusi perché senza rilevazione |
| Prompt eseguiti | `pantheon.py tuning-prompts <dir>`: un file per esperto, eseguiti in contesti separati |
| Config archiviato | `config-history/<data>-ritaratura-K.yaml` (da `validate_config.py --archive`) |

### Osservazioni (analista)

| Parametro | Che cosa dicono i dati | Casi a supporto | Forza |
|---|---|---|---|
| `intake.sources[].weight` (id) | … | n | alta / media / bassa |

### Obiezioni (scettico)

| Osservazione | Spiegazione alternativa | Campione minimo per crederci |
|---|---|---|
| … | … | n |

### Linea (caporedattore)

Coerenza con voce e pillar; veti motivati sulle proposte che spostano l'identità editoriale.

### Proposte

| Parametro | Attuale | Proposto | Variazione | Motivazione con i numeri | Favorevoli | Contrari |
|---|---|---|---|---|---|---|
| … | … | … | ≤ `max_change_per_round` | … | … | … |

### Validazione

`validate_config.py` sulla copia con le proposte applicate: VALIDO / errori e correzioni.

### Esito

Decisione del firmatario per ogni proposta (approvata, respinta, rinviata) con la data; parametri effettivamente cambiati; effetto atteso e come si verificherà al round successivo.
