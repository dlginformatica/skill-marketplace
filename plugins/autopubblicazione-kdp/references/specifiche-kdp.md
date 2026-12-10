# Specifiche tecniche KDP — valori, fonti e decisioni

IDENTITÀ: autopubblicazione-kdp v1.1.0 — codice 8F9A36 — gate 2026-12-07

Verifica: 30 ottobre 2026 sulle pagine d'aiuto ufficiali KDP (en_US). Ogni ID rimanda a
`https://kdp.amazon.com/en_US/help/topic/<ID>`. Gli script leggono gli stessi valori da
`dati/kdp-parametri.yaml`: in caso di aggiornamento si modificano entrambi e si aggiorna la data.

## Indice
1. Interno della copertina flessibile
2. Copertina rigida
3. Copertina della flessibile
4. Ebook: copertina e file
5. Costi di stampa
6. Royalty del cartaceo e IVA
7. Royalty dell'ebook
8. Metadati
9. Programmi e limiti operativi
10. Controlli di qualità KDP
11. Contraddizioni fra fonti e scelte prudenziali

## 1. Interno della copertina flessibile (GVBQ3CMEQW3W2VL6, G201857950, G201834180)

**Inchiostri e carte**: nero su bianca o crema (74–90 g/m²); nero su carta groundwood (60 g/m²,
novità disponibile anche su amazon.it); colore standard su bianca; colore premium su bianca (88–105 g/m²).

**Formati e pagine** (bianca / crema / groundwood / colore standard / colore premium):

| Formato (pollici) | Pagine |
|---|---|
| 5×8, 5.06×7.81, 5.25×8, 5.5×8.5, 6×9 | 24–828 / 24–776 / 24–812 / 72–600 / 24–828 |
| 6.14×9.21, 6.69×9.61, 7×10, 7.44×9.69, 7.5×9.25, 8×10 (grandi) | come sopra |
| 8.25×6, 8.25×8.25 | 24–800 / 24–750 / 24–784 / 72–600 / 24–800 |
| 8.5×8.5, 8.5×11 | 24–590 / 24–550 / 24–578 / 72–600 / 24–590 |
| 8.27×11.69 (A4) | 24–780 / 24–730 / 24–764 / non disponibile / 24–590 |

Formato «grande» (costi diversi): larghezza oltre 6,12" o altezza oltre 9". Formato personalizzato:
larghezza 4–8,5", altezza 6–11,69". KDP arrotonda il numero di pagine al pari.

**Abbondanza (bleed)**: 0,125" su alto, basso e lato esterno; pagina PDF = rifilo + 0,125" in
larghezza e + 0,25" in altezza (6×9 → 6,125×9,25). Se una sola pagina è al vivo, tutto il file va
impostato con abbondanza; con abbondanza si carica solo PDF.

**Margini minimi**:

| Pagine | Cucitura | Esterno senza bleed | Esterno con bleed |
|---|---|---|---|
| 24–150 | 0,375" | 0,25" | 0,375" |
| 151–300 | 0,5" | 0,25" | 0,375" |
| 301–500 | 0,625" | 0,25" | 0,375" |
| 501–700 | 0,75" | 0,25" | 0,375" |
| 701–828 | 0,875" | 0,25" | 0,375" |

La skill aggiunge un respiro tipografico ai minimi (`margini_progetto` nei parametri) e ricompone
finché la fascia di pagine non si stabilizza.

**Font e immagini**: corpo minimo 7 pt; tutti i font incorporati; immagini almeno 300 dpi (600 dpi
massimo consigliato); filetti di almeno 0,75 pt; retini grigi non sotto il 10%.

**File**: PDF fino a 650 MB (PDF/X-1a preferito ma non obbligatorio); pagine singole, non affiancate;
nessun segno di taglio, segnalibro, commento o annotazione; trasparenze appiattite; niente cifratura.

## 2. Copertina rigida (GAVW3FZZAKA2KY3B, GKZVNAAFYWVKZWL8, GDTKFJPNQCBTMRV6)

- Solo cartonato plastificato (case laminate), cartone da 2 mm, lucido o opaco; capitello per libri
  oltre 120 pagine; niente sovracoperta.
