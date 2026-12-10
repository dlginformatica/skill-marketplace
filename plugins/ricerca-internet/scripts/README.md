---
titolo: Script della skill ricerca-internet
versione: 1.0.0
data: 2026-08-06
classificazione: USO INTERNO
---

# Script della skill ricerca-internet

## Inventario

Sette script Python autosufficienti, eseguibili dall'agente tramite Bash o da operatore da riga di comando. Python 3.10 o superiore; dipendenze esterne dichiarate in `README.md`. Tre script sono **unificati e parametrici** (`--modalita fonti|materiale`), quattro sono specifici di una modalità.

| Script | Modalità | Funzione |
|---|---|---|
| `init_db.py` | entrambe | Schema SQLite idempotente |
| `build_registro.py` | entrambe | Bibliografia o lista versionata + registrazione in DB |
| `quality_gate.py` | entrambe | Quality gate di chiusura versione |
| `search_web_targeted.py` | fonti | Normalizzazione query site-restricted |
| `fetch_youtube_transcript.py` | fonti | Trascrizione YouTube via yt-dlp |
| `classifica_piattaforma.py` | materiale | Tier geografico e fattura attesa |
| `verifica_link.py` | materiale | Protocollo di acquistabilità in 4 passaggi |

## init_db.py

Crea o aggiorna lo schema delle tabelle della skill. `--modalita fonti|materiale|entrambe` (default `entrambe`), `--db`, `--progetto`, `--selftest`. Idempotente: eseguibile più volte senza danni. È l'unico punto di verità dello schema, importato anche da `build_registro.py`.

## build_registro.py

Fusione di `build_bibliografia.py` e `build_lista_materiale.py` delle skill gemelle. Legge il registro YAML della modalità (chiave `fonti` o `voci`), applica i filtri, genera il Markdown raggruppato (per classe di piattaforma o per categoria merceologica), calcola lo SHA-256 **del file di registro YAML**, scrive copia di lavoro e snapshot versionato, registra la versione nel grafo.

Argomenti: `--modalita`, `--registro`, `--output`, `--db`, `--versione`, `--parent`, `--titolo` (alias storici `--titolo-sessione` e `--titolo-versione`), `--descrizione`, `--operatore`, `--progetto`, `--budget` (solo materiale), `--filter` (ripetibile), `--selftest`.

Filtri per modalità `fonti`: `affidabilita_min`, `lingua`, `piattaforma`. Filtri per modalità `materiale`: `tier_max`, `fattura_min`, `prezzo_max`, `punteggio_min`, `categoria`. Qualunque altra chiave è confrontata per uguaglianza sul campo omonimo.

Pattern `build_in_tmp_copy_to_mount`: database temporaneo in `/tmp` con suffisso di processo, copiato sul mount e rimosso a fine esecuzione.

## quality_gate.py

Verifica formale di chiusura. Conserva le due regole di gate divergenti delle skill di origine:

- `--modalita fonti`: piano presente, 15 campi obbligatori, affidabilità in scala 1-5, archiviazione locale esistente (warning), sessione in DB con SHA-256 valido, snapshot bibliografia presente. VERDE con 0 errori, ROSSO oltre 5 errori, GIALLO altrimenti; i warning non concorrono allo stato.
- `--modalita materiale`: piano presente, 16 campi obbligatori, punteggio ≥ 3 per le voci primarie, verifica link entro N giorni (`--giorni-validita`, default 30, warning), alternativa per le voci non monopoliste (warning), versione in DB con SHA-256 valido e budget non sforato, snapshot lista presente. VERDE solo con 0 errori e 0 warning, GIALLO fino a 3 errori, ROSSO oltre.

In entrambe le modalità le voci marcate `da_rivedere: true` (regime batch non ancora revisionato) producono un warning. `--regime-conferma puntuale|batch` è riportato nel rapporto. Codici di uscita: 0 VERDE, 1 GIALLO, 2 ROSSO.

## search_web_targeted.py

Normalizza una query per una classe di piattaforma e produce la sintassi Google site-restricted o libera da sottoporre a WebSearch. Non esegue la ricerca: prepara la query. Argomenti: `--piattaforma`, `--query`, `--dominio`, `--lingua`, `--periodo`, `--output`.

## fetch_youtube_transcript.py

Estrae i sottotitoli (ufficiali o automatici) da un URL YouTube tramite yt-dlp e li converte in Markdown segmentato per blocchi di trenta secondi con timestamp ancorato; restituisce la lingua realmente ottenuta. Dipende da `yt-dlp` nel PATH.

## classifica_piattaforma.py

Classifica una piattaforma e-commerce in uno dei tre tier (italia, europa, mondo) secondo la whitelist verificata (17 + 18 + 12 voci) e restituisce l'attesa di fattura. Argomenti: `--piattaforma`, `--output`.

## verifica_link.py

Protocollo di verifica acquistabilità in quattro passaggi (presenza pagina, spedizione verso destinazione, fattura, garanzia/reso) con punteggio 0-4 ed esito finale. Il passaggio 1 esegue sempre una GET perché il body serve ai passaggi 2-4, con limite di 3 redirezioni. I passaggi 2-4 sono euristici su testo di pagina: esiti ambigui vanno marcati `flag_verifica_manuale`. Argomenti: `--url`, `--destinazione`, `--tier-piattaforma`, `--output`, `--selftest`.

## Self-test offline

```bash
python init_db.py --selftest
python build_registro.py --selftest
python quality_gate.py --selftest
python verifica_link.py --selftest
```

## Esempio di flusso completo

```bash
# 1. Inizializzazione DB (una volta per progetto)
python init_db.py --db 03_DATABASE/editorial.sqlite

# 2a. Modalità fonti: query e trascrizioni
python search_web_targeted.py --piattaforma reddit \
  --query "MG3 Hybrid+ DSP retrofit" --lingua it --output query_r.2.0_reddit_001.txt
python fetch_youtube_transcript.py --url "https://www.youtube.com/watch?v=ABC123" \
  --output 02_MEDIA/transcripts/2026-08-06_canale_titolo.transcript.md --lingua it

# 2b. Modalità materiale: classificazione e verifica
python classifica_piattaforma.py --piattaforma "norauto.it"
python verifica_link.py --url "https://www.norauto.it/p/audison-voce-avk3" \
  --destinazione "Italia" --tier-piattaforma italia --output verifica_mat-001.json

# 3. (Compilazione del registro YAML con le voci valutate)

# 4. Generazione versionata
python build_registro.py --modalita fonti --versione r.2.0 \
  --titolo "Ampliamento copertura europea" --parent r.1.0 \
  --progetto NomeProgetto --filter affidabilita_min=3
python build_registro.py --modalita materiale --versione l.2.0 \
  --titolo "Aggiornamento prezzi Q2 2026" --parent l.1.0 \
  --progetto NomeProgetto --budget 5000 \
  --filter tier_max=europa --filter fattura_min=altra_fattura

# 5. Quality gate finale
python quality_gate.py --modalita fonti --versione r.2.0 --regime-conferma batch
python quality_gate.py --modalita materiale --versione l.2.0
```

Fine README scripts versione 1.0.0.
