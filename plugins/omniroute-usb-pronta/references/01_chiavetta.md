# 01. Preparare la chiavetta

## Che cosa serve

Una chiavetta USB 3 con almeno 1 GB libero. Il formato exFAT va bene per tutti i sistemi. Ogni sistema occupa da 250 a 350 MB circa.

| Computer in cui si userà | Valore per `--sistemi` |
|---|---|
| PC Windows comune | `win32-x64` |
| Windows con processore ARM | `win32-arm64` |
| Mac con processore Apple | `darwin-arm64` |
| Mac con processore Intel | `darwin-x64` |
| Linux comune | `linux-x64` |
| Linux ARM | `linux-arm64` |
| Alpine e simili | `linux-x64-musl`, `linux-arm64-musl` |

Più valori si separano con la virgola. Senza `--sistemi` si prende quello del computer in uso.

## Comandi

```
python scripts/chiavetta.py crea --cartella E:\ClaudeCode --sistemi win32-x64,darwin-arm64 --uso account
python scripts/chiavetta.py verifica --cartella E:\ClaudeCode
```

Claude Code, versione 2.1.352, si scarica dal sito di Anthropic. Ogni file viene confrontato con l'impronta registrata nella skill e scartato se diversa.

## Che cosa contiene

| Percorso | Contenuto |
|---|---|
| `AVVIA.bat`, `avvia.ps1` | Avvio su Windows |
| `avvia.sh` | Avvio su Linux e macOS |
| `programmi/` | Claude Code, una cartella per sistema |
| `dati/avvio.conf` | Uso, indirizzo, modello e contesto; nessuna chiave |
| `dati/claude/` | Impostazioni, conversazioni e, con `account`, l'accesso |
| `lavoro/` | Cartella di lavoro predefinita |

## Modificarla in seguito

- **Aggiungere un sistema**: ripeti `crea` con la stessa cartella e il nuovo `--sistemi`. Quanto è già presente resta, dati compresi.
- **Riparare**: ripeti `crea` sulla stessa cartella; riscarica solo i file mancanti o alterati e ripristina i lanciatori.
- **Cambiare uso o modello**: `configura`. Cambiando uso, indirizzo e modello tornano ai valori iniziali se non li indichi.
- **Aggiornare Claude Code**: serve una nuova versione di questa skill, poi `crea` sulla stessa cartella. L'aggiornamento automatico è spento, perché scaricherebbe file non controllati.
- **Duplicarla**: prepara una seconda chiavetta con `crea`. Copiare la prima copierebbe anche conversazioni e accessi.