- Formati: 5.5×8.5, 6×9, 6.14×9.21, 7×10, 8.25×11. Pagine 75–550. Nero su bianca o crema, colore
  premium; niente colore standard né groundwood. Margini dell'interno: stessa tabella della flessibile.
- Copertina: PDF singolo (650 MB massimo, 40 MB consigliati); risvolto (wrap) 0,51" oltre il bordo;
  testo e immagini essenziali a 0,635" dal bordo del libro; cerniera di 0,4" fra dorso e area sicura,
  libera da testo e codice; codice a barre proprio 2×1,2", almeno 0,76" dal basso e 0,25" dalla cerniera.
- **Dorso della rigida: formula non pubblicata.** I valori si leggono dal calcolatore ufficiale
  https://kdp.amazon.com/en_US/cover-calculator (tipo di legatura «Hardcover», formato, carta, pagine).
- Marketplace: .com, .co.uk, .de, .es, .fr, .it, .nl, .ie, .com.be, .pl, .se. Non disponibile in
  Giappone né in distribuzione espansa.

## 3. Copertina della flessibile (G201953020, G201857950, G5HDYGP4BXLX4RUW)

- Larghezza = 0,125 + retro + dorso + fronte + 0,125; altezza = 0,125 + rifilo + 0,125.
- Spessore per pagina: bianca 0,002252"; crema 0,0025"; groundwood 0,00235"; colore premium 0,002347";
  colore standard 0,002252" o 0,002347" secondo la pagina (la skill usa il maggiore).
- Testo sul dorso solo oltre 79 pagine (la skill richiede 80); almeno 0,0625" fra testo e bordi del dorso.
  La skill omette il testo anche quando il dorso non consente un corpo di almeno 7 pt.
- Testo almeno 0,125" dentro il rifilo; cornici e bordi almeno 0,25" dentro il rifilo.
- Codice a barre: area di 2×1,2" nell'angolo inferiore destro del retro, a 0,25" da dorso e rifilo;
  le copertine con elementi grafici nell'area del codice automatico vengono respinte.
- File: PDF a pagina singola, 300 dpi; colori senza tinte piatte e senza spazi colore misti; i profili
  incorporati sono rimossi da KDP. La skill consegna un PDF rasterizzato a 300 dpi in un unico spazio
  RGB: nessuna trasparenza residua, nessuna miscela di spazi colore.
- Cartoncino 220 g/m², lucido o opaco.

## 4. Ebook: copertina e file (G6GTK3T3NUHKLEFX, G200634390, GULSQMHU5MNH4EZM, GGRXLC5USU4H67YM)

- Copertina: JPEG, PNG, GIF statico o TIFF (no SVG); lato lungo almeno 500 px, ogni lato al massimo
  10.000 px; fino a 50 MB; consigliato 2560×1600 px (altezza×larghezza), RGB.
- Manoscritto: DOC/DOCX, KPF, EPUB 2 o 3, HTML/ZIP, RTF, TXT; PDF solo per alcune lingue fra cui
  l'italiano. **MOBI non accettato** (riflessibile dal 1° agosto 2021, a layout fisso dal 18 marzo 2025).
- Ogni file HTML interno sotto 30 MB, meno di 300 file HTML.
- **Gli EPUB devono contenere una copertina interna** dichiarata con `properties="cover-image"`:
  la skill la incorpora, per questo le copertine si generano prima dell'ebook.

## 5. Costi di stampa (G201834340, GHT976ZKSKUXBB6H)

Costo = quota fissa + pagine × costo per pagina; arrotondato a 2 decimali; abbondanza e finitura non
incidono. Valori EUR (marketplace .it, .de, .fr, .es, .nl, .ie, .com.be), normale / grande:

| Flessibile | EUR |
|---|---|
| Nero, 24–110 pagine (solo fisso) | 2,05 / 2,48 |
| Nero, 110–828 pagine | 0,75 + 0,012 / 0,75 + 0,016 per pagina |
| Groundwood, 24–112 (solo fisso) | 1,98 / 2,39 |
| Groundwood, 114–828 | 0,75 + 0,0114 / 0,75 + 0,0152 |
| Colore premium, 24–40 (solo fisso) | 2,85 / 3,61 |
| Colore premium, 42–828 | 0,75 + 0,0525 / 0,75 + 0,0715 |
| Colore standard, 72–600 | 0,75 + 0,024 / 0,75 + 0,035 |

