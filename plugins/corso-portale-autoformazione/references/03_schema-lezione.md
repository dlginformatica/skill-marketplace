# corso-portale-autoformazione — § 3 — Schema della lezione

> Parte del riferimento della skill `corso-portale-autoformazione`. I rinvii «§ N» puntano alle sezioni elencate nell'indice di `SKILL.md`, che indica in quale file si trova ciascuna. Il contenuto è quello del `SKILL.md` unico fino alla versione senza numero (novembre 2026), diviso senza modifiche di merito nella 2.0.0.

## 3. Schema della lezione (`lezioni/NN.js`)

Campi:
- identificazione e metadati: `n, titolo, sottotitolo, modulo{n,nome,colore,colore2}, durata, livello, versione, verificato`;
- fonti e incertezze: `versioni[[strumento, dettaglio, data, url]], daVerificare[]`;
- apertura: `prerequisiti[], badge{ico,nome,motivo}, ripasso[], aggancio, obiettivi[{t,bloom}]`;
- corpo: `sezioni[{id,titolo,blocchi[]}]`;
- pratica: `esercizi[], lab{titolo,consenso,intro,passi[{t,verifica}],senzaInstallazione}, errori[[errore, sintomo, rimedio]]`;
- verifica e ripasso: `quiz[{q,opz,ok,spiega,ob}], flashcard[{f,r}], sfida`;
- chiusura: `video[{t,url,x,autore,verificato}], extra[], riepilogo[], prossima, glossario{termine: definizione}, fonti[{t,url,nota}]`.

Tipi di blocco:
- `p`: paragrafo;
- `diag`: diagramma SVG scritto a mano, con `cap`, animato con SMIL `<animate>`, `role="img"` e `aria-label`;
- `grafico`: grafico di dati generato da `assets/visivi.js` (§ 4.1);
- `img`: foto, schermata, illustrazione o schema raster in `media/` (§ 4.1);
- `calc`: calcolatore, con `fn` e `md`;
- `callout`: riquadro, con k = nota, attenzione, limite…;
- `tab`;
- `term`: terminale con soli comandi reali, sempre con output o commento;
- `code`, `schede`, `confronto`, `tempo`, `passi`.

Termini di glossario nel testo come `[[termine]]`.

Laboratorio in due modalità: con installazione (dichiara che cosa installa e chiede il consenso) e «senza installare nulla».

Quiz:
- ogni obiettivo coperto (`ob`);
- risposta corretta non sistematicamente la più lunga e in posizioni variate;
- distrattori plausibili;
- `spiega` motiva la risposta;
- una domanda che si capisce solo dentro la lezione («nella figura qui sopra», «il comando appena visto») porta `esame: false` e non entra nella pagina d'esame (§ 6.3); `esame.mjs` esclude comunque quelle che contengono questi rimandi e le elenca nella banca.

Monografie: stesso schema, più `monografia`, `lezioni` collegate e `prerequisiti`.
