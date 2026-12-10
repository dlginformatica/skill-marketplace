# Manuale di installazione e uso — project-capsule

Versione della skill: 2.19.0. Manuale per gli utenti finali: installazione su
ogni canale e sistema operativo, primi passi, percorsi guidati per ogni
attività, riferimento completo di comandi e opzioni, sicurezza, FAQ e
risoluzione dei problemi.

## Indice

PARTE I — INSTALLAZIONE E PRIMI PASSI
1. Che cosa fa questa skill
2. Requisiti
3. Installazione (tutti i canali)
4. Verifica dell'installazione e primi passi
5. Aggiornamento e disinstallazione

PARTE II — PERCORSI GUIDATI (passo-passo)
6. Il primo backup di un progetto
7. Ripristinare un progetto (con preflight)
8. Trasferire l'ambiente Claude su un altro computer
9. Lavorare su più computer (sync)
10. Rigenerare un progetto con un altro modello
11. Unire due o tre progetti
12. Esportare una skill o un plugin

PARTE III — RIFERIMENTO
13. Concetti fondamentali
14. Configurazione e profili
15. Riferimento dei comandi (tutte le opzioni)
16. La GUI (cabina di comando)
17. Le interfacce HTML (viewer e configuratore)
18. Sicurezza e riservatezza
19. Exit code
20. Domande frequenti
21. Risoluzione dei problemi
22. Glossario
23. Revisioni del manuale

═══════════════════════════════════════════
PARTE I — INSTALLAZIONE E PRIMI PASSI
═══════════════════════════════════════════

## 1. Che cosa fa questa skill

project-capsule rende portabile il lavoro fatto con Claude. Fotografa
progetti e ambiente in pacchetti verificabili («capsule»), li riapre su
altri computer e sistemi operativi, li rigenera con modelli nuovi, li fonde,
li tiene sincronizzati fra più computer ed esporta skill e plugin in
pacchetti installabili. Ogni operazione è verificata con hash SHA-256, ogni
operazione rischiosa parte da una prova a secco, nulla viene mai perso in
silenzio.

Sette attività: cattura, ripristino (con preflight), migrazione fra modelli,
merge, ambiente (backup/restore integrali), sync multi-computer,
esportazione skill/plugin. Tre modi d'uso equivalenti: chiedere a Claude in
linguaggio naturale, la GUI a finestre, la riga di comando.

## 2. Requisiti

| Requisito | Dettaglio |
| --- | --- |
| Claude Cowork (o Claude Code) | per l'uso tramite Claude; la skill funziona comunque anche da sola, via GUI o comandi |
| Python 3.8 o superiore | unico requisito tecnico; nessuna libreria da installare (sola dotazione standard) |
| tkinter (per la sola GUI) | incluso in Python su Windows e macOS; su alcune distribuzioni Linux: `sudo apt install python3-tk` |
| Spazio disco | quanto i progetti da incapsulare; le capsule sono compresse |

Verifica rapida di Python: apri un terminale (Windows: PowerShell) e digita
`python --version` — serve 3.8 o più. Se manca, installa Python da
python.org (su Windows spunta «Add python.exe to PATH»).

## 3. Installazione (tutti i canali)

La skill è distribuita in due file **bit-identici** (stesso contenuto,
estensione diversa): `project-capsule.zip` e `project-capsule.skill`.
Scegli il canale che preferisci.

**Canale A — GUI di Cowork (file .zip).** Apri Cowork → Impostazioni →
Capabilities → carica `project-capsule.zip`. La skill compare nell'elenco
delle capability attive.

**Canale B — card in chat (file .skill).** Quando Claude ti presenta la
card del file `project-capsule.skill`, premi il pulsante «Salva skill»
sulla card. È il canale più rapido quando lavori in conversazione.

**Canale C — filesystem (Claude Code e installazioni manuali).** Copia la
cartella `project-capsule/` (quella che contiene SKILL.md) dentro la
cartella delle skill utente, tipicamente `~/.claude/skills/`. In
alternativa, se hai già una versione installata e la cartella delle
release: `python scripts/upgrade.py --apply --install-dir ~/.claude/skills`
fa la copia per te, con backup dei file sostituiti.

