# Ricostruzione, quality gate, consegna, manutenzione (Fase 5)

Riferimento della **Fase 5**. Si legge solo dopo che il committente ha
confermato la ricostruzione sul rapporto di differenza.

---

## 1. Ordine delle operazioni

1. **Licenza riverificata** (`references/registro-e-stato.md` § 4). Se è
   cambiata: stop, si segnala e non si ricostruisce.
2. **Base di partenza.** Recupera i file a monte alla versione nuova e mettili
   in una cartella di lavoro di questa sessione (non nella cartella di progetto
   del committente: lì si scrive solo il risultato).
3. **Deriva locale.** Confronta lo SHA-256 dei bundle installati con
   `file_sorgente[]`/`bundle_derivati[]`. Se un bundle è stato modificato a mano
   dopo la conversione, la ricostruzione cancellerebbe quella modifica: dillo
   **prima**, con l'elenco dei file interessati.
4. **Applica la ricetta** (`references/ricetta-conversione.md`), punto per
   punto, su ogni skill coinvolta.
5. **Riapplica le patch** che la Fase 4 ha classificato ANCORA NECESSARIA
   (`references/patch-locali-beccaria.md`). Ritira quelle assorbite.
6. **Aggiorna `ATTRIBUZIONE.md`** di ogni bundle: nuovo blocco datato, non
   riscrittura. Aggiorna la versione upstream di riferimento nell'intestazione.
7. **Quality gate** (§ 2). Non si prosegue se non passa.
8. **Impacchetta e consegna** (§ 3).
9. **Aggiorna la manutenzione** (§ 4).

Ricostruisci **solo i bundle toccati**. Rigenerare tutti e sette quando è
cambiata una skill sola produce sei file identici da salvare a mano: è lavoro
inutile scaricato sul committente.

## 2. Quality gate — obbligatorio

Lo strumento è `release_check.py`, che vive nella cartella di progetto connessa:

```
<cartella di progetto>/v.7.0/strumenti/release_check.py
```

Il numero di versione della cartella cresce nel tempo (`v.8.0`, `v.9.0`…): cerca
lo strumento nella cartella `v.*` **più alta** che lo contiene, e se non lo trovi
chiedi, non improvvisarne uno.

Portalo in questa sessione con `mcp__remote-devices__device_stage_files` ed
eseguilo su ogni cartella ricostruita:

```bash
python3 <percorso staged>/release_check.py <cartella-bundle> [<altra> ...]
```

Che cosa controlla: byte NUL, BOM UTF-8, decodifica UTF-8, newline finale,
frontmatter di ogni `SKILL.md` (presenza di `name`/`description`, `name` slug,
description entro 1024 byte, chiavi di primo livello nel set consentito),
presenza di una versione dichiarata, `py_compile` degli script, coerenza degli
eventuali `MANIFEST.md`, e il costo in byte/token di ogni description.

**Esito richiesto: OK, nessun errore e nessun warning.** Un warning qui non è
cosmetico: «chiavi frontmatter fuori set consentito» e «nessuna versione
dichiarata» sono esattamente i difetti che la ricetta esiste per evitare.

Sopra il gate, due controlli che lo strumento non fa e che vanno fatti a mano:
la description entro il **tetto locale di 240 byte** (il gate ammette 1024) e la
presenza dei **confini** dichiarati (ricetta § 6).

Un bundle che non passa **non si consegna**. Si riferisce che cosa non passa e
si chiede come procedere.

## 3. Consegna — che cosa si può e che cosa non si può

Questa è la parte da dire senza ambiguità, ogni volta:

- Si producono i file `.skill` (un archivio per bundle) e si consegnano con
  `SendUserFile`.
- **La skill non installa niente.** Il salvataggio nell'account lo fa il
  committente, con un clic sulla scheda del file. Non esiste alcun segnale che
  torni indietro a confermare l'avvenuto salvataggio: dopo la consegna lo stato
  reale dei bundle installati **non è osservabile da qui**.
- L'unica scrittura automatica possibile è verso la **cartella di progetto
  connessa**, attraverso il ponte del dispositivo
  (`device_commit_files`/`device_bash`): lì si possono depositare i bundle
  ricostruiti, il file di stato, l'inventario. **Non** verso l'ambiente delle
  skill installate.

Impacchettamento (solo libreria standard, dentro questa sessione):

```bash
cd <cartella che contiene il bundle> && \
  python3 -c "import shutil,sys; shutil.make_archive(sys.argv[1], 'zip', sys.argv[1])" <nome-bundle> && \
  mv <nome-bundle>.zip <nome-bundle>.skill
```

Consegna con `SendUserFile` (`status: "normal"`, `display: "attach"`), una
scheda per bundle, con una didascalia che dica versione derivata e che cosa è
cambiato. In coda, un elenco numerato dei bundle da salvare, così il committente
sa quanti clic lo aspettano e quali.

Deposita in parallelo i bundle nella cartella di progetto (`latest/<nome>/`)
con `device_commit_files`: è la copia che resta anche se il salvataggio
nell'account non viene fatto subito.

## 4. Manutenzione dopo la consegna

Tre scritture, tutte nella cartella di progetto:

1. **File di stato** `UPSTREAM-STATE.json`: per l'upstream ricostruito aggiorna
   `versione_upstream_di_derivazione`, `versione_derivata_installata`,
   `data_conversione`, `ultimo_controllo`, `esito_ultimo_controllo`,
   `skill_attese` se la struttura è cambiata, lo stato delle patch, e
   **registra gli hash upstream del momento** in
   `sha256_upstream_alla_derivazione` — è ciò che rende esatto il confronto del
   giro successivo. Aggiorna `aggiornato` in testa.
2. **HISTORY / STATUS di progetto**: una riga datata con upstream, versione
   vecchia → nuova, bundle rigenerati, patch ritirate. Se il progetto tiene un
   `HISTORY.md`, va lì; se tiene uno `STATUS.md` di continuità, va lì. Non
   creare un file di storia nuovo se ce n'è già uno.
3. **INVENTORY**: `latest/INVENTORY.md` elenca nome, file, byte e SHA-256 di
   ogni bundle. Ricalcola le righe dei bundle rigenerati — un inventario con
   hash vecchi è peggio di nessun inventario, perché sembra verificato.

Scrivi anche una nota di patch nel formato già usato dal progetto
(`notes/<nome>-patch-notes.md`) se il committente le tiene: la ricostruzione è
una modifica a tutti gli effetti.

## 5. Chiusura onesta

Nel messaggio finale, sempre:

- che cosa è stato ricostruito e da quale versione a quale versione;
- quali bundle sono stati consegnati **e che vanno salvati a mano**;
- che cosa è stato scritto nella cartella di progetto (percorsi);
- che cosa non è verificabile da qui: se il salvataggio è avvenuto, e quindi se
  le skill installate corrispondono davvero ai bundle consegnati. Il committente
  può controllarlo aprendo l'elenco delle skill e leggendo `metadata.version`.
