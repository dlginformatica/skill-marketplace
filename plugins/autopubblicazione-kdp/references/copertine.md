# Copertine: progetto grafico, tre vie di realizzazione, controlli

## Indice
1. Che cosa produce la skill
2. Scelta della via e del modello
3. Via tipografica
4. Via illustrazione AI (connettori)
5. Via artwork dell'autore
6. Copertina rigida e calcolatore KDP
7. Controlli automatici e revisione visiva
8. Diritti e dichiarazioni

## 1. Che cosa produce la skill

| File | Uso |
|---|---|
| `uscita/ebook/<slug>-copertina-ebook.jpg` | Copertina ebook 1600×2560 px, JPEG RGB; incorporata anche nell'EPUB |
| `uscita/<formato>/<slug>-copertina-<formato>.pdf` | Copertina avvolgente da caricare, rasterizzata a 300 dpi, pagina singola |
| `…-anteprima.png` | Controllo visivo, non si carica |
| `…-guide.png` | Rifilo e dorso (rosso), zone sicure e cerniera (blu), area del codice a barre |

La composizione tipografica è sempre della skill (Typst, `templates/copertina.typ`): titolo, sottotitolo,
serie, autore, dorso, quarta, biografia breve, area del codice a barre lasciata libera. Il corpo del
titolo si riduce automaticamente finché il testo sta nel riquadro.

## 2. Scelta della via e del modello

Presenta all'autore le tre vie con i loro effetti, poi genera **prima la sola copertina ebook** come
pilota (`kdp.py copertine <progetto> --formato ebook`), mostrala, e solo dopo l'approvazione produci le
copertine cartacee.

| Via | Quando sceglierla | Effetti |
|---|---|---|
| Tipografica | Saggistica, poesia, narrativa letteraria; budget nullo; tempi brevi | Nessun diritto di terzi, nessuna dichiarazione AI per le immagini |
| Illustrazione AI | Narrativa di genere, ragazzi, quando serve un'immagine evocativa | Dichiarazione KDP obbligatoria; immagine probabilmente non tutelata dal diritto d'autore |
| Artwork dell'autore | Illustrazione o fotografia propria o licenziata | Serve la conferma scritta dei diritti; controllo di risoluzione |

## 3. Via tipografica

`copertina.via: tipografica` e `copertina.modello`:

| Modello | Carattere del titolo | Indicato per |
|---|---|---|
| `classica` | Cormorant (serif da titolazione), cornice doppia e ornamento | Narrativa letteraria, classici, memorie |
| `moderna` | Fira Sans, allineamento a sinistra, fascia di colore con l'autore | Saggistica, manuali, attualità |
| `minimale` | EB Garamond, molto spazio bianco | Poesia, saggistica colta |
| `geometrica` | Bebas Neue in maiuscolo, motivo generativo originale | Narrativa di genere, thriller, fantascienza |

Palette: `auto` (scelta per genere e seme) oppure `notte`, `carta`, `salvia`, `inchiostro`, `mare`,
`terracotta`, `giallo`, oppure un dizionario `{sfondo, testo, accento, testo_su_accento}` con colori
esadecimali. Il modello `geometrica` usa `copertina.seme`: cambiare il seme cambia il disegno in modo
riproducibile; il motivo occupa solo la fascia centrale e non interferisce con titolo e autore.
I font inclusi sono distribuiti con licenza SIL Open Font License (file `OFL.txt` in `assets/fonts/`).

## 4. Via illustrazione AI (connettori)

1. Verifica quali strumenti di generazione di immagini sono disponibili nella sessione (es. generazione
   immagini di Canva, Adobe Firefly tramite Adobe, Figma, ElevenLabs). Se nessuno è disponibile, proponi
   la via tipografica o l'artwork dell'autore.
2. Componi il prompt a partire dal contenuto del libro, in modo descrittivo e senza nomi propri:
   soggetto, ambientazione, luce, palette, tecnica (illustrazione, acquerello, fotografia), atmosfera.
   Specifica sempre: **formato verticale 5:8, nessun testo, nessuna lettera, nessuna firma, spazio
   libero nel terzo superiore per il titolo e nel sesto inferiore per l'autore**.
