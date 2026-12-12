# corso-portale-autoformazione — § 8 — Pacchetto, release e copie

> Parte del riferimento della skill `corso-portale-autoformazione`. I rinvii «§ N» puntano alle sezioni elencate nell'indice di `SKILL.md`, che indica in quale file si trova ciascuna. Il contenuto è quello del `SKILL.md` unico fino alla versione senza numero (novembre 2026), diviso senza modifiche di merito nella 2.0.0.

## 8. Pacchetto, release e sincronizzazione su D:

Cartella del corso:
- `00_handoff`: BRIEF, PLAN, confronto, parametri, registro delle fonti e dossier di ricerca, README, STATUS, CHANGELOG, REVIEW, MANIFEST, OCR;
- `inbox`: documenti dell'utente, mai copiati nel pacchetto del portale;
- `01_pdf`;
- `02_markdown`;
- `03_sorgenti\corso`;
- `04_presentazioni`: PPTX e `links.json`;
- `05_controlli`: `qualita/*.json`, CHANGELOG, REVIEW, MANIFEST, collaudo del portale;
- `06_portale_html`: pacchetto da importare nel portale, compresa la cartella `media/` (aggiungerla all'elenco di `estrai.sh`) e, se attiva, la pagina `esame.html` con la cartella `esame/` (anch'esse nell'elenco di `estrai.sh`); le cartelle `audio/` e `video/` stanno nel pacchetto completo e nel MANIFEST, non nella versione leggera;
- `LEGGIMI.md`;
- `_lavoro`: solo `estrai.sh`.

Intestazione YAML di ogni documento: titolo, versione, data, autori («Gaetano Giarrusso e Ufficio USIS (redazione assistita: Claude)»), classificazione.

CHANGELOG per release, con la variazione percentuale e il metodo; versione maggiore oltre `soglia_variazione_major`. STATUS aggiornato a fine sessione.

Sincronizzazione:
1. Delta con `find -newer <riferimento anteriore a ogni modifica>`, escluso `materiali/slides/*/png`. Il validatore riscrive anche i `qualita/*.json` di lezioni non toccate: vanno inclusi.
2. Archivio tgz spezzato con `split -b <dimensione_parti_sync>M`: `device_commit_files` rifiuta i file sopra circa 25 MB.
3. Copiare le parti in `_lavoro/`, ricomporle con `cat`, controllare lo SHA-256, lanciare `bash _lavoro/estrai.sh <tgz>`.
4. Copiare PDF, MD, PPTX, meta-file, LEGGIMI e `qualita/*.json` nelle cartelle di consegna.
5. Verificare il MANIFEST su D: con un ciclo Python su tutte le righe: deve dare N/N. Il MANIFEST del corso registra anche le impronte SHA-256 degli strumenti del modello usati per produrlo (`tools/*.py`, `bin/*`, `*.mjs` copiati da `radice_modello`), così che si possa sapere con quali strumenti è stata generata una release.
6. Cancellare i pacchetti di trasferimento (permesso di cancellazione chiesto una sola volta per la cartella del corso in `D:\Claude\Claude.corsi.pfi`).

**Pacchetto per il portale 12.** Se il corso si distribuisce anche per la linea 12, dopo la verifica del MANIFEST si costruisce il pacchetto firmato `corso-<sigla>-<versione>.patch` secondo il § 6.5. Il CHANGELOG della release ne riporta nome, SHA-256 e campo `distribuzione`.

### 8.1 Copie su Google Drive e GitHub (a ogni release)

D: è la copia di riferimento. A ogni release, dopo la verifica del MANIFEST su D:, il corso si copia anche su Google Drive e su GitHub. Su Google Drive e su GitHub va la copia integrale di tutti i file di D:, comprese `06_portale_html`, `_lavoro` e `inbox`, più un README in radice che descrive la copia. Si usano le risorse del computer dell'utente: il client di Google Drive per desktop, che mappa Drive su un disco, e il browser integrato per GitHub.

**Google Drive.**
1. Account e percorso sono quelli scelti dall'utente in `copie_esterne.gdrive` (§ 1.1); se mancano, si chiedono prima della copia e non si sceglie al posto suo. Prima di ogni copia si controlla con `Get-PSDrive -PSProvider FileSystem` che il disco del percorso abbia ancora nella descrizione l'account scelto, perché la lettera di un account può cambiare tra un avvio e l'altro del client; se non coincide si ferma la copia e si chiede. Il client può montare più account, ciascuno su una lettera diversa (sul PC dell'utente, al 30/11/2026: G: account personale, I: account aziendale). Per al30 il percorso è `I:\Il mio Drive\corso.ai.locale.in.30.lezioni`, account aziendale. Alla prima copia si chiede l'accesso alla cartella `Il mio Drive` di quel disco con `device_request_folder_access`.
2. Il disco di Drive non si monta nella shell del dispositivo: la copia si fa sul PC con PowerShell (Windows-MCP), `robocopy <D:\corso> <percorso su Drive> /E /R:2 /W:2`, senza esclusioni. La velocità dipende dall'account: per al30 sull'account aziendale, 680 MB e 3513 file, circa 33 minuti. Copia e confronto delle impronte si lanciano quindi insieme in uno script PowerShell avviato con `Start-Process`, che scrive l'esito in un file su D:. Non si usa `/MIR`, perché cancellerebbe sulla copia ciò che manca su D:; i file da togliere sulla copia (per esempio archivi temporanei) si cancellano uno per uno. **Dipendenza dichiarata:** questa via richiede un connettore che esegua PowerShell sul PC (Windows-MCP o una sessione Remote Control). Se non c'è, la skill non simula la copia: consegna all'utente l'elenco dei file e delle impronte del MANIFEST, il comando `robocopy` da lanciare e il ciclo `Get-FileHash` per verificarla, e registra la copia come «da eseguire a mano» in STATUS.
3. Si verificano le impronte di tutti i file di D: contro la copia di Drive, con un ciclo `Get-FileHash` sui percorsi relativi: deve dare N/N, e la copia deve avere gli stessi file di D: più il README. Il MANIFEST della sorgente si controlla anche lì.
4. Prima della copia si applica a `inbox` lo stesso controllo di GitHub (punto 4 della parte GitHub): un documento dell'utente con dati personali o riservati non si copia senza la sua conferma.
5. Il connettore Google Drive non serve alla copia: accetta file di circa 3 MB al massimo per chiamata, e PowerPoint, archivi e sorgente lo superano.