| Rigida | EUR |
|---|---|
| Nero, 75–108 (solo fisso) | 5,95 / 6,35 |
| Nero, 110–550 | 4,65 + 0,012 / 4,65 + 0,016 |
| Colore premium, 75–550 | 4,65 + 0,057 / 4,65 + 0,072 |

Le tabelle in USD e GBP sono nel file dei parametri. La data di entrata in vigore non è riportata
dalla pagina KDP; da fonte secondaria, 10 giugno 2025.

## 6. Royalty del cartaceo e IVA (G201834330, G77F3WPD3KQLJTFS, G8BKPU9AGVZSF9QF, GQTT4W3T5AYK7L45, GPQL5W3J6WNRCZTV)

- Royalty = quota × prezzo di listino IVA esclusa − costo di stampa.
- Quota 50% con prezzo fino a 9,98 € (o $; 7,98 £), 60% da 9,99 € (7,99 £). Introdotta il 10 giugno 2025.
- Distribuzione espansa (solo flessibile, tramite .com o .co.uk): 40% del prezzo meno il costo di stampa.
- Prezzo minimo = costo di stampa ÷ quota applicabile; massimo 250 € / $ / £.
- Nei marketplace UE il prezzo del cartaceo si inserisce **IVA esclusa** e KDP aggiunge l'IVA:
  Italia 4% (22% ordinaria), Germania 7%, Francia 5,5%, Spagna 4%, Paesi Bassi 9%, Irlanda 0%,
  Belgio 6%, Regno Unito 0%. L'aliquota ordinaria può applicarsi a libri per bambini, quaderni,
  libri di attività e libri con contenuti aggiuntivi.

## 7. Royalty dell'ebook (G200634500, G200634560, G201645450)

- 35% × (prezzo − IVA); 70% × (prezzo − IVA − costo di consegna).
- Costo di consegna per MB: amazon.it e altri marketplace euro 0,12 €; .com 0,15 $; .co.uk 0,10 £.
- Fascia per il 70% (dal 7 luglio 2026): EUR 2,69–12,99 IVA inclusa; USD 2,99–12,99; GBP 1,77–12,99.
- Minimi per il 35% secondo la dimensione del file (<3 MB, 3–10 MB, >10 MB): EUR 0,89 / 1,79 / 2,69;
  massimo 215 €.
- Il 70% richiede un prezzo almeno del 20% inferiore a quello di ogni edizione cartacea; le opere di
  pubblico dominio ricevono solo il 35%.
- Italia: IVA 22% sugli ebook senza ISBN; 4% con ISBN proprio dell'ebook secondo la pagina KDP (per
  l'Agenzia delle Entrate l'ISBN è necessario ma non sufficiente: `conformita.md` §6); l'ISBN del
  cartaceo non va riutilizzato.

## 8. Metadati (G201097560, GW7J4WEKBVU25YEC, G201189630, G201298500, G200652170, G201506310, G2BWJN2BY98T5PV2, G200743940, G200673300)

- Titolo + sottotitolo: meno di 200 caratteri. Marchio editoriale: 100 caratteri.
- Nuova edizione obbligatoria per variazioni del numero di pagine oltre il 10% o di titolo, autore, ISBN,
  formato, inchiostro/carta.
- Descrizione: 4000 caratteri tag inclusi; tag ammessi `<br> <p> <b> <em> <i> <u> <h4>–<h6> <ol> <ul> <li>`;
  vietati URL, recapiti, recensioni, citazioni, prezzi, informazioni a scadenza, emoji.
- Collaboratori: fino a 10; l'autore principale non si cambia dopo la pubblicazione; i traduttori vanno indicati.
- Parole chiave: fino a sette voci (limite per casella non pubblicato: la skill avvisa oltre 50 caratteri).
- Categorie: 3 per libro, scelte dopo il marketplace principale.
- Fasce d'età: 0–2, 3–5, 6–8, 9–12, 13–17; dichiarazione obbligatoria su contenuti sessualmente espliciti.
- Lingua italiana supportata per ebook, flessibile e rigida.
- Pubblico dominio: va differenziato (tradotto, annotato o illustrato con almeno 10 illustrazioni
  originali, indicato nel titolo); descrizione che apre con un elenco puntato delle differenze.

