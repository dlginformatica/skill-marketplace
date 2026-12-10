# Font Fallback Table

When the source font is not available for embedding, `typography_control.py` walks this
table to pick a substitute whose metrics (x-height, cap-height, advance widths) are
closest to the original. Every substitution is logged in `conversion.log`.

## Serif body fonts

| Source font          | First-choice substitute | Second-choice substitute | Notes |
|----------------------|-------------------------|--------------------------|-------|
| Times New Roman      | Source Serif 4          | Liberation Serif         | Close x-height, slight colour difference |
| Garamond             | EB Garamond             | Cormorant Garamond       | Old-style figures preserved |
| Minion               | Source Serif 4          | Libre Caslon Text        | |
| Caslon               | Libre Caslon Text       | EB Garamond              | |
| Bembo                | Cardo                   | EB Garamond              | |
| Sabon                | Source Serif 4          | Cardo                    | |
| Palatino             | TeX Gyre Pagella        | URW Palladio             | |
| Baskerville          | Libre Baskerville       | TeX Gyre Bonum           | |
| Georgia              | Source Serif 4          | Noto Serif               | Screen-first, keep the wide set width |

## Sans-serif fonts

| Source font          | First-choice substitute | Second-choice substitute | Notes |
|----------------------|-------------------------|--------------------------|-------|
| Helvetica            | TeX Gyre Heros          | Liberation Sans          | |
| Arial                | Liberation Sans         | Nimbus Sans              | |
| Univers              | URW Classico Sans       | TeX Gyre Heros           | |
| Frutiger             | Source Sans 3           | Open Sans                | |
| Myriad               | Source Sans 3           | Open Sans                | |
| Futura               | Jost                    | Nunito                   | Geometric match |
| Gill Sans            | Cabin                   | Quicksand                | Humanist geometric |
| Verdana              | DejaVu Sans             | Open Sans                | Very wide, keep the width |

## Monospaced fonts

| Source font          | First-choice substitute | Second-choice substitute |
|----------------------|-------------------------|--------------------------|
| Courier              | Liberation Mono         | Cousine                  |
| Consolas             | JetBrains Mono          | Cascadia Code            |
| Menlo                | JetBrains Mono          | Source Code Pro          |

## Display and decorative

Display fonts are not substituted automatically. If the source uses a display font that
cannot be embedded, `quality_inspector.py` flags criterion B1 and asks the user whether
to rasterise the affected lines as a vector path (preserves look, loses selectability)
or accept a substitute. Default: rasterise headings only, substitute body.

## Unavailable fonts → action

Never silently substitute body text. Always log the substitution, and if the
substitute's x-height differs by more than 5%, re-run `typography_control.py` to
adjust the body point size so the optical impression matches.
