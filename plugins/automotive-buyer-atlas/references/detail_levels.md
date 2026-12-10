# Livelli di dettaglio e pagine dense

## Baseline

Il progetto XPeng corrente definisce il **livello 5/10**: 122.511 parole, circa 273 pagine A4, 26 capitoli, 613 citazioni, 77 tabelle e 11 immagini. La densità osservata è circa **449 parole equivalenti per pagina**.

## Scala predefinita

| Livello | Pagine dense indicative | Parole minime | Obiettivo |
|---:|---:|---:|---|
| 1 | 20–35 | 9.000–16.000 | Dossier decisionale essenziale |
| 2 | 40–65 | 18.000–29.000 | Guida tecnica compatta |
| 3 | 75–110 | 34.000–50.000 | Manuale d'acquisto esteso |
| 4 | 130–190 | 58.000–85.000 | Monografia approfondita |
| 5 | 240–300 | 108.000–135.000 | Baseline XPeng enciclopedica |
| 6 | 320–420 | 144.000–189.000 | Enciclopedia multi-mercato |
| 7 | 450–600 | 203.000–270.000 | Opera di riferimento specialistica |
| 8 | 650–850 | 293.000–383.000 | Trattazione professionale ampia |
| 9 | 900–1.150 | 405.000–518.000 | Corpus quasi esaustivo |
| 10 | 1.200+ | 540.000+ | Archivio editoriale massimo verificabile |

Il target parole è `max(450 × pagine richieste, minimo livello)`. Tabelle, grafici e immagini possono ridurre le parole di una pagina soltanto se occupano spazio informativo reale. Non contare copertina, colophon, pagine bianche, separatori o bibliografia come pagine di contenuto richieste.

## Densità

Una pagina di contenuto deve avere almeno il 60% dell'area utile occupata da testo, tabella o figura pertinente. La mediana deve superare il 72%. Nessuna sequenza di due pagine può scendere sotto il 55%. Un capitolo non può iniziare con una pagina contenente soltanto titolo e poche righe.

## Override dell'utente

Se l'utente indica pagine e livello, soddisfare entrambi. Se sono incompatibili, aumentare le pagine o spiegare perché il livello richiiede più spazio; non comprimere illeggibilmente e non diluire il testo.
