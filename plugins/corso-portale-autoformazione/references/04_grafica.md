# corso-portale-autoformazione — § 4 — Grafica

> Parte del riferimento della skill `corso-portale-autoformazione`. I rinvii «§ N» puntano alle sezioni elencate nell'indice di `SKILL.md`, che indica in quale file si trova ciascuna. Il contenuto è quello del `SKILL.md` unico fino alla versione senza numero (novembre 2026), diviso senza modifiche di merito nella 2.0.0; il § 4.2 è aggiunto nella 2.3.0.

## 4. Grafica

Si applicano i parametri del § 1.8:
- barra di avanzamento della lettura;
- testata a gradiente con i colori del modulo e chip (durata, livello, modulo);
- figure animate leggere;
- riquadri colorati per tipo;
- esercizi interattivi;
- ripasso a scatole (Leitner).

Accessibilità: focus visibile, testo alternativo delle figure, contrasto sufficiente, nessuna informazione affidata al solo colore. Le presentazioni usano la stessa palette.

### 4.1 Diagrammi, grafici, foto e immagini

Ogni lezione combina quattro tipi di visivo, scelti in base a ciò che il visivo deve far capire:

| Visivo | Blocco | Quando usarlo |
|---|---|---|
| Diagramma | `diag` | processi, architetture, flussi, confronti concettuali; SVG scritto a mano, animato con SMIL |
| Grafico di dati | `grafico` | numeri da confrontare o andamenti: barre, barre orizzontali, linee, anello |
| Schermata | `img`, tipo `schermata` | interfacce e risultati reali dei comandi, presi nel laboratorio |
| Foto, illustrazione, schema raster | `img`, tipo `foto`, `illustrazione`, `schema` | oggetti fisici (hardware, apparati), scene d'uso, schemi non riproducibili in SVG |

Grafico:
```js
{ t: "grafico", tipo: "barre" | "barre_o" | "linee" | "torta", tit, unita, x: [etichette], serie: [{ nome, v: [numeri] }],
  cap, fonte: { t, url, data } }        // oppure illustrativo: true, se i dati sono esempi
```
Il generatore usa i colori della palette e i numeri in formato italiano. Mette la legenda quando le serie sono più di una e scrive nel testo alternativo tutti i dati. Il grafico si anima nel browser ed è statico nei manuali e nelle slide. I dati reali hanno sempre fonte con URL e data di verifica; quelli di esempio sono marcati `illustrativo` e la didascalia lo dice.

Immagine:
```js
{ t: "img", src: "media/NN-nome.webp", w, h, tipo: "foto" | "schermata" | "illustrazione" | "schema",
  alt, cap, credito, licenza, fonte_url, data }
```

Regole per le immagini:
- **Provenienza ammessa** (`liste.licenze_immagini`):
  - opera propria: schermate fatte nel laboratorio, illustrazioni realizzate per il corso;
  - CC0 e pubblico dominio;
  - CC BY e CC BY-SA, con attribuzione;
  - licenza d'uso del produttore, documentata con URL (per esempio il press kit di un'apparecchiatura);
  - generata con IA, distinta dall'opera propria, alle condizioni del § 4.2.
- **Escluse:**
  - archivi fotografici commerciali;
  - immagini prese dal web senza licenza verificata;
  - foto di personaggi pubblici o di persone riconoscibili;
  - copertine, opere d'arte, personaggi protetti;
  - loghi usati come decorazione.
- **Schermate.**
  - Si fanno nel laboratorio, con il consenso dell'utente se richiedono di installare o aprire programmi sul suo PC.
  - Non devono mostrare nomi host interni, utenti, indirizzi, chiavi o dati personali: si oscurano o si usano ambienti di prova con pseudonimi.
- **Testo alternativo** (`alt`): descrive ciò che l'immagine mostra e che serve alla lezione, non «immagine di…». Almeno `alt_caratteri` caratteri.
- **Formato e peso.** WebP preferito; peso massimo `media_max_kb`, lato massimo `lato_max_px`; `w` e `h` uguali alle dimensioni reali del file.
- **Didascalie.** Riportano credito e licenza («Immagine: Ufficio USIS, opera propria.»). `tools/crediti.py` genera il registro `media/CREDITI.md`, che va nel pacchetto e nel MANIFEST.

