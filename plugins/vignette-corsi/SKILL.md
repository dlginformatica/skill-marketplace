---
name: vignette-corsi
description: "Scrive vignette e brevi strisce didattiche in SVG per il contorno dei corsi del portale di autoformazione (postura 6 o superiore): sceneggiatura legata alla lezione, personaggi propri, testo vivo nei fumetti, controlli di accessibilità, voce contorno.vignette pronta. Non per illustrazioni raster generate con IA, che seguono il § 4.2 della skill corso-portale-autoformazione."
license: "Proprietaria — Gaetano Giarrusso, uso interno"
compatibility: "Richiede Python 3.8 o successivo (solo libreria standard) per gli script; per l'anteprima PNG serve un browser o Chromium. Usata insieme alla skill corso-portale-autoformazione 2.3.0 o successiva."
metadata:
  version: '1.0.0'
  updated: '2026-12-10'
---

# Vignette per i corsi

Questa skill produce le vignette del **contorno** dei corsi per il portale di autoformazione: brevi scene umoristiche o di dialogo, in SVG, che il portale mostra solo dalla posizione di postura indicata (di solito 6 o 7, § 6.4 della skill `corso-portale-autoformazione`). La vignetta non insegna nulla di nuovo: riprende in forma leggera un concetto già spiegato nella lezione, e la didattica del corso resta identica a tutte le posture.

Lingua: italiano. Registro sobrio anche nell'umorismo: niente sarcasmo verso il discente, niente stereotipi, niente punti esclamativi nei testi dei fumetti salvo il segno grafico della sorpresa.

## 1. Quando si usa

- Il corso ha `postura.massima` 6 o superiore e l'utente vuole vignette nel contorno.
- La skill `corso-portale-autoformazione` chiede vignette per una o più lezioni.
- L'utente chiede una vignetta o una striscia didattica per una lezione.

Non si usa per diagrammi (blocco `diag` del corso), per foto o schermate, né per illustrazioni raster generate con un servizio di IA: queste seguono il § 4.2 della skill dei corsi.

## 2. Procedura

1. **Leggere la lezione.** Si apre la lezione (`lezioni/NN.js` o la sua forma Markdown) e si individua un solo concetto, già spiegato nel testo, adatto a una scena: un equivoco frequente, una distinzione, un errore tipico. Si registra la frase della lezione da cui nasce la vignetta.
2. **Sceneggiatura.** Si scrive la scena secondo `references/01_sceneggiatura.md`: da 1 a 3 riquadri, al massimo 3 personaggi e 2 fumetti per riquadro, al massimo 25 parole per fumetto. Il fatto tecnico detto nei fumetti deve coincidere con la lezione: se la lezione dice altro, si corregge la vignetta, non la lezione.
3. **Specifica JSON.** Si compila la specifica (`assets/esempio.json` per una vignetta, `assets/esempio-striscia.json` per una striscia) con titolo, descrizione accessibile, lezione, posizione minima, personaggi ed espressioni dal catalogo di `references/02_personaggi.md`, e la palette del corso se diversa da quella predefinita.
4. **Generazione.** `python3 scripts/vignetta.py <specifica.json> contorno/<sigla>-lNN-vignetta.svg`. Lo script rifiuta palette con contrasto insufficiente, troppi personaggi o fumetti, fumetti troppo lunghi e personaggi o espressioni sconosciuti; stampa la voce per `contorno.vignette`.
5. **Controlli.** `python3 scripts/controlla.py contorno/<file>.svg` (elenco in `references/03_controlli.md`). Poi anteprima a vista nel browser, a 760 px e a 360 px di larghezza: testo leggibile, fumetti che non coprono i personaggi, coda del fumetto rivolta a chi parla.
6. **Revisione umana.** La vignetta si mostra all'utente con la frase della lezione da cui nasce. Solo dopo la sua approvazione si compila il campo `revisione` (data e responsabile) della voce.
7. **Inserimento nel corso.** La voce si aggiunge a `contorno.vignette` nelle due copie della scheda del corso (§ 6.4 della skill dei corsi), il file va in `contorno/` e nel MANIFEST; sul pacchetto si esegue `cpc_postura.py verifica <pacchetto>`.

## 3. Regole fisse

- **Personaggi propri.** Si usano solo i personaggi del catalogo della skill, disegnati in SVG per i corsi. Nessuna persona reale o riconoscibile, nessun personaggio protetto, logo o marchio, nessun richiamo allo stile di artisti o studi riconoscibili.
- **Contesto italiano.** Oggetti, scritte e situazioni sono quelli di un ufficio italiano; per i corsi della pubblica amministrazione esempi solo con pseudonimi (Ufficio Alfa, dipendente Beta).
- **Testo vivo.** Il testo dei fumetti è testo SVG, leggibile dagli screen reader e traducibile; la descrizione (`desc`) riporta per intero il dialogo e diventa il testo alternativo della voce.
- **Accessibilità.** Corpo del testo almeno 16 px nei fumetti e 14 px nelle etichette; contrasto del testo almeno 4,5:1; animazione solo con `prefers-reduced-motion: no-preference`; nessuna informazione affidata al solo colore.
- **Licenza.** La vignetta prodotta con questa skill ha licenza «propria» e credito «Vignetta originale del corso, personaggi propri». Se si inserisce un elemento di terzi (per esempio un personaggio CC0), il credito e la licenza lo dicono e la fonte va nel registro delle fonti del corso. Se si parte da un'immagine generata con IA, valgono la voce «generata con IA» e tutte le condizioni del § 4.2 della skill dei corsi.
- **Peso.** Al massimo 60 KB per vignetta; nessuna immagine raster incorporata, nessuna risorsa esterna, nessuno script.
- **Caratteri.** Atkinson Hyperlegible per i fumetti e JetBrains Mono per le etichette, entrambi con licenza SIL Open Font License 1.1, con ripiego sui caratteri di sistema: la vignetta non scarica caratteri da servizi esterni.

## 4. Consegna

Messaggio breve: file prodotti con byte, esito di `controlla.py`, frase della lezione da cui nasce ogni vignetta, posizione minima proposta, voce `contorno.vignette` e ciò che resta da approvare. Niente toni trionfali.

## Identità della copia installata

Alla domanda «che versione sei?», «qual è la tua versione?» o «sei aggiornata?» **apri `references/03_controlli.md` e riporta la riga che inizia con `IDENTITÀ:`**, per intero e alla lettera. Non dedurla, non ricostruirla, non citarla a memoria: il codice che contiene non è deducibile dal resto della skill, e riportarlo è la prova che il file è stato letto. Se non riesci ad aprire il file, dillo invece di rispondere.
