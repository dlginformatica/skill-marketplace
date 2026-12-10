# vignette-corsi — Personaggi ed espressioni

> Riferimento della skill `vignette-corsi`. Si apre al passo 3 della procedura di `SKILL.md`.

Tutti i personaggi sono disegnati in SVG da `scripts/vignetta.py` per i corsi: figure stilizzate senza tratti riconoscibili, oggetti con occhi e bocca. Non derivano da personaggi di terzi.

| Tipo | Aspetto | Etichetta | Uso tipico |
|---|---|---|---|
| `studente` | figura stilizzata con capelli | — | chi impara, chi chiede |
| `collega` | figura con capelli e occhiali | — | un pari, chi ha un dubbio pratico |
| `docente` | figura con occhiali e cravatta | — | chi spiega la regola |
| `cartella` | cartella gialla sorridente, galleggia piano | facoltativa (predefinita `SKILL.md`) | file, skill, documenti |
| `robot` | robot generico con antenna | facoltativa (per esempio `IA`) | il modello, l'assistente |
| `schermo` | monitor con volto | facoltativa | programma, interfaccia, plugin |
| `server` | armadio con cassetti e spie | facoltativa | servizio, posta, archivio |

Espressioni (`espressione`): `neutro`, `felice`, `dubbio` (con «?»), `sorpreso` (con «!»), `pensoso` (con nuvoletta). Il `server` ha solo il segno grafico, non la bocca.

Posizione: `x` è la distanza in pixel dal bordo sinistro del riquadro; se manca, i personaggi si distribuiscono a intervalli uguali. I fumetti indicano chi parla con `di`, l'indice del personaggio nel riquadro, da 0.

## Palette

Predefinita, verificata per il contrasto (testo `tratto` su `carta` e su `sfondo` almeno 4,5:1; bianco su `accento` almeno 4,5:1):

| Chiave | Colore | Uso |
|---|---|---|
| `sfondo` | `#fff6e9` | fondo del riquadro |
| `tratto` | `#18233a` | contorni e testo |
| `carta` | `#ffffff` | fumetti, volti, schermi |
| `accento` | `#c2352b` | etichette, segni «?» e «!» |
| `secondario` | `#13305e` | capelli, corpo del robot, server |
| `mascotte` | `#ffc145` | cartella |
| `pavimento` | `#e2e7f1` | linea del pavimento |

Per allineare la vignetta a un corso si passano in `palette` i colori del tema del corso; lo script rifiuta le combinazioni sotto le soglie di contrasto. Colori vivaci come corallo o turchese vanno solo su superfici grandi, mai su testo o tratti sottili.

## Personaggi di terzi

Personaggi CC0 (per esempio Open Peeps di Pablo Stanley o i personaggi CC0 di comicgen di Gramener) si possono usare solo dopo aver letto la licenza alla fonte alla data d'uso, registrandoli nel registro delle fonti del corso e nel credito della voce. Restano esclusi i personaggi che ritraggono persone reali e quelli con licenza diversa da CC0 o CC BY senza l'attribuzione richiesta.
