# vignette-corsi — Controlli

> Riferimento della skill `vignette-corsi`. Si apre ai passi 4–6 della procedura di `SKILL.md`.

## Controlli di `scripts/vignetta.py` (prima di scrivere il file)

- contrasto `tratto`/`carta` e `tratto`/`sfondo` almeno 4,5:1; bianco su `accento` almeno 4,5:1;
- titolo e descrizione presenti;
- da 1 a 4 riquadri, al massimo 3 personaggi e 2 fumetti per riquadro, al massimo 25 parole per fumetto;
- personaggi ed espressioni del catalogo; il fumetto indica un personaggio esistente;
- avviso se i fumetti rischiano di coprire chi parla.

## Controlli di `scripts/controlla.py` (sul file SVG)

| Controllo | Esito se manca |
|---|---|
| radice `<svg>` con `viewBox` e `role="img"` | errore |
| `<title>` e `<desc>` di almeno 40 caratteri | errore |
| nessun `<image>`, `<script>`, `<foreignObject>`, `<iframe>` | errore |
| nessun riferimento esterno (`href` non interno, `@import`, `url()` remoto), nessun attributo di evento | errore |
| corpo del testo almeno 14 | errore |
| animazione solo con `prefers-reduced-motion` | errore |
| peso entro `--max-kb` (predefinito 60) | errore |
| testo senza `font-size` esplicito, più di 70 parole, BOM | avviso |

Il codice d'uscita è 1 se c'è almeno un errore.

## Controlli a vista (revisione umana)

1. Anteprima nel browser a 760 px e a 360 px di larghezza.
2. Il dialogo dice ciò che dice la lezione, con le stesse parole chiave.
3. Nessun dettaglio riservato, nessuna persona o marchio riconoscibile.
4. La descrizione riporta il dialogo per intero e basta da sola a capire la scena.
5. Approvazione dell'utente, poi compilazione di `revisione` con data e responsabile.

## Limiti noti

- La larghezza dei fumetti è stimata dal numero di caratteri (0,56 del corpo per carattere): con parole molto lunghe o tutte maiuscole il testo può avvicinarsi al bordo, e lo si vede solo nell'anteprima.
- Lo script non sposta i personaggi per far posto ai fumetti: se avvisa di una possibile sovrapposizione, si accorcia il testo o si cambia `x`.
- Il contrasto si controlla sulla palette, non su ogni elemento disegnato.

---

IDENTITÀ: vignette-corsi v1.0.0 — codice 22498B — gate 2026-12-10