## 9. Programmi e limiti operativi

- Copie di prova e d'autore: prezzo pari al costo di stampa più spedizione; massimo 5 prove o 999 copie
  d'autore per ordine; le prove recano la dicitura «Not for Resale» (G2MYNEKHT443C2H2, GVEG4YA9G2T7N6DR).
- KDP Select: esclusiva digitale di 90 giorni; Kindle Unlimited è stato rinominato **Kindle+**; cinque
  giorni gratuiti o un Countdown Deal per periodo (Countdown solo su .com e .co.uk); recesso entro 3 giorni.
- Preordine: solo ebook; fino a 18 mesi per i preordini creati dal 2 settembre 2026; file definitivo
  72 ore prima dell'uscita (G201499380). Cartaceo: uscita programmata fino a 90 giorni, blocco 5 giorni prima.
- **Limiti settimanali**: 2 nuovi titoli e 2 nuovi invii per formato a settimana, azzeramento la
  domenica alle 00:00 UTC (G202172740).
- A+ Content: per libri pubblicati o in preordine, anche su amazon.it in italiano; fino a 5 moduli;
  immagini JPG/PNG RGB (testo sovrapposto minimo 970×300, consigliato 1940×600; tre immagini minimo
  300×300, consigliato 600×600); peso 2 MB (valore prudenziale fra 2 e 3 MB).
- Author Central: modificabile su .com, .co.uk, .de, .fr, .co.jp, .com.br; su amazon.it la pagina è
  generata dai dati statunitensi e non modificabile (G200644310).
- Kindle Previewer 4: Windows 10 o successivo, macOS 12 o successivo (G202131170).
- Virtual Voice (audiolibri con voce sintetica): beta su invito; lingua dell'ebook inglese, spagnolo,
  italiano o francese; distribuzione solo sul marketplace statunitense (GJSXT4GZLP4PL62B).

## 10. Controlli di qualità KDP (G201834260, G200952510)

Cartaceo: controllo automatico del previewer (margini, dimensioni, font) e revisione manuale; al
massimo 4 pagine bianche consecutive all'inizio o nel corpo e 10 alla fine; testo sotto 7 pt respinto;
testo sul dorso sotto le 79 pagine respinto; copertina a pagina singola senza bordi bianchi; interno e
copertina devono coincidere con titolo, autore, ISBN, marchio e lingua inseriti; respinti font non
incorporati, trasparenze, formato errato, pagine mancanti, testo segnaposto, filigrane, file bloccati,
assenza del titolo sul fronte. Ebook: respinte le scansioni a pagina intera; controllati copertine
duplicate, immagini illeggibili, collegamenti e indice non funzionanti, contenuti mancanti.

## 11. Contraddizioni fra fonti e scelte prudenziali

| Punto | Fonti | Scelta della skill |
|---|---|---|
| Testo sul dorso | «più di 79» contro «almeno 79» pagine | 80 pagine |
| Spessore colore standard | 0,002252" contro 0,002347" | 0,002347" (dorso non sottostimato) |
| Fasce costo bianco e nero | 24–110 e 110–828 si sovrappongono | costo maggiore a 110 pagine |
| Copertina ebook | due pagine con requisiti diversi | pagina più recente (G6GTK3T3NUHKLEFX) |
| Pagine flessibile nel calcolatore | 24–830 contro 828 delle pagine d'aiuto | 828 |
| Pagine minime rigida nel calcolatore | 76 contro 75 | 75 dalle pagine d'aiuto; verificare nel calcolatore |
| Peso immagini A+ | 3 MB contro 2 MB | 2 MB |
| Margine sicuro rigida | «0,635" dal bordo del libro» | dal rifilo (lettura più prudente) |
| Soglia SEK rigida/flessibile | 98/99 contro 109/110 | non usata (marketplace non predefinito) |