3. Non chiedere immagini che imitino personaggi, marchi, opere esistenti, persone reali o lo stile
   riconoscibile di artisti viventi.
4. Genera 2–4 varianti e lascia scegliere l'autore. Risoluzione minima: per il fronte della flessibile
   servono (rifilo + 0,125") × (altezza + 0,25") a 300 dpi (5,5×8,5" → 1688×2625 px); per l'ebook
   1600×2560 px. Se lo strumento produce immagini più piccole, usa la sua funzione di ingrandimento o
   espansione generativa, poi ricontrolla.
5. Porta il file nel progetto (es. `sorgente/copertina/illustrazione.jpg`). Se il workspace non può
   scaricare l'immagine dal servizio, chiedi all'autore di allegarla alla conversazione o di salvarla
   nella cartella collegata.
6. Imposta `copertina.via: immagine`, `copertina.immagine_fronte`, e, **dopo conferma dell'autore**,
   `contenuti_ai.immagini: generato` e `copertina.credito_immagine` (es. «Illustrazione di copertina
   generata con strumenti di intelligenza artificiale»).
7. Il retro e il dorso prendono automaticamente un colore armonizzato con la parte bassa
   dell'illustrazione, con contrasto del testo di almeno 7:1.

## 5. Via artwork dell'autore

- Chiedi conferma che l'autore detenga i diritti di riproduzione commerciale (opera propria, licenza
  d'uso, contratto con l'illustratore) e registra l'eventuale credito.
- Stesse soglie di risoluzione della via AI; lo script segnala immagini insufficienti e ritagli dovuti
  a proporzioni diverse dal pannello.
- Se l'autore fornisce una copertina già completa di testo, non usare questa skill per sovrapporre un
  secondo titolo: verifica solo dimensioni e aree sicure.

## 6. Copertina rigida e calcolatore KDP

KDP non pubblica la formula del dorso della rigida. Procedura:

1. Genera l'interno della rigida (`kdp.py interno <progetto> --formato rigida`) e annota il numero di pagine.
2. Apri https://kdp.amazon.com/en_US/cover-calculator: tipo di legatura «Hardcover», formato, carta,
   numero di pagine. Riporta in `kdp.rigida.calcolatore` larghezza totale, altezza totale e dorso in pollici.
3. Rigenera la copertina rigida: la marcatura PROVVISORIA scompare e la verifica controlla le dimensioni.

Se il numero di pagine cambia, il calcolatore va riletto.

## 7. Controlli automatici e revisione visiva

Automatici: contrasto WCAG del testo su sfondi pieni (errore sotto 3:1, avviso sotto 4,5:1);
risoluzione e proporzioni delle immagini; testo sul dorso solo da 80 pagine e con corpo ≥ 7 pt;
dimensioni esatte del PDF; area del codice a barre libera; peso del file.

Revisione visiva (sempre, sulle anteprime): leggibilità del titolo in miniatura (riduci l'immagine a
160 px di larghezza: il titolo deve restare leggibile), equilibrio fra titolo e immagine, assenza di
elementi importanti vicino al rifilo, coerenza fra fronte, dorso e retro, assenza di testo
nell'immagine generata.

## 8. Diritti e dichiarazioni

- Un'immagine interamente generata con AI è con ogni probabilità priva di tutela autoriale in Italia
  (L. 22 aprile 1941, n. 633, art. 1, come modificato dalla L. 23 settembre 2025, n. 132, art. 25):
  altri potrebbero riutilizzarla. Dillo all'autore.
- KDP richiede di dichiarare le immagini generate con AI (copertina e interno), anche se ritoccate.
- Immagini fotorealistiche di persone o luoghi reali che possano sembrare autentiche possono ricadere
  negli obblighi di trasparenza dell'AI Act (Reg. (UE) 2024/1689, art. 50): evitarle in copertina.
