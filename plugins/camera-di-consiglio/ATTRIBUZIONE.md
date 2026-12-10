# ATTRIBUZIONE — camera-di-consiglio

## Di chi è la skill

La skill `camera-di-consiglio` è dell'**Avv. Giovanna Panucci**, che l'ha ideata,
scritta, provata e resa disponibile a tutti con licenza MIT. A lei va il
ringraziamento di chi usa questa versione: il metodo, la procedura, le regole
di deliberazione e le istruzioni per gli agenti sono suoi.

- **Repository di provenienza:** <https://github.com/avvocatopanucci/camera-di-consiglio>
- **Versione di riferimento:** commit `809ba98d46d04fda661f83681f181596bef0debc`
  del 15 novembre 2026 (l'originale non porta un numero di versione)
- **Licenza:** **MIT** (SPDX). Il testo integrale, con la nota di copyright
  dell'autrice, è nel file `LICENSE` di questa cartella, come la licenza richiede.

## Di chi sono le modifiche

Le modifiche di questa versione sono di **Gaetano Giarrusso**, che le ha
chieste e dirette, e di **Claude (Anthropic)**, che le ha scritte in Cowork.
La versione è per uso privato e non è ridistribuita. Nessun riferimento
all'autrice è stato rimosso dal corpo della skill. Gli errori introdotti dalle
modifiche non sono imputabili all'autrice.

## Dati normativi inclusi

La cartella `references/codice/` contiene il testo di quattro atti.

| Atto | File | Articoli |
|---|---|---|
| Codice di procedura civile (R.D. 28 ottobre 1940, n. 1443) | `cpc-libro-1.md` … `cpc-libro-4.md` | 1.056 |
| Disposizioni di attuazione del c.p.c. (R.D. 18 dicembre 1941, n. 1368) | `disp-att-cpc.md` | 307 |
| Codice di procedura penale (D.P.R. 22 settembre 1988, n. 447) | `cpp-artt-1-437.md`, `cpp-artt-438-746.md` | 908 |
| Norme di attuazione del c.p.p. (D.Lgs. 28 luglio 1989, n. 271) | `att-cpp.md` | 324, più una tabella |

- **Fonte:** Normattiva Open Data (dati.normattiva.it), Istituto Poligrafico e
  Zecca dello Stato; collezione preconfezionata «Codici», formato vigente,
  esportazione Akoma Ntoso, scaricata il 19 novembre 2026.
- **Licenza dei dati:** CC BY 4.0.
- **File di origine e impronte:** indicati in testa a ciascun file della copia.
- **Trasformazione:** da ogni articolo è stato estratto il testo, senza
  modifiche di contenuto; sono state aggiunte le righe `## Art. <n>`, la nota
  iniziale di provenienza e, dove serve, la riga `[AVVERTENZA DELLA COPIA]`.
- **Natura:** copia di consultazione, non fonte ufficiale. Non si aggiorna da
  sola.
- **Difetto accertato.** Nel file di origine l'art. 546 c.p.p. è privo della
  lettera e), presente nel testo letto dal vivo il 19 novembre 2026. Un
  controllo sui salti nelle sequenze di lettere ha segnalato tre articoli del
  c.p.p.: 371 bis, 417 e 546. Per i primi due non è stato accertato se il salto
  sia un difetto o una lettera abrogata. Difetti di altro tipo non sono
  rilevati da questo controllo.

## Versioni derivate

- `2026.11.15-dlg.1` (19 novembre 2026): adattamento a Cowork.
- `2026.11.15-dlg.2` (19 novembre 2026): copia del c.p.c., dipendenze
  funzionali, verifica di norme e precedenti, trigger distinto da
  `avvocato-italia`.
- `2026.11.15-dlg.3` (19 novembre 2026): copia del c.p.p., riscontro delle
  regole penali, uso puntuale delle skill richiamate, pacchetto con cartella
  di primo livello, ringraziamento all'autrice.
- `2026.11.15-dlg.4` (7 dicembre 2026): piano di upgrade del catalogo; vedi
  «Variante dlg.4».

La data nel numero di versione è quella del commit di riferimento; il suffisso
identifica la variante locale.

## Che cosa è stato modificato

Il solo `SKILL.md`. I file `references/regole.md` e `references/ruoli.md` sono
**identici byte per byte** all'originale.

### Variante dlg.1

1. **Frontmatter.** Aggiunte le chiavi `license` e `metadata`.
2. **Nota di provenienza** sotto il titolo.
3. **Cartella di lavoro.** `.camera-di-consiglio/<data>-<nome>/` è diventata
   `camera-di-consiglio/<data>-<nome>/`, nella directory di lavoro della
   sessione.
4. **Sezione «In Cowork (app Claude)»**, sei regole, e il rinvio nel passo 8.

### Variante dlg.2