**GitHub.**
1. Proprietario e repository sono quelli scelti dall'utente in `copie_esterne.github` (§ 1.1); se mancano, si chiedono prima della copia e non si sceglie al posto suo. Prima di ogni copia si ripete la verifica della connessione del § 1.1: il browser integrato deve risultare collegato all'account scelto e `add_repo` con accesso push deve riuscire; altrimenti ci si ferma e si chiede all'utente di ricollegarsi. Alla prima copia il repository si crea dal browser integrato con l'account scelto: pagina `github.com/new`, proprietario `copie_esterne.github.proprietario`, nome `copie_esterne.github.repository`, visibilità `copie_esterne.github.visibilita` (privata se il campo manca), nessun README né licenza generati da GitHub; il ramo è `copie_esterne.github.ramo`. Una visibilità pubblica richiede, prima della creazione, il controllo del punto 4 su tutte le cartelle e la conferma dell'utente che `inbox` e `_lavoro` possono essere pubblici; altrimenti quelle cartelle restano fuori dal repository pubblico e la differenza si scrive nel README. Con `attiva` a `false` la copia su GitHub non si fa e l'handoff lo dice.
2. Il repository si collega alla sessione con `add_repo` e accesso push; si clona, si copiano i file della release, si aggiunge un README in radice (contenuto, copia di riferimento su D:, verifica con il MANIFEST, copyright e riga sull'uso dell'IA). Nessun `.gitignore` che escluda cartelle del corso: il repository contiene tutti i file di D:. Le cartelle vuote (di solito `inbox`) ricevono un file `.gitkeep`, perché Git non conserva le cartelle vuote. Per avere i file esattamente come su D:, compresa `06_portale_html`, si archiviano su D: in `_lavoro`, si portano nel container con `device_stage_files` e si estraggono nel clone; l'archivio si cancella poi da `_lavoro`.
3. Si confronta il numero di file: quelli del repository devono essere quelli di D: più il README e gli eventuali `.gitkeep`.
4. Prima del push si cercano segreti e nomi vietati (chiavi, comprese le chiavi private e le licenze emesse del § 6.5, token, password, host interni ANAC, la denominazione societaria del committente) in tutte le cartelle, `inbox` compresa; le occorrenze ammesse sono solo nelle regole di controllo. Un documento dell'utente in `inbox` che contiene dati personali o riservati non si carica senza la sua conferma. **Il controllo è bloccante**: con anche una sola occorrenza fuori dalle regole di controllo il push non parte; si corregge o si chiede all'utente. L'elenco dei file pubblicati (percorso e SHA-256) si riporta nel CHANGELOG della release.
5. Commit e push a blocchi, una cartella grande per push, per non superare i limiti del proxy. Nelle release successive si usa `git -c push.negotiate=true push`.
6. I tag non passano dal proxy della sessione: la release `v<versione>` si crea dal browser integrato, pagina Releases, «Create new tag», con titolo «Versione X.Y.Z (data)» e una descrizione breve che rimanda al CHANGELOG.

L'handoff riporta indirizzo del repository, ultimo commit, release, cartella di Drive ed esito della verifica N/N sulle due copie.

Alla fine si aggiorna l'handoff del progetto: stato, parametri, cartelle, contenuto, punti aperti, gotcha.

In modalità non presidiata l'handoff riporta anche modalità, consensi usati, numero di domande aperte e scelte provvisorie ancora da confermare. Con agenti in parallelo riporta profilo, numero di agenti usati e consumo stimato.

Dopo la revisione post-rilascio l'handoff riporta anche cicli eseguiti, rilievi per ciclo e per classe, regole nuove aggiunte ai controlli e residui aperti.
