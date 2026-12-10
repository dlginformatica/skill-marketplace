# Metadati, descrizione, quarta di copertina e materiali di presentazione

Guida per redigere, a partire dal testo, le bozze che l'autore approva. Limiti e divieti sono quelli
KDP verificati (vedi `specifiche-kdp.md` §8 e `conformita.md` §2); le indicazioni di scrittura sono
scelte editoriali della skill.

## Principi

1. **Il libro, non il venditore.** Descrizione e quarta raccontano che cosa il lettore troverà; niente
   superlativi non dimostrabili, niente «capolavoro», «imperdibile», «bestseller».
2. **Niente fatti inventati.** Premi, recensioni, tirature, dati biografici e citazioni di terzi
   entrano solo se forniti e documentati dall'autore; nella descrizione KDP le recensioni non sono
   ammesse comunque.
3. **Coerenza.** Titolo, sottotitolo, nome dell'autore e numero di serie devono coincidere fra
   `libro.yaml`, copertina, frontespizio, EPUB e modulo KDP: KDP respinge i disallineamenti.
4. **Registro.** Italiano editoriale sobrio; si evitano anglicismi superflui e formule promozionali.

## Titolo e sottotitolo

- Il titolo è quello del frontespizio, senza aggiunte («romanzo», «edizione speciale», parole chiave).
- Il sottotitolo descrive il genere o il tema quando il titolo da solo non lo dice
  (es. «Romanzo di una stagione in montagna»). Totale sotto 200 caratteri.
- Divieti: riferimenti ad altri autori o titoli, marchi altrui, «gratis», «bestseller», HTML.

## Descrizione per la pagina prodotto (fino a 4000 caratteri, tag inclusi)

Struttura consigliata, 150–300 parole per la narrativa, 200–400 per la saggistica:

1. **Aggancio** (1–2 frasi): la situazione o la domanda centrale, in grassetto se utile (`<b>`).
2. **Sviluppo** (1–2 paragrafi): personaggi e conflitto senza rivelare il finale (narrativa);
   problema, approccio e risultati concreti per il lettore (saggistica).
3. **Per chi è** (facoltativo): un breve elenco `<ul><li>` di temi o benefici, utile soprattutto
   per la saggistica e la manualistica.
4. **Chiusura**: tono, ambientazione o promessa di lettura; niente inviti all'acquisto o alle recensioni.

Tag ammessi: `<br> <p> <b> <em> <i> <u> <h4> <h5> <h6> <ol> <ul> <li>`. Il testo semplice in
`libro.descrizione` viene convertito in paragrafi; lo script rimuove e segnala i tag non ammessi.

## Quarta di copertina (cartaceo)

- 120–180 parole; deve stare nel retro con un corpo leggibile (lo script riduce il corpo fino a 7,5 pt
  e segnala nell'anteprima se lo spazio non basta).
- Struttura editoriale italiana: incipit narrativo o domanda, sviluppo, una riga sulla natura del libro.
- La biografia breve (40–80 parole) va in `biografia_autore`; sopra le 90 parole non viene stampata in
  quarta ma resta nella nota sull'autore in coda al volume.

## Parole chiave (fino a 7 caselle)

Obiettivo: coprire ricerche reali dei lettori che **non** sono già coperte da titolo, sottotitolo e
categorie.

- Usare espressioni di 2–4 parole come le digiterebbe un lettore: «gialli ambientati in Sicilia»,
  «romanzo storico Risorgimento», «manuale fotografia di paesaggio».
- Mescolare: genere e sottogenere, ambientazione, epoca, temi, tipo di protagonista, pubblico,
  occasione d'uso (saggistica: problema risolto).
- Non ripetere parole del titolo né nomi di categorie (spazio sprecato: lo script lo segnala).
- Divieti KDP: nomi di altri autori o loro libri, marchi non propri, termini temporanei («novità
  2026»), soggettivi («il migliore»), «gratis», «bestseller», nomi di programmi Amazon (Kindle+, KDP
  Select), virgolette, HTML.
- Lunghezza per casella: KDP non pubblica il limite; la skill avvisa oltre 50 caratteri.

## Categorie (3)

- Scegliere le categorie più specifiche e pertinenti, non le più generiche: «Narrativa > Gialli >
  Procedurali» è preferibile a «Narrativa > Generale».
- Le categorie si selezionano nel selettore KDP dopo il marketplace principale; i nomi in
  `libro.yaml` sono la proposta da cercare nel selettore e possono differire nella denominazione.
- Per la saggistica, una categoria per la materia, una per l'approccio (manuale, divulgazione), una
  per il pubblico, se esistono.

## Biografia dell'autore

- Fornita dall'autore; la skill la uniforma nel registro e nella lunghezza, senza aggiungere fatti.
- Versione breve (quarta, 40–80 parole) e versione estesa (nota sull'autore in fondo al volume e
  Author Central sui marketplace dove è modificabile).

## Materiali promozionali

- `promozione.slogan`: una frase, al massimo 12 parole, coerente con la descrizione.
- `promozione.estratto`: una citazione breve **dal libro stesso**, verificata nel testo.
- Le immagini A+ e social (`uscita/promozione/`) si rigenerano automaticamente da copertina, slogan
  ed estratto.

## Dichiarazioni dell'autore da raccogliere

| Campo | Domanda da porre | Conseguenza |
|---|---|---|
| `contenuti_ai` | Testo, immagini o traduzione sono stati generati con AI? | Obbligo di dichiarazione a KDP se «generato» |
| `diritti.dominio_pubblico` | L'opera è in pubblico dominio? | Differenziazione obbligatoria, solo 35%, niente Select |
| `kdp.ebook.kdp_select` | Esclusiva digitale di 90 giorni? | Kindle+ e promozioni; niente vendita dell'ebook altrove |
| `kdp.ebook.drm` | Protezione DRM? | Non modificabile dopo la pubblicazione |
| `pubblico.contenuti_per_adulti` | Contenuti o immagini sessualmente espliciti? | Esclusione da categorie per ragazzi e ricerca generale |
| `kdp.isbn` | ISBN gratuito KDP o proprio? | Marchio «Independently published» oppure il proprio |
