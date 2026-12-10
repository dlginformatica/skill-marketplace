# Rapporto di differenza (Fase 4)

Riferimento della **Fase 4**. Si legge quando il verdetto è AGGIORNAMENTO
DISPONIBILE o STRUTTURA CAMBIATA e il committente vuole sapere **che cosa** è
cambiato prima di decidere se ricostruire.

Il rapporto di differenza è il punto in cui questa skill vale davvero. Un
verdetto "c'è la 4.3.0" lo dà chiunque guardi il repository. Quello che serve al
committente è: *che cosa cambia nei miei sette bundle, e le mie correzioni
locali servono ancora?* Sono domande che si rispondono **file per file**.

---

## 1. Che cosa mettere a confronto

Per ogni file elencato in `file_sorgente[]` del registro, tre confronti, in
quest'ordine di affidabilità:

1. **Hash.** Se il registro ha `sha256_upstream_alla_derivazione` non nullo,
   calcola lo SHA-256 del raw di oggi e confronta. Uguale ⇒ file **invariato**,
   e non c'è altro da dire su quel file: chiudi la voce in una riga. Diverso ⇒
   il file è cambiato e va letto.
2. **Byte e struttura.** Dimensione di oggi contro
   `byte_sorgente_conversione`, e differenza nell'elenco delle sezioni (titoli
   `#`/`##`) e nel frontmatter. Dà l'ordine di grandezza: ritocco, riscrittura
   di una sezione, rifacimento.
3. **Lettura mirata.** Frontmatter per intero (`description`, `allowed-tools`,
   `metadata`), e le sezioni che risultano nuove o sparite. Non serve leggere
   tutto il file: serve leggere ciò che è cambiato.

Se `sha256_upstream_alla_derivazione` è `null` (è il caso di beccaria al primo
giro), il confronto per hash **non è disponibile**: dillo esplicitamente e
ricadi su 2 e 3. Non spacciare "non ho l'hash" per "non è cambiato".

## 2. Che cosa dire, per ogni file cambiato

Tre righe, non di più:

- **Che cosa è cambiato** in linguaggio operativo: «la description è passata da
  461 a 380 byte e ha perso il trigger *"queste citazioni reggono?"*», non «il
  file è cambiato».
- **Se tocca la ricetta di conversione**: rinomina, frontmatter, compressione
  della description, rinvii alle sorelle, file di supporto nuovi, archeologia da
  rimuovere. Rinvia al punto della ricetta
  (`references/ricetta-conversione.md`).
- **Se tocca una patch locale**: quale, e con che esito.

## 3. Il verdetto per patch — il pezzo che conta

Per **ciascuna** patch di `references/patch-locali-beccaria.md`, una riga con
uno di tre esiti e la prova:

| Esito | Significato | Che cosa fare |
|---|---|---|
| **ANCORA NECESSARIA** | Il marcatore del difetto è ancora nel file a monte. | Riapplicare in Fase 5. |
| **ASSORBITA A MONTE** | Il marcatore non c'è più **e** la correzione a monte fa la stessa cosa (verificato leggendo il punto). | Ritirare la patch, marcarla `assorbita` nel registro, dichiararlo in `ATTRIBUZIONE.md`. |
| **DA RIVEDERE** | Il file è cambiato attorno al punto della patch: la patch non si applica più com'è. | Decisione umana. Mostra il punto vecchio e quello nuovo. |

Il quarto caso, **NON VERIFICABILE** (file non recuperato, nessuna sonda), non è
un esito: è un buco. Va detto come buco, e in dubbio la patch si riapplica.

La prova è obbligatoria: il frammento a monte, o «regex `X` non trova più
occorrenze in `<url>`». Un esito senza prova non vale.

## 4. Formato del rapporto

```
RAPPORTO DI DIFFERENZA — <id upstream>: <ver. derivazione> → <ver. upstream>
Letto il <data>. Licenza a monte: <licenza> (invariata / CAMBIATA: ...)

FILE
  <path>  invariato (hash uguale)
  <path>  CAMBIATO  <byte vecchi> → <byte nuovi>
          · <che cosa è cambiato>
          · ricetta: <punto toccato, o "nessun impatto">
          · patch: <id patch, o "nessuna">
  ...
  <path>  NUOVO a monte — nessuna regola di conversione: serve una decisione
  <path>  SPARITO a monte — il bundle <nome> resta senza sorgente

PATCH LOCALI
  P1 <id>  ANCORA NECESSARIA  — <prova>
  P3 <id>  ASSORBITA A MONTE  — <prova>
  ...

BUNDLE COINVOLTI
  <nome bundle>  <versione derivata attuale> → <proposta>   <riga di sintesi>
  ...

COSA NON SO
  <elenco esplicito: hash mancanti, file non recuperati, sonde inconcludenti>

DECISIONE RICHIESTA
  Ricostruisco i <n> bundle coinvolti? (i restanti restano come sono)
```

La sezione **COSA NON SO** non si omette mai, nemmeno quando è vuota: in quel
caso si scrive «nulla — tutti i file sono stati recuperati e confrontati». È il
punto in cui questo rapporto si distingue da una rassicurazione.

## 5. Se il verdetto è STRUTTURA CAMBIATA

Skill **aggiunte** a monte: la ricetta di conversione non le prevede. Non
inventarne il nome del bundle, il confine di competenza, la description
compressa: sono decisioni del committente. Presenta la skill nuova (nome,
description upstream, dimensione, a che serve) e chiedi se va convertita, con
quale nome e con quale confine verso il parco esistente.

Skill **sparite** a monte: il bundle locale corrispondente resta orfano. Non va
cancellato d'ufficio — continua a funzionare. Va detto che non riceverà più
niente, e che l'upstream l'ha ritirata (spesso c'è un motivo: leggilo nel
CHANGELOG a monte, se c'è, e riportalo).

In entrambi i casi il resto della ricostruzione può procedere: la struttura
cambiata blocca **le skill interessate**, non tutte.

## 6. Economia

Il rapporto di differenza costa: recupera e legge i file. Non farlo quando il
verdetto è ALLINEATO — non c'è niente da confrontare — e non farlo se il
committente ha chiesto solo di controllare. In modalità solo-controllo ci si
ferma alla Fase 3 e si offre il rapporto come passo successivo.