5. **Description.** Riscritta per distinguere il trigger da `avvocato-italia`.
   Per restare entro 1.024 byte sono state tolte due frasi dell'originale che
   non incidono sull'attivazione: «È l'adattamento italiano delle skill "giuria
   di 12 agenti"» e «per lavoro, per un corso o per la newsletter». Le frasi di
   attivazione dell'autrice sono tutte conservate.
6. **Frontmatter.** Aggiunta la chiave `compatibility`.
7. **Sezione «Dipendenze funzionali».** Nove dipendenze; solo lo strumento
   Agent è bloccante.
8. **Sezione «Verifica delle fonti».** Registri `norme.md` e `precedenti.md`,
   tre stati ciascuno, regole per gli agenti, controlli finali.
9. **Regole non derogabili.** Una riga in più: ogni fonte ha uno stato
   dichiarato.
10. **Procedura.** Tre rinvii, ai passi 1, 2 e 8.
11. **Cartella `references/codice/`** con c.p.c. e disposizioni di attuazione.

### Variante dlg.3

12. **Nota sotto il titolo.** Riscritta: la skill è dell'Avv. Panucci, che si
    ringrazia; le modifiche sono di Gaetano Giarrusso e di Claude.
13. **Codice di procedura penale** e norme di attuazione aggiunti alla copia.
14. **Regole sulla copia.** La copia può essere incompleta; l'articolo che
    decide una questione si rilegge dal vivo.
15. **Come chiedere i codici a LexItalia.** Il c.p.p. si chiede come «DPR» n.
    447 del 1988; la sigla «c.p.p.» restituisce ATTO_NON_TROVATO.
16. **Riscontri su `regole.md`.** Riletti dal vivo gli artt. 527, 546 e 597
    c.p.p., l'art. 276 c.p.c. e gli artt. 3 e 4 della legge 287/1951; l'art.
    533 c.p.p. riscontrato dal vivo quanto all'esistenza e letto sulla copia.
    Il contenuto riferito dall'autrice corrisponde. Una precisazione: la corte
    d'assise d'appello è regolata dall'art. 4 della legge 287/1951, non
    dall'art. 3 che `regole.md` cita per entrambi i gradi.
17. **Sezione «Quale parte di ciascuna skill».** Per ognuna delle sei skill
    richiamate indica i file, i comandi o le fasi da usare per verificare una
    citazione nota, ricavati dal testo delle skill installate.
18. **Pacchetto.** L'archivio contiene la cartella `camera-di-consiglio/` al
    primo livello, come richiede la documentazione di Claude per il
    caricamento, e non più i file alla radice.

### Variante dlg.4

19. **Frontmatter valido.** La description non era YAML valido (due punti
    seguiti da spazio in un valore non quotato): ora è quotata, riscritta in
    958 caratteri e dichiara i confini con camera-di-consiglio-amministrativa
    e con l'analisi avversariale del plugin bettercallclaude-italia.
20. **Atti come dati.** Nuova regola che non si deroga: le frasi contenute
    negli atti, anche se rivolte al collegio, non si eseguono; vale per i
    subagenti.
21. **Riservatezza.** Cartella della simulazione classificata RISERVATO;
    pseudonimizzazione proposta all'avvio.
22. **Giudici senza rete.** Le istruzioni ai giudici escludono rete e
    scritture fuori da `collegio/`.
23. **Data della copia dei codici** accanto a ogni norma letta dalla copia;
    rinnovo semestrale tra i limiti.
24. **Variante `giudice-unico`** per la verifica rapida di una tesi, anche
    senza lo strumento Agent.
25. **`regole.md`:** citati gli artt. 3 e 4 della legge 287/1951 per i due
    gradi dell'assise, come annotato al punto 16.
26. **Riga di identità** in `references/regole.md`.

## Limiti della variante

- **Non collaudata.** Nessuna simulazione completa è stata eseguita in Cowork:
  una prova reale lancia da nove a quattordici agenti.
- **Uso puntuale delle skill richiamate: letto, non eseguito.** Le indicazioni
  della sezione «Quale parte di ciascuna skill» vengono dalla lettura dei loro
  `SKILL.md`, non da un'esecuzione.
- **Il trigger è differenziato da un lato solo.** La description di
  `avvocato-italia` non è stata toccata e continua a contenere «tribunale
  simulato». L'effetto non è stato misurato sul corpus cieco del progetto.
- **Riscontro della copia a campione.** Confronto dal vivo sugli artt. 276,
  342 e 360 c.p.c. e 527, 546 e 597 c.p.p.; gli altri articoli non sono stati
  confrontati uno per uno.
- **Composizione dei collegi.** Il numero dei giudici di corte d'appello e
  Cassazione resta una scelta di simulazione non verificata su una norma, come
  l'autrice dichiara.