Funzionamento tecnico:
- `assets/visivi.js` trasforma `grafico` e `img` in figure accessibili (blocchi `diag`). Pagine del portale, manuali, presentazioni, forma Markdown e validatore li trattano quindi come le altre figure, e contano tra le `figure` di S3.
- `applica-modello.py` aggancia `visivi.js` ai costruttori, `build.mjs` e `mono.mjs`, e ai generatori, `comune.mjs`.
- Nelle pagine del portale le immagini si richiamano dalla cartella `media/`; nei manuali e nelle slide si incorporano.

Controlli V del validatore:
- V1, V3: numero minimo di grafici, immagini e schermate;
- V2: dati coerenti, tipo ammesso, fonte o marcatura illustrativa;
- V4: testo alternativo e didascalia;
- V5: credito, licenza ammessa, fonte e data;
- V6: file in `media/`, formato, peso e dimensioni.

Nella revisione qualitativa ogni figura si guarda nel montaggio: leggibilità, coerenza con il testo, nessun dettaglio riservato visibile.

### 4.2 Illustrazioni e vignette generate con IA

Regola del titolare del 10 dicembre 2026, in vigore dalla 2.3.0 della skill. Vale per ogni immagine del corso (`img`) e per ogni vignetta del contorno (§ 6.4) prodotta con un servizio generativo, anche se poi ritoccata a mano.

**Perché una voce a parte.** L'art. 1, primo comma, della L. 22 aprile 1941, n. 633, come modificato dall'art. 25 della L. 23 settembre 2025, n. 132 (G.U. n. 223 del 25/09/2025), protegge le opere dell'ingegno umano, anche create con l'ausilio dell'intelligenza artificiale, purché siano risultato del lavoro intellettuale dell'autore [DA VERIFICARE il testo vigente su Normattiva alla data del corso]. Un'immagine ottenuta da un prompt senza un apporto creativo umano rilevante può quindi non essere opera propria in senso pieno, e la sua licenza dipende dai termini del servizio.

1. **Voce di licenza.** In `liste.licenze_immagini` la voce è «generata con IA», distinta da «propria». Se il validatore del modello non la conosce ancora, si aggiunge alla lista in `parametri.json` del corso e si dichiara nel CHANGELOG.
2. **Campi obbligatori** di ogni immagine o vignetta con questa voce:
   - `credito`: «Illustrazione generata con <servizio> (<modello>), revisione <responsabile>»;
   - `licenza`: «uso secondo i termini di <servizio> del <data dei termini>»;
   - `fonte_url`: URL dei termini d'uso letti;
   - `data`: data della generazione;
   - `prompt`: percorso del file con il prompt usato, conservato in `media/prompt/` o `contorno/prompt/` e incluso nel MANIFEST;
   - `revisione`: data e responsabile della revisione umana, che guarda l'immagine intera e la confronta con il testo della lezione.
3. **Vietati** nei prompt e nei risultati: persone reali o riconoscibili; personaggi protetti, loghi e marchi; richiami allo stile di artisti viventi, di studi di animazione o di serie; oggetti, divise e segnaletica di altri paesi quando la lezione parla di un contesto italiano.
4. **Niente testo didattico dentro le immagini raster.** Il testo va in SVG sovrapposto o nella didascalia. Se resta nell'immagine, si trascrive per intero nel testo alternativo e si controlla lettera per lettera.
5. **Trasparenza.** La didascalia dice «generata con IA». La regola vale anche dove l'art. 50 del Reg. (UE) 2024/1689, che si applica dal 2 agosto 2026, non lo imporrebbe, perché un'illustrazione didattica non è un deep fake [DA VERIFICARE eventuali modifiche al calendario dell'art. 50 alla data del corso].
6. **Termini del servizio.** Prima di usare un servizio generativo si leggono i suoi termini d'uso e quelli dei fornitori dei modelli che richiama, e si registra nel registro delle fonti se consentono l'uso previsto (per una pubblica amministrazione, anche l'uso istituzionale). Senza questa verifica l'immagine non entra nel corso [DA VERIFICARE caso per caso].
7. **Peso e formato.** Valgono `media_max_kb` e `lato_max_px` del § 4.1: un'immagine generata in PNG si converte in WebP prima di entrare in `media/` o in `contorno/`.
8. **Registro.** `tools/crediti.py` riporta queste immagini in `media/CREDITI.md` con servizio, modello, data dei termini e revisione; il controllo V5 le tratta come le altre licenze ammesse.
