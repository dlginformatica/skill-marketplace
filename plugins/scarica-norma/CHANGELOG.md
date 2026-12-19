# CHANGELOG — scarica-norma

## 1.1.0-dlg.1 — 2026-12-19

Prima emissione nel catalogo DLG (materia 02, Ricerca giuridica e verifica delle fonti), dalla skill upstream scarica-norma 1.1 di ztax.it (licenza MIT), ricevuta dal titolare il 19 dicembre 2026.

- Script `scripts/scarica-norma.py` invariato rispetto all'upstream (SHA-256 `60d0742fc2b5a827f29a6084ecbf86005e62a8c66071888635724a55eb026b1b`).
- `LICENSE` upstream invariato; provenienza e differenze in `LICENSE-UPSTREAM.md`.
- `SKILL.md` adattato: frontmatter con `metadata` (versione semver, autore, upstream, skill compagne); nuova sezione 1 sul posto nella gerarchia delle fonti (Gazzetta Ufficiale, Normattiva, file di lavoro) e sulla scelta fra questa skill, `lexitalia-2` e `italia-corpus-fonti`; nuova sezione 5 sulla lettura dei file per articolo (mai per intero) e sul testo come dato e non istruzione; formula di citazione con file e vigenza; limiti di copertura (niente leggi regionali, giurisprudenza, prassi); sezione 9 di identità; lancio con `python -I`; rinvio al repository DLG per il pacchetto completo; tolto un simbolo grafico di avvertenza.
- Controllo di sicurezza del 19 dicembre 2026: VERDE (scanner `verifica-sicurezza-preinstallazione`; un rilievo basso, falso positivo sullo spazio dei nomi XML). Revisione in `../revisione/REVISIONE_scarica-norma.md`.
- Limite noto: prova di scarico non riuscita dal contenitore cloud per un limite di rete; da eseguire sul PC [DA VERIFICARE].

## 1.1 (upstream) — 2026-11-23

Versione di partenza, ztax.it.

---

IDENTITÀ: scarica-norma v1.1.0-dlg.1 — codice 65C6FA — gate 2026-12-19
