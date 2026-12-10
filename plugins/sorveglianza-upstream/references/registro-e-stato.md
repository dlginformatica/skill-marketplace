# Registro degli upstream e file di stato

Riferimento della **Fase 1** (lettura dello stato) e della coda della **Fase 5**
(riscrittura dello stato). Leggilo quando devi trovare, creare, interpretare o
aggiornare il file di stato, oppure quando devi **registrare un nuovo
upstream**.

---

## 1. Dove vive il file di stato

Il file si chiama **`UPSTREAM-STATE.json`** e vive nella **cartella di progetto
connessa alla sessione**. Non esiste un percorso cablato: va risolto ogni volta,
perché la stessa cartella può essere montata da macchine diverse e con lettere
di unità diverse.

Procedura di risoluzione, nell'ordine:

1. `mcp__remote-devices__get_device_info` → campo `connectedFolders`. È l'elenco
   delle cartelle che questa sessione può leggere e scrivere.
2. Se le cartelle connesse sono **più di una**, chiedi al committente quale sia
   la cartella di progetto. Non indovinare: scrivere lo stato nella cartella
   sbagliata lo rende invisibile al controllo successivo.
3. Se non ce n'è **nessuna**, dillo e fermati alla sola lettura: senza cartella
   connessa il controllo si può comunque fare (Fasi 2-4, con i dati del registro
   che il committente incolla o che tieni in sessione), ma **lo stato non si può
   né leggere né riscrivere**. Dichiaralo nel rapporto.
4. Cerca `UPSTREAM-STATE.json` nella radice della cartella di progetto
   (`mcp__remote-devices__device_list_dir`). Se non c'è, cercalo un livello
   sotto, in `latest/`.
5. Se non esiste da nessuna parte, **proponi di crearlo** partendo da
   `esempi/stato-upstream.esempio.json` di questa skill. Non crearlo d'ufficio:
   il committente deve sapere che nella sua cartella comparirà un file nuovo.

