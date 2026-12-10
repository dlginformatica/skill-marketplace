---
titolo: CHANGELOG skill ricerca-internet
classificazione: USO INTERNO
---

# CHANGELOG skill ricerca-internet

## 1.1.1 — 2026-12-07

- **Riservatezza (mandato dell'11 giugno 2026).** La voce 1.1.0 di questo registro citava fra virgolette le formule rimosse, riproducendo la sigla aziendale: ora le descrive senza riportarla. Nessun'altra modifica; numeri di versione allineati in `SKILL.md` e `LICENSE.txt`.

## 1.1.0 — 2026-12-07

- **Mandato dell'11 giugno 2026 (B1).** `LICENSE.txt` riscritto con il solo nome del creatore come titolare (clausole invariate nella sostanza, comprese whitelist e acquisti; tolti indirizzo di posta e denominazione societaria); `license` del frontmatter allineata; negli esempi YAML il responsabile è «Redazione Alfa»; nei documenti le formule che citavano la sigla aziendale (formato compatto, manualistica tecnica e simili) sono rese generiche.
- **Sicurezza (SEC1–SEC3).** Nuova sezione 4-bis in `SKILL.md`: pagine come dati, URL come argomenti, dipendenze delimitate. `verifica_link.py` (`http_get`) e `fetch_youtube_transcript.py` (`scarica_vtt`) accettano solo indirizzi http e https; la chiamata a yt-dlp passa l'URL dopo `--`. `build_registro.py` indica `pyyaml>=6,<7`.
- **Confini (B3).** La description esclude le ricerche lunghe con rapporto (hyperresearch-cowork, deep-research).
- **Prove di esecuzione (7 dicembre 2026, Linux).** `http_get`: 3 valori rifiutati su 3 (`file:///etc/passwd`, `ftp://x`, `-o x`), 1 GET https riuscita (HTTP 200). `scarica_vtt`: 2 valori rifiutati su 2 senza avviare yt-dlp. `build_registro.py --selftest`: 11/11 superati. `py_compile` superato su tutti gli script.
- **Identità (B4)** in questo file (sotto). Il ritiro delle due skill unificate (`ricerca-informazioni-internet`, `ricerca-materiale-acquistabile`, B2) è proposto nel piano e spetta al titolare.

## Patch del 2026-08-11 — correzioni post-collaudo (ciclo A)

Rilievi 2.1 e 2.2 del collaudo del ciclo A (`notes/collaudo-ciclo-a.md`). La versione della skill resta **1.0.0**: sono correzioni interne alla prima release, non ancora distribuita.

- `scripts/verifica_link.py` — **il corpo delle risposte di errore non viene piu' scartato**. `http_get()` leggeva `e.code` e buttava via `e.read()`: `mediaworld.it` rispondeva 403 con 5.578 byte di corpo diagnostico che finivano nel nulla. Ora il corpo (primi 500 KB) e il content-type vengono conservati anche per le risposte 4xx/5xx, e il passaggio 1 riporta byte ricevuti ed `estratto_corpo` (testo senza tag, primi 300 caratteri).
- `scripts/verifica_link.py` — **nuovo stato intermedio `da_verificare_manualmente`**, distinto da `scartato`. Copre il caso «pagina raggiungibile ma verifica automatica impedita»: `bot_block` (marcatori Cloudflare/Akamai/DataDome/captcha/«just a moment»/«enable JavaScript» nel corpo, oppure stato 401, 403, 406, 409, 429, 503) e `contenuto_non_analizzabile` (HTTP 200 con corpo sotto i 1.500 byte, shell JavaScript). Gli stati di risorsa assente (400, 404, 410, 451) e i fallimenti di rete restano `scartato`, e resta `scartato` anche la pagina leggibile che semplicemente non soddisfa i requisiti: lo stato nuovo non rende la verifica piu' permissiva. Il rapporto espone `esito_finale`, `motivo_esito` e `flag_verifica_manuale`. Codici di uscita: 0 accettato/con riserva, 1 scartato, **2 da verificare manualmente**.
- `scripts/quality_gate.py` — lo stato intermedio e' propagato al gate della modalita' materiale: una voce con `esito_verifica: da_verificare_manualmente` (o `flag_verifica_manuale: true`) genera warning invece dell'errore bloccante sul punteggio < 3, che in quel caso non e' probante (stato GIALLO, non ROSSO); `esito_verifica: scartato` e un valore non riconosciuto restano errori bloccanti.
- `templates/materiale/lista-materiale.yaml.tpl` — documentati i campi `esito_verifica` e `motivo_verifica` e aggiunto l'ESEMPIO 5 (store tier 1 con blocco anti-bot, verifica manuale pendente).
- `docs/materiale/protocollo-verifica-acquistabilita.md` — sezione «Esito finale e punteggio» riscritta con i quattro esiti, i due motivi, il trattamento nel gate e i codici di uscita.
- Ri-prove: `verifica_link.py --selftest` **18/18 SUPERATO** (8 casi storici + 10 nuovi sullo stato intermedio); `quality_gate.py --selftest` **17/17 SUPERATO** (10 storici + 7 nuovi sul registro); prova end-to-end su server HTTP locale con sei endpoint (200 completo, 403 con challenge, 404 con corpo, 200 shell JS, 200 senza pattern, 429) — esiti e codici di uscita tutti come attesi.

## Versione 1.0.0 — 2026-08-06

Prima release della skill unificata. Nasce dalla **fusione di due skill gemelle**, entrambe alla versione 1.0.1 del 2026-08-06 (release di manutenzione del Ciclo A):

- `ricerca-informazioni-internet` 1.0.1 → **modalità `fonti`**;
- `ricerca-materiale-acquistabile` 1.0.1 → **modalità `materiale`**.

Le due cartelle originali restano come sorgenti storiche; tutte le correzioni del Ciclo A (rimozione dei byte NUL, bug della verifica link, whitelist verificata, riferimenti normativi corretti, MANIFEST completi) sono incorporate qui. La numerazione riparte da 1.0.0 perché l'artefatto è nuovo: le due 1.0.1 restano leggibili nei rispettivi CHANGELOG di origine.

### Architettura

- `SKILL.md` diventa **router di modalità + nucleo comune**: identificazione della modalità dai trigger, regola di disambiguazione, obbligo di chiedere quando la richiesta è ambigua, nucleo comune scritto una volta sola (piano, registro, ciclo, conferma, versionamento a grafo con SHA-256, quality gate, chiusura in cinque azioni, trasparenza e tono), schede compatte delle due modalità, limiti dichiarati. Da 13.367 + 15.214 = 28.581 byte complessivi delle due skill a un solo file di circa 8,9 KB (−69%).
- Contenuti specifici riorganizzati on-demand sotto `docs/fonti/` e `docs/materiale/`; nucleo condiviso sotto `docs/comune/`. Nessun contenuto sostanziale perduto: la tassonomia delle 12 classi, la scala di affidabilità, il protocollo di verifica in quattro passaggi, le tre whitelist e le regole di fattura elettronica sono conservati integralmente.
- `templates/` e `examples/` separati per modalità; `templates/schema-affidabilita.md` spostato in `docs/fonti/schema-affidabilita.md` (è documentazione, non un template da istanziare).
- Una sola `description` (895 byte) per entrambe le famiglie di trigger, con le esclusioni verso il resto del parco skill: ricerca normativa e giurisprudenziale, acquisti PA su MePA/Consip, BoM elettroniche KiCad, repurposing editoriale.

### Script

- **Unificati e parametrici** con `--modalita`: `init_db.py` (schemi delle due modalità più `entrambe`), `quality_gate.py` (entrambe le regole di gate conservate), `build_registro.py` (fusione di `build_bibliografia.py` e `build_lista_materiale.py`).
- `build_registro.py` importa lo schema da `init_db.py` (un solo punto di verità, come già corretto nella gemella materiale) e usa il file temporaneo con suffisso di processo rimosso dopo la copia; accetta gli alias storici `--titolo-sessione` e `--titolo-versione` per `--titolo`.
- `quality_gate.py` conserva le due regole di stato divergenti (fonti: i warning non fanno stato, ROSSO oltre 5 errori; materiale: VERDE solo senza warning, ROSSO oltre 3 errori) e unifica i codici di uscita a 0 = VERDE, 1 = GIALLO, 2 = ROSSO.
- Restano specifici: `search_web_targeted.py` e `fetch_youtube_transcript.py` (fonti), `classifica_piattaforma.py` e `verifica_link.py` (materiale). `verifica-link.py` è rinominato `verifica_link.py` (nome importabile, coerente con gli altri); tutti i riferimenti sono aggiornati.
- Self-test offline aggiunti a `init_db.py`, `build_registro.py`, `quality_gate.py`, accanto a quello già presente in `verifica_link.py`.

### Promesse non mantenute, corrette in questa release

- **SHA-256**: dichiarato esplicitamente come hash del file di registro YAML, non delle pagine web. Detto in `SKILL.md`, in `docs/comune/versionamento.md` e nella docstring di `build_registro.py`.
- **Archiviazione**: le istruzioni non eseguibili (screenshot della pagina renderizzata, `wget --page-requisites`, download video) sono sostituite da ciò che la skill sa fare davvero: testo estratto via WebFetch, PDF e trascrizioni come file, più URL di archivio pubblico (Wayback Machine, archive.today) nel nuovo campo facoltativo `archivio_pubblico_url`, presente anche nella tabella `fonti_registrate`.
- **Conferma dell'operatore**: accanto al regime *puntuale* (una conferma per voce, insostenibile su sessioni ampie) è introdotto il regime *batch* dichiarato in piano, con marcatura `da_rivedere: true` dei soli casi dubbi e revisione finale unica; il regime è riportato nel rapporto di quality gate (`--regime-conferma`).
- **Conteggio piattaforme**: la description della vecchia skill materiale dichiarava «51 piattaforme» contro le 47 verificate (IT 17, EU 18, mondo 12). La nuova description non usa numeri; il conteggio verificato compare in `SKILL.md` e nei documenti di whitelist.

### Frontmatter e metadati

`name: ricerca-internet`, `metadata.version: 1.0.0`, `metadata.updated: 2026-08-06`; chiavi di primo livello limitate al set `{name, description, license, allowed-tools, compatibility, metadata}`. `MANIFEST.md` ricalcolato dopo tutte le modifiche (byte e SHA-256 reali, non contiene il proprio hash).

## Versioni di provenienza

### ricerca-informazioni-internet 1.0.1 — 2026-08-06

Manutenzione: rimozione di 514 byte NUL in coda a `SKILL.md` con ricostruzione dichiarata della chiusura; MANIFEST completato; `quality_gate.py` non somma più i warning agli errori; riferimenti a template inesistenti corretti; `fetch_youtube_transcript.py` con selezione reale della lingua dei sottotitoli; typo `domino` → `dominio`; `allowed-tools` dei comandi corretti a `Bash`/`WebFetch`.

### ricerca-informazioni-internet 1.0 — 2026-05-21

Prima release universale: registro fonti a 15 campi, tassonomia chiusa di 12 classi piattaforma, scala di affidabilità 1-5, versionamento a grafo `r.x.y` con SHA-256, cinque script, quattro documenti operativi.

### ricerca-materiale-acquistabile 1.0.1 — 2026-08-06

Manutenzione: rimozione di 480 byte NUL in coda a `SKILL.md` con ricostruzione dichiarata; bug critico di `verifica-link.py` corretto (la HEAD riuscita lasciava il body vuoto e faceva fallire i passaggi 2-4) con limite di 3 redirezioni e self-test offline; whitelist allineata al fact sheet verificato (rimossi misco.eu, gearbest.com, carparts-cat.com, elettromedia.it, komplett.de; distrelec.it → it.rs-online.com; mouser e digikey spostati al tier mondo; totali 17/18/12 = 47); riferimenti normativi corretti (Dir. (UE) 2019/771, D.L. 36/2022 per l'e-fattura dei forfettari, D.L. 331/1993 per il reverse charge, base giuridica IOSS); `build_lista_materiale.py` allineato allo schema condiviso di `init_db.py`.

### ricerca-materiale-acquistabile 1.0 — 2026-05-21

Prima release universale: lista materiali a 16 campi, gerarchia geografica obbligatoria a tre tier, protocollo di verifica acquistabilità in quattro passaggi con punteggio 0-4, vocabolario chiuso di 11 categorie merceologiche, versionamento `l.x.y` con SHA-256, cinque script, sette documenti operativi.

## Versioni previste future

- 1.1: estensione della tassonomia fonti (`blog_aziendale_ufficiale`, `whitepaper_corporate`, `repository_codice_pubblico`, `dataset_pubblico`); integrazione con API di prezzi storici per la modalità materiale.
- 1.2: richiesta automatica di istantanea agli archivi pubblici; verifica programmata della disponibilità con avviso di out-of-stock.
- 2.0: orchestrazione multi-sessione con dashboard di stato di bibliografia, BoM e budget.

Fine CHANGELOG skill ricerca-internet.

---

IDENTITÀ: ricerca-internet v1.1.1 — codice 94FBEE — gate 2026-12-07