**Dove trovare i pacchetti.** Nella cartella della release (es.
`project-capsule-v2\v.2.11\`) accanto ai sorgenti; ogni pacchetto ha un
sidecar `.sha256` per verificarne l'integrità prima dell'installazione
(PowerShell: `Get-FileHash project-capsule.zip -Algorithm SHA256`).

## 4. Verifica dell'installazione e primi passi

1. **La skill risponde?** In una nuova conversazione scrivi: «fai uno
   snapshot di questo progetto». Se Claude propone una capsula, la skill è
   attiva.
2. **La GUI parte?** Da terminale, nella cartella della skill:
   `python scripts/capsule_gui.py` — si apre la finestra «project-capsule —
   cabina di comando» con nove schede.
3. **Primo snapshot in 60 secondi** (dalla GUI): scheda Cattura → «Sfoglia…»
   sulla cartella di un progetto (gli altri campi si compilano da soli) →
   profilo `backup-completo` → «Esegui cattura». Nel Log compaiono il
   comando, lo SHA-256 della capsula e `[exit 0] OK`. La capsula .zip è
   nella cartella indicata, con il viewer incorporato: estraila e apri
   `CAPSULE_VIEWER.html` per vederla nel browser.

## 5. Aggiornamento e disinstallazione

**Aggiornamento con un clic.** Nella GUI premi «Aggiorna…»: la skill
rileva l'ultima release nella cartella del progetto, ti mostra «versione in
esecuzione → più recente» e, su conferma, apre la cartella con lo zip
pronto per Impostazioni → Capabilities e riavvia la cabina di comando dalla
versione nuova. Da terminale: `python scripts/upgrade.py [--apply]
[--install-dir DIR] [--releases-root DIR]` (exit 0 già aggiornata, 10
aggiornamento disponibile/applicato, 2 errore). L'ultimo passo — il
caricamento dello zip dentro Cowork — resta un tuo clic: è una garanzia di
sicurezza del client, non un limite della skill.

**Disinstallazione.** In Cowork: Impostazioni → Capabilities → rimuovi la
skill. Installazioni filesystem: elimina la cartella
`~/.claude/skills/project-capsule/`. Le capsule prodotte restano tue e
restano leggibili: sono zip standard con manifest in chiaro.

═══════════════════════════════════════════
PARTE II — PERCORSI GUIDATI
═══════════════════════════════════════════

Ogni percorso indica i tre modi: in chat (la frase da dire a Claude), GUI
(la scheda da usare), comando (per il terminale). Il risultato è identico.

## 6. Il primo backup di un progetto

**In chat:** «Fai il backup completo di questo progetto, con le skill che
abbiamo usato e gli allegati.» Claude compila anche il contesto di sessione
(connettori, sintesi della conversazione) che gli script non possono vedere:
è il valore aggiunto del canale chat.

**GUI:** scheda Cattura → scegli progetto e destinazione → profilo
`backup-completo` → Esegui.

**Comando:**
```
python capture.py --project <DIR> --out <DIR> --profile backup-completo
```

Ottieni `PROJECT_CAPSULE_<nome>_<data>.zip` + sidecar `.sha256`. Dentro:
manifest con hash di ogni file, payload, eventuali componenti, viewer HTML.
Conserva la capsula come conserveresti un backup: è autosufficiente.

## 7. Ripristinare un progetto (con preflight)

Sequenza prudente in tre tempi, obbligatoria per capsule ricevute da terzi:

1. **Preflight** — GUI scheda Preflight (capsula + destinazione → Esegui) o
   `python preflight.py --capsule <ZIP> --target <DIR>`. Undici controlli e
   un verdetto: GO procedi; GO CON AVVERTENZE leggi i rimedi (conflitti →
   serve `--overwrite`; percorsi lunghi → destinazione più corta); NO-GO
   fermati, la capsula o la destinazione hanno un problema reale.
2. **Prova a secco** — scheda Ripristino → «Prova a secco», o il comando
   senza `--apply`: vedi esattamente cosa verrebbe scritto.
3. **Applica** — «Applica» (o `--apply`). I file già presenti e diversi non
   vengono toccati salvo `--overwrite`, che prima li salva in
   `.capsule-backup\`. Le skill incorporate si installano con
   `--install-skills <cartella skill>`.

**In chat:** «Ripristina questa capsula in D:\progetti\alfa» — Claude
esegue da solo preflight e prova a secco e ti presenta il piano prima di
applicare.

## 8. Trasferire l'ambiente Claude su un altro computer

Il perimetro, prima di tutto: viaggia tutto ciò che è file (configurazioni
di Claude Code e Cowork, skill installate, istruzioni globali, progetti
dichiarati), identico e verificato per hash. NON viaggiano tre cose che
nessuno script può fare per te, e che la checklist generata ti guida a
rifare: installare le app, fare login (le conversazioni cloud ti seguono
con l'account), riconcedere le approvazioni di sicurezza.

**Sul computer di origine** (client Claude chiusi):
1. Anteprima: GUI scheda «Ambiente: backup» → pulsante «Inventario
   (anteprima)» — vedi cosa verrebbe catturato.
2. Dichiara i progetti in `roots.json`: `[{"name": "lavoro", "path":
   "D:\\progetti\\lavoro"}]`.
3. (Facoltativo) Scegli QUALI skill includere: nella GUI premi «Rileva
   skill installate» e spunta quelle da salvare (pulsanti Tutte/Nessuna);
   da comando: `--skills nome1 nome2 …`. Senza selezione viaggiano tutte;
   con selezione, le skill non spuntate restano fuori mentre il resto
   dell'ambiente non viene toccato. L'inventario elenca le skill trovate.
4. Backup → ottieni `ENV_CAPSULE_<computer>_<data>.zip`. ATTENZIONE: è
   classificata RISERVATO perché i file di configurazione possono contenere
   chiavi e segreti (inclusi e censiti nel manifest): trattala di
   conseguenza nel trasporto.

**Sul computer di destinazione** (dopo aver installato app e skill):
1. Preflight sulla ENV_CAPSULE.
2. GUI scheda «Ambiente: restore» → capsula + cartella base per i progetti
   → Prova a secco → Applica.
3. Segui `POST_RESTORE_CHECKLIST.md` generata accanto ai progetti: app,
   login, ri-approvazioni, due verifiche finali. Riapri un progetto e
   chiedi a Claude un riepilogo da STATUS.md: se il contesto torna, sei
   operativo senza limiti di contenuto.

## 9. Lavorare su più computer (sync)

Serve una cartella di trasporto raggiungibile da entrambi i computer:
chiavetta USB, NAS, o una cartella sincronizzata dal cloud (OneDrive,
Dropbox, Drive).

**Una volta sola, su ciascun computer:** stesso `roots.json` (stessi nomi,
percorsi locali eventualmente diversi); un nome macchina stabile per
ciascun PC (la GUI lo preimposta al nome del computer).

**A ogni sessione di lavoro:** chiudi i client Claude → GUI scheda Sync →
trasporto + nome macchina + roots → Prova a secco (vedi il piano
PUSH/PULL) → Applica. Sull'altro computer, stessa operazione: riceve le
modifiche.

**Regole del motore:** modifiche disgiunte viaggiano nei due sensi;
modifiche concorrenti allo stesso file = entrambe sopravvivono (la più
recente al posto suo, l'altra accanto come `.__conflict-<macchina>` su
tutti i PC: componi tu, o chiedi a Claude di farlo); le cancellazioni
passano da un cestino locale (`.claude-envsync/trash/`), mai eliminazione
diretta; un lock impedisce due sync simultanei; su cloud, attendi che la
sincronizzazione cloud finisca prima del sync sull'altro PC.

## 10. Rigenerare un progetto con un altro modello

**In chat (canale consigliato):** «Rigenera questo progetto con
claude-fable-5; il vecchio era claude-opus-4-8. Non perdere niente della
conversazione.» Claude compila trascrizione integrale ed elenco elementi
(solo lui può vederli), esegue la prova a secco e ti mostra il piano.

**GUI:** scheda Migrazione → scegli la cartella (trascrizione, elementi e
modello d'origine si agganciano da soli se presenti) → modelli dai menù →
Prova a secco → Applica.

**Risultato:** il vecchio progetto diventa `<nome>.<modello-vecchio>`
(intatto); nasce `<nome>.<modello-nuovo>` con dentro la capsula, il
rapporto e `REGENERATION_PROMPT.md`. Apri una NUOVA conversazione col
modello nuovo su quella cartella: il modello esegue il protocollo in due
fasi (re-ingest con riscontro di ogni elemento, poi rigenerazione completa
in `rigenerati\` con confronto sugli originali).

## 11. Unire due o tre progetti

**GUI:** scheda Merge → 2-3 sorgenti (cartelle o capsule; l'ordine conta
per la strategia `priority`) → destinazione nuova o vuota → Prova a secco
con «Salva merge-conflicts.json».

**I conflitti** (stesso percorso, contenuto diverso) si decidono uno a uno:
in chat, Claude te li presenta con le differenze e scrive
`merge-resolutions.json` (azioni: `take` vince una sorgente, `keep-all`
tutte le varianti etichettate, `skip`); in alternativa strategie
automatiche `newest` o `priority`. Con risoluzioni incomplete il merge si
rifiuta di scrivere qualunque cosa.

**Applica** (eventualmente con «ELIMINA le sorgenti»: vengono prima
sigillate in capsule dentro `merge-archive\` — reversibile, e la GUI chiede
conferma esplicita). Le conversazioni delle sorgenti convivono integre in
`components/conversation/<sorgente>/`; ogni file scritto è tracciato in
`merge-provenance.json`. Dopo il merge chiedi a Claude la sintesi del
governo unificato: quella è opera intellettuale, non copia.

## 12. Esportare una skill o un plugin

**GUI:** scheda «Esporta skill/plugin» → premi «Rileva skill installate»:
l'elenco mostra le skill trovate (in `~/.claude/skills` e nella cartella
aggiuntiva che eventualmente indichi) e spunti quelle da esportare
(Tutte/Nessuna); in alternativa o in aggiunta, indica a mano la cartella di
una skill o di un plugin → destinazione → «Valida ed esporta». Ogni voce
spuntata viene validata ed esportata in serie, ciascuna nel proprio zip.
IMPORTANTE — dove vivono le skill: le skill installate DENTRO Cowork non
esistono come file sul disco (stanno nello storage interno dell'app) e
nessun programma locale può elencarle. Il rilevamento cerca quindi nelle
sedi su disco: `~\.claude\skills` (Claude Code), `~\.agents\skills`
(CLI npx-skills), la cartella `skill-installate\` del progetto — lo
«specchio» che Claude, su richiesta («specchia le skill installate»),
popola con le skill che vede in sessione, comprese quelle interne a
Cowork — e ogni cartella aggiuntiva indicata. Per aggiornare lo specchio
dopo aver installato nuove skill, richiedilo di nuovo in chat.
Da comando: `--list [--scan-dir DIR]` per il rilevamento; `--source`
ripetibile per l'esportazione in serie (una sorgente invalida non blocca le
altre: viene saltata con errore puntuale). La validazione applica le regole del formato (nome
kebab-case ≤ 64, description ≤ 1.024 senza parentesi angolari, SKILL.md
unico, UTF-8 senza BOM; per i plugin anche ogni SKILL.md interno): un
pacchetto non conforme NON viene prodotto e gli errori ti dicono cosa
correggere. Ottieni `<nome>.zip` installabile da Impostazioni →
Capabilities (e con la spunta anche il gemello `.skill` per la card).

Sorgenti tipiche: una skill che stai sviluppando; una skill estratta da una
capsula (`components/skill/<nome>/`); le skill di un ambiente ripristinato.

═══════════════════════════════════════════
PARTE III — RIFERIMENTO
═══════════════════════════════════════════

## 13. Concetti fondamentali

**Capsula di progetto** — zip autocontenuto: manifest
(`CAPSULE_MANIFEST.json`, hash SHA-256 di ogni file), resa leggibile
(`CAPSULE.md`), guida al ripristino, viewer HTML offline, payload e
componenti. Sidecar `.sha256` accanto al file. **Ruoli dei file** —
`governance` (CLAUDE.md, BRIEF.md, PLAN.md, STATUS.md, …), `code`,
`document`, `data`, `binary`, `other`; le policy ragionano per ruolo.
**Componenti** — `skill`, `attachment`, `document`, `tool`, `conversation`
(trascrizione + elementi), in `components/<tipo>/<nome>/` con hash.
**Contesto di sessione** — ciò che solo Claude vede (connettori, skill
caricate, sintesi), in un JSON da `context-template.json`. **Dry-run** —
tutte le operazioni con effetti partono dalla prova a secco; `--apply`
esegue.

## 14. Configurazione e profili

Tre strati, dal più debole al più forte: profilo predefinito →
`capsule.config.json` → flag CLI.

| Profilo | Cosa incorpora |
| --- | --- |
| `backup-completo` | tutti i ruoli, soglia 25 MB per file |
| `trasporto-leggero` | governo (25 MB), codice e documenti (5 MB); dati e binari solo inventariati |
| `solo-governo` | soltanto i file di governo |
| `inventario` | nessun contenuto: solo manifest e hash |

Il file di configurazione aggiunge: glob `include`/`exclude`, cartelle
escluse, policy e soglia per ruolo, template del nome bundle (`{name}`,
`{timestamp}`, `{profile}`), classificazione, elenco componenti. Si
costruisce col configuratore HTML o a mano (schema:
`references/config-schema.md`). Validazione:
`python capsule_config.py --config capsule.config.json`.

## 15. Riferimento dei comandi (tutte le opzioni)

**capture.py** — cattura.
`--project DIR` `--out DIR` `--profile NOME | --config FILE`
`--context FILE` `--components FILE` `--name NOME`
`--classification LIVELLO` `--max-embed-mb N` `--exclude DIR ...`
`--no-viewer` `--embed all|governance|none` (scorciatoie storiche).

**restore.py** — ripristino.
`--capsule ZIP` `--target DIR` `--apply` `--overwrite` (con backup)
`--select GLOB ...` `--role RUOLO ...` (selettivo, in AND)
`--install-skills DIR` (INSTALL / UPDATE con backup / COMPLETE /
IDENTICAL_SKIP) `--no-components` `--no-backup` `--backup-dir NOME`
`--report PATH`. Legge anche le capsule degli schemi 1.0 e 2.0.

**preflight.py** — verifica preventiva.
`--capsule ZIP` `--target DIR` `--report PATH`. Undici controlli
(CRC, sidecar, manifest, hash, Python, scrivibilità, spazio ≥110%,
conflitti, percorsi >240, collisioni di case, componenti richiesti);
riconosce da solo capsule di progetto e d'ambiente.

**migrate.py** — migrazione fra modelli.
`--project DIR` `--new-model N` `--old-model N` `--transcript FILE`
`--elements FILE` `--context FILE` `--components FILE`
`--config FILE | --profile NOME` `--apply`. Guardie: destinazioni
esistenti, modelli coincidenti, cartella già suffissata → exit 2.

**merge.py** — fusione 2-3 progetti/capsule.
`--source DIR|ZIP` (2-3 volte) `--target DIR`
`--strategy manual|newest|priority` `--resolve FILE` `--plan-out FILE`
`--archive-sources` `--delete-sources` `--apply`.

**claude_env.py** — ambiente e sync. Sottocomandi:
`inventory [--map FILE] [--roots-file FILE]`;
`backup --out DIR [--roots-file FILE] [--map FILE] [--name N]
[--skills NOME ...]` (solo le skill elencate; il resto dell'ambiente
invariato);
`restore --env-capsule ZIP [--projects-dir DIR] [--namespace N ...]
[--overwrite] [--apply]`;
`sync --transport DIR --machine NOME --roots-file FILE [--set NOME]
[--apply]`.

**export_skill.py** — esportazione skill/plugin.
`--source DIR` (ripetibile: esportazione in serie) `--out DIR`
`--name NOME` (solo sorgente singola) `--kind auto|skill|plugin`
`--also-skill` `--no-validate` (sconsigliato);
`--list [--scan-dir DIR ...]` rileva le skill installate (righe
`SKILL=nome|percorso`, usate dal selettore della GUI).

**upgrade.py** — aggiornamento release.
`[--releases-root DIR]` `[--apply]` `[--install-dir DIR]`.

**capsule_config.py** — validazione configurazione.
`--config FILE [--profile NOME]`.

**capsule_gui.py** — GUI; `--selftest` per la verifica senza display.

## 16. La GUI (cabina di comando)

`python capsule_gui.py`. Nove schede: Cattura, Ripristino, Migrazione
modello, Merge, Preflight, Esporta skill/plugin, Ambiente backup (con
anteprima Inventario), Ambiente restore, Sync. La GUI è parte della skill —
vive in `scripts/`, versionata e distribuita nel pacchetto — e ogni nuova
attività diventa una scheda della stessa finestra. «Applica» aggiunge
esattamente il flag `--apply` documentato in questo manuale, nulla di
diverso; il Log mostra comando, output ed exit code.

Aiuti alla compilazione: menù dei modelli noti nella Migrazione (campo
libero per i modelli futuri); auto-compilazione dei campi vuoti alla scelta
di cartelle e capsule (mai sovrascrittura di ciò che hai scritto); nome
macchina preimpostato nel Sync; selettore delle skill installate nelle
schede Esporta e Ambiente backup: tabella a due colonne (Skill, Origine —
Specchio progetto / Claude Code / CLI skills / Cartella indicata) con
spunta/togli a clic singolo, contatore delle selezionate, Tutte/Nessuna e
cartella di scansione aggiuntiva; i percorsi completi sono nel rapporto
testuale di --list. Barra
strumenti: «Aggiorna…»,
Configuratore, viewer di una capsula a scelta, Manuale. Conferma esplicita
per l'eliminazione delle sorgenti nel Merge.

## 17. Le interfacce HTML (viewer e configuratore)

**Viewer** (`CAPSULE_VIEWER.html`, dentro ogni capsula di progetto): doppio
clic, offline. Sei schede: Inventario (filtri e ordinamento), Governo,
Ambiente, Sintesi, Componenti, Ripristino con checklist. **Configuratore**
(`assets/configurator.html`): costruisce `capsule.config.json` da form con
validazione live, import, copia, download, editor dei componenti.

## 18. Sicurezza e riservatezza

Hash SHA-256 su ogni file, a ogni passaggio. Sovrascritture sempre con
backup (salvo `--no-backup` esplicito); cancellazioni del sync nel cestino;
guardie su merge e migrazione; pacchetti d'export rifiutati se non
conformi. Le capsule d'ambiente includono i file di configurazione, che
possono contenere chiavi API: sono censiti nel manifest e la capsula è
RISERVATA — custodiscila come un documento riservato, specie su trasporti
cloud. Nessuna cifratura è applicata né simulata: la dotazione standard di
Python non ne offre di robusta e questa skill non finge protezioni.

## 19. Exit code

| Codice | Significato |
| --- | --- |
| 0 | successo (preflight: GO; upgrade: già aggiornata) |
| 1 | attenzione: hash anomali, conflitti, avvertenze (preflight: GO CON AVVERTENZE; export: con avvertenze) |
| 2 | errore d'uso, guardie di sicurezza, NO-GO del preflight, tkinter assente (GUI) |
| 3 | capsula o manifest invalidi/corrotti |
| 10 | upgrade: aggiornamento disponibile o applicato |

## 20. Domande frequenti

**Posso ripristinare su un OS diverso?** Sì: le capsule di progetto
ovunque; per l'ambiente la mappa per OS rimappa i percorsi da sola.

**Le conversazioni si salvano?** Quelle cloud seguono l'account. La
trascrizione integrale viaggia nella capsula quando Claude la compila
(migrazione, componenti `conversation`).

**Posso usare Dropbox/OneDrive come trasporto del sync?** Sì, attendendo la
propagazione cloud fra un sync e l'altro.

**Se interrompo un'operazione a metà?** Nulla è perso: origini intatte
(migrazione, merge), riesecuzione idempotente (sync); le destinazioni
parziali si riconoscono dall'assenza del rapporto finale.

**La GUI fa cose diverse dai comandi?** No: costruisce esattamente i
comandi di questo manuale e te li mostra nel Log.

**Devo saper programmare?** No: chat e GUI coprono tutto; la riga di
comando è un'opzione in più.

## 21. Risoluzione dei problemi

| Sintomo | Causa probabile | Rimedio |
| --- | --- | --- |
| «manifest invalido» (exit 3) | capsula corrotta o manomessa | verificare il sidecar .sha256; rigenerare la capsula |
| preflight NO-GO su «Hash dei file» | capsula alterata dopo la creazione | non applicare; recuperare l'originale |
| conflitti a ogni sync sullo stesso file | client aperto che riscrive file di stato | sincronizzare a client chiusi |
| «trasporto bloccato da …» | sync simultaneo o lock residuo | attendere; un lock più vecchio di un'ora viene ignorato |
| la GUI non parte su Linux | tkinter assente | `sudo apt install python3-tk` |
| «Aggiorna…» dice che non trova release | skill in esecuzione fuori dal progetto (es. cache di Cowork) | usare `--releases-root` puntando alla cartella delle release |
| «Rileva skill» trova poche skill o nessuna | le skill di Cowork non sono file su disco | chiedere a Claude «specchia le skill installate» (popola `skill-installate\` nel progetto), poi ripremere Rileva; o indicare una cartella di scansione |
| file atteso assente dopo merge | escluso dai glob o `skip` nelle risoluzioni | consultare `merge-provenance.json` e `merge-conflicts.json` |
| skill installata via --install-skills ma non attiva | cartella skill sbagliata per quel client | installare dal pacchetto con la procedura del client (zip/card) |
| pacchetto rifiutato all'installazione | vincolo del formato skill | esportare con export_skill.py (valida prima); riportare il messaggio esatto |

## 22. Glossario

**Capsula**: zip autocontenuto con manifest e hash. **Manifest**: indice
macchina della capsula. **Payload**: i file del progetto. **Componente**:
skill/allegato/documento/strumento/conversazione incorporati. **Profilo**:
preset di cattura. **Dry-run / prova a secco**: esecuzione senza
scritture. **Sidecar**: file `.sha256` accanto al pacchetto. **Preflight**:
verifica preventiva con verdetto GO/NO-GO. **Mirror**: copia canonica
condivisa nel trasporto del sync. **Tombstone**: marcatore di cancellazione
del sync. **Cestino**: `.claude-envsync/trash/`. **Canonica**: la versione
che occupa il percorso originale dopo un conflitto. **Checklist
post-restore**: i passi manuali dopo un restore d'ambiente. **Release**:
versione pubblicata della skill, in cartelle `v.X.Y` con i pacchetti.

## 23. Revisioni del manuale

Regola permanente (direttiva del committente): a ogni modifica della skill
questo manuale viene aggiornato nella stessa release, come manuale di
installazione e uso completo per gli utenti; il quality gate verifica
automaticamente che ogni flag documentato esista negli script.

| Versione skill | Data | Modifiche al manuale |
| --- | --- | --- |
| 2.7 | 2026-06-10 | Prima edizione (16 capitoli). |
| 2.8 | 2026-06-10 | Preflight; GUI a nove schede; exit code estesi; capitolo esportazione; capitolo revisioni. |
| 2.9 | 2026-06-10 | Menù dei modelli e auto-compilazione nella GUI. |
| 2.10 | 2026-06-10 | Pulsante «Aggiorna…» e upgrade.py. |
| 2.11 | 2026-06-11 | Riscrittura come manuale di installazione e uso per utenti finali: Parte I installazione (tutti i canali, verifica, aggiornamento, disinstallazione), Parte II sette percorsi guidati passo-passo, Parte III riferimento completo riorganizzato. |
| 2.12 | 2026-06-11 | Selettore delle skill installate nelle schede Esporta e Ambiente backup (capp. 8, 12, 15, 16): rilevamento, spunta multipla, esportazione in serie, --skills nel backup. |
| 2.13 | 2026-06-11 | Rilevamento esteso a ~\.agents\skills e allo specchio skill-installate\ del progetto; spiegato perché le skill interne a Cowork richiedono lo specchio (capp. 12 e 21). |
| 2.14 | 2026-06-11 | Selettore riformattato: tabella Skill/Origine con spunta a clic singolo e contatore (cap. 16); --list raggruppato per origine. |
| 2.15 | 2026-08-06 | Bonifica: guardia di contenimento del merge portabile su Windows; parser frontmatter con liste YAML; dry-run del restore senza creazione della destinazione; pulizia claude_env; versioni allineate (v. CHANGELOG.md). |
| 2.16 | 2026-08-11 | Correzione post-collaudo: parser del frontmatter esteso alle mappe annidate (`metadata:`), che rendevano inesportabile ogni skill del parco; `name`, `description` e `compatibility` validati come scalari stringa con errore chiaro invece del traceback (v. CHANGELOG.md). |
| 2.17.0 | 2026-08-06 | Ciclo B (dieta token): `SKILL.md` ridotto a router e procedure per modo spostate in `references/mode-*.md`. Nessuna modifica a comandi, flag, exit code o percorsi: i capitoli del manuale restano validi come sono. |
| 2.19.0 | 2026-12-07 | Allineamento delle versioni (VERSION, titolo, frontmatter); `--install-skills` limitato agli ambienti con cartella di skill locale, altrove consegna dei pacchetti `.skill`; licenza dichiarata; regole su segreti censiti, conferma del ripristino e capsule di terzi. Nessuna modifica a comandi, flag, exit code o percorsi. |