Per **leggerlo**: `mcp__remote-devices__device_stage_files` (lo copia
nell'ambiente di questa sessione) oppure `mcp__remote-devices__device_bash` con
un `cat`. Per **riscriverlo**: scrivi la versione nuova in questo ambiente,
`SendUserFile`, poi `mcp__remote-devices__device_commit_files` verso il percorso
di origine — passando `expectedMtimeMs` restituito dallo stage, così se il
committente ha modificato il file nel frattempo la scrittura viene rifiutata
invece di sovrascriverlo.

> **Unica scrittura automatica possibile.** Il ponte del dispositivo scrive
> **soltanto** dentro le cartelle di progetto connesse. Non esiste alcuna via
> per scrivere nell'ambiente delle skill installate: i bundle ricostruiti si
> consegnano con `SendUserFile` e li salva il committente con un clic. Vedi
> `references/consegna-e-manutenzione.md`.

---

## 2. Schema del file di stato

```json
{
  "schema": "sorveglianza-upstream/1",
  "aggiornato": "2026-08-06",
  "manutentore": "Gaetano Giarrusso",
  "upstream": [
    {
      "id": "beccaria",
      "stato_sorveglianza": "sorvegliato",
      "titolo": "plugin beccaria (BeccarIA) di Michele Loi",
      "autore_upstream": "Michele Loi",
      "repo_url": "https://github.com/MicheleLoi/legal-tech-cowork",
      "branch": "main",
      "licenza_dichiarata": "AGPL-3.0-only",
      "licenza_campo_manifesto": "license",
      "manifesto_url": "https://raw.githubusercontent.com/.../plugin.json",
      "manifesto_campo_versione": "version",
      "marketplace_manifesto_url": "https://raw.githubusercontent.com/.../marketplace.json",
      "albero_api_url": "https://api.github.com/repos/.../git/trees/main?recursive=1",
      "prefisso_skill_upstream": "beccaria/skills/",
      "url_skill_raw": "https://raw.githubusercontent.com/.../skills/{skill}/SKILL.md",
      "skill_attese": ["verifica-fonti", "catalogo", "..."],
      "versione_upstream_di_derivazione": "4.2.1",
      "versione_derivata_installata": "4.2.1-dlg.1",
      "data_conversione": "2026-08-06",
      "ultimo_controllo": "2026-08-06",
      "esito_ultimo_controllo": "AGGIORNAMENTO",
      "file_sorgente": [
        {
          "path": "skills/verifica-fonti/SKILL.md",
          "url_raw": "https://raw.githubusercontent.com/.../verifica-fonti/SKILL.md",
          "byte_sorgente_conversione": 28474,
          "sha256_sorgente_conversione": "c69b4...",
          "sha256_upstream_alla_derivazione": null
        }
      ],
      "patch_locali": [
        {
          "id": "chrome-tool-names",
          "stato": "attiva",
          "file": "skills/verifica-fonti/SKILL.md",
          "descrizione": "nomi tool Chrome MCP errati",
          "sonda": {
            "url": "https://raw.githubusercontent.com/.../verifica-fonti/SKILL.md",
            "regex": "mcp__Claude_in_Chrome__",
            "presente_significa": "da_riapplicare"
          }
        }
      ],
      "bundle_derivati": [
        {
          "nome": "beccaria-verifica-fonti",
          "versione_derivata": "4.2.1-dlg.1",
          "da_skill_upstream": "verifica-fonti",
          "file": ["SKILL.md", "ATTRIBUZIONE.md"]
        }
      ],
      "note": "testo libero"
    }
  ]
}
```

### Campi, uno per uno

| Campo | Obbligatorio | A che serve |
|---|---|---|
| `schema` | sì | Identifica la versione dello schema. Se leggi uno schema che non conosci, dillo e non riscrivere il file alla cieca. |
| `aggiornato` | sì | Data dell'ultima riscrittura del registro (ISO `AAAA-MM-GG`). |
| `manutentore` | no | Chi tiene i bundle derivati. |
| `id` | sì | Identificativo breve dell'upstream, usato nei comandi (`--upstream beccaria`). |
| `stato_sorveglianza` | sì | `sorvegliato` (entra nel controllo di routine), `candidato` (registrato ma non ancora verificato: **escluso** dal controllo), `sospeso`, `archiviato`. |
| `titolo`, `autore_upstream` | sì | Servono all'attribuzione nei bundle ricostruiti. |
| `repo_url`, `branch` | sì | Il repository e il ramo osservati. Se il ramo di default cambia a monte, il controllo va rifatto sul ramo nuovo. |
| `licenza_dichiarata` | sì | La licenza su cui poggia la liceità della derivazione. **Va riverificata a ogni ricostruzione** (vedi § 4). |
| `licenza_campo_manifesto` | no | Il campo del manifesto da cui rileggere la licenza (di norma `license`). |
| `manifesto_url` | sì | URL **raw** del manifesto da cui si legge la versione. Non l'URL della pagina HTML del repo: quella cambia impaginazione e non è confrontabile. |
| `manifesto_campo_versione` | sì | Nome del campo (`version`, oppure annidato: `metadata.upstream_version`). |
| `marketplace_manifesto_url` | no | Manifesto del marketplace, se l'upstream ne ha uno: la descrizione del plugin può cambiare lì senza che cambi la versione. |
| `albero_api_url` | no | API che restituisce l'elenco completo dei file. Se manca o fallisce, si ricade sulle sonde raw (§ 3). |
| `prefisso_skill_upstream` | con l'albero | Prefisso dei path da cui ricavare i nomi delle skill (`beccaria/skills/`). |
| `url_skill_raw` | sì | Modello di URL raw con il segnaposto `{skill}`. È la via di riserva e la via delle sonde delle patch. |
| `skill_attese` | sì | I nomi delle skill a monte attesi. Il confronto con quelli trovati produce il verdetto STRUTTURA CAMBIATA. |
| `versione_upstream_di_derivazione` | sì | **Il perno del confronto**: la versione upstream da cui sono stati derivati i bundle installati. Se manca, il verdetto è NON VERIFICABILE, mai ALLINEATO. |
| `versione_derivata_installata` | sì | La versione dei bundle locali, forma `<upstream>-dlg.<n>`. |
| `data_conversione`, `ultimo_controllo`, `esito_ultimo_controllo` | sì | Storia minima: quando si è convertito, quando si è controllato l'ultima volta e con che esito. |
| `file_sorgente[]` | sì | Un record per ogni file dell'upstream che entra nella conversione. Vedi sotto. |
| `patch_locali[]` | sì | Le correzioni locali da riapplicare. Dettaglio in `references/patch-locali-beccaria.md`. |
| `bundle_derivati[]` | sì | I bundle prodotti, con nome, versione derivata, skill upstream di provenienza e file che li compongono. |

### `file_sorgente[]` — i due hash, e perché sono due

- `sha256_sorgente_conversione` — hash del file **effettivamente usato** come
  sorgente della conversione (per beccaria: la copia locale già patchata nel
  Ciclo A). Serve a rilevare la **deriva locale**: se il file locale non ha più
  questo hash, qualcuno l'ha toccato dopo la conversione e la ricostruzione non
  parte dalla base che credi.
- `sha256_upstream_alla_derivazione` — hash del file **raw a monte** alla
  versione di derivazione. Serve a dire *quali file sono cambiati* fra due
  versioni upstream, che è il cuore della Fase 4.

Può essere `null`: per beccaria lo è, perché alla conversione (2026-08-06) gli
hash upstream non erano stati catturati e la 4.2.1 non è più recuperabile da
`main`. **Regola:** hash assente ⇒ non si deduce nulla; il confronto ricade
sulla versione e sulla lettura dei file, e il rapporto lo dichiara. Non
inventare un "nessuna differenza" da un hash che non hai.
**Ogni ricostruzione registra gli hash upstream del momento**, così dal giro
successivo il confronto per file diventa esatto.

---

## 3. Aggiungere un nuovo upstream

La skill è generica: `beccaria` è il primo soggetto registrato, non l'unico
possibile. Un secondo caso già noto al committente è il plugin
**`kicad-happy-cowork`** (port Cowork della skill `kicad-happy` di **Andrew
Klofas**, licenza **MIT**, repo dichiarato nel manifesto locale del port).

**Questa skill non contiene gli URL di `kicad-happy` e non deve inventarli.**
La voce di beccaria è affidabile perché ogni suo URL è stato provato uno per uno
prima di essere scritto nel registro. Per un upstream nuovo si fa lo stesso:

1. Registra la voce con `"stato_sorveglianza": "candidato"` e i soli dati certi
   (id, autore, licenza dichiarata dal port locale, repo se lo dichiara il
   manifesto locale). Da `candidato` la voce **non entra** nel controllo di
   routine: non può produrre falsi "ALLINEATO".
2. **Verifica il ramo di default** del repository: `main` non è garantito.
3. **Prova il manifesto**: recupera l'URL raw candidato e controlla che
   restituisca JSON e che il campo versione esista davvero. Annota il nome esatto
   del campo.
4. **Prova l'elenco dei file** (API albero). Se risponde `403` o è `truncated`,
   annotalo: si userà la via delle sonde raw, che vede solo i path noti.
5. **Prova ogni path di skill** con l'URL raw: uno per uno, non a campione.
   Quelli che rispondono `200` sono i `skill_attese`.
6. **Verifica la licenza** nel manifesto e nel file `LICENSE` del repo, e
   controlla che sia compatibile con la derivazione che hai in mente (MIT e
   AGPL-3.0 lo sono, con obblighi diversi: MIT chiede la conservazione della
   nota di copyright, AGPL chiede anche l'annotazione delle modifiche).
7. Solo quando tutti i punti sopra hanno un riscontro, porta la voce a
   `"stato_sorveglianza": "sorvegliato"` e scrivi la data della verifica in
   `note`.

Un upstream che non è un plugin Claude si registra allo stesso modo: cambiano
solo `manifesto_url`/`manifesto_campo_versione` (può essere un `package.json`,
un `pyproject.toml` esposto in raw, un file `VERSION`) e i path dei file
sorgente.

---

## 4. Licenza: si riverifica sempre

A **ogni** ricostruzione, prima di toccare i bundle, rileggi la licenza a monte
dal manifesto e dal file `LICENSE` del repository e confrontala con
`licenza_dichiarata`.

Se è cambiata — anche solo da `AGPL-3.0-only` ad `AGPL-3.0-or-later`, a maggior
ragione verso una licenza proprietaria o "source available" — **fermati**. Non
ricostruire niente. Riferisci: licenza vecchia, licenza nuova, dove l'hai letta,
e che la liceità della derivazione dipende da quella. È una decisione del
committente, non tua.

Nel caso simmetrico (upstream che passa a una licenza *più* permissiva) si
procede, ma si aggiorna `licenza_dichiarata` e si dichiara il cambio nei file
`ATTRIBUZIONE.md`: quelli citano la licenza per versione upstream, e devono
restare veri.
