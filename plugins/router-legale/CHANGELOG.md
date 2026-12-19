# CHANGELOG — router-legale

## 1.3.0 — 2026-12-19

- **Nuova destinazione `scarica-norma`** (skill integrata nel catalogo il 19 dicembre 2026, materia 02): riga della tabella per il testo di una norma a una data passata, l'atto intero in locale e il controllo dei testi salvati; tie-break «Verifica ambigua» esteso alle date passate; esempio 6; `scarica-norma` fra le destinazioni e le compagne del frontmatter.
- Descrizione: aggiunta `scarica-norma`; tolto il trigger inglese «Italian legal research» per restare sotto 1.024 caratteri.
- Nessun'altra modifica alla tabella, alle trappole o alle errata.

## 1.2.0 — 2026-12-07

- **Destinazioni riallineate (B1).** Merito, pareri, contratti e istanze di accesso civico vanno ad `avvocato-italia`; `legal-italiano` solo se chiesta espressamente (versione storica).
- **Comandi del plugin (B2).** Aggiunte le righe per `:mappa-legale` e `:percorso-legale`, `:legale-obiettivo` e `:legale-loop`, `:cronologia-legale`, `:ricerca-web`; `:configurazione`, deprecato, sostituito da `:start` o `:doctor`. Elenco ricavato dalle skill del plugin bettercallclaude-italia esposte nella sessione del 7 dicembre 2026.
- **Rapporto con `bettercallclaude-italia:legale` (B3).** Nuovo paragrafo nella sezione 1: se l'utente parte dall'ingresso del plugin il router non interviene; il router sceglie fra le skill del catalogo e il plugin. Ridurlo alle sole skill del catalogo resta una decisione del titolare.
- **Skill nuove del catalogo.** Righe per `ricerca-giustizia-amministrativa`, `camera-di-consiglio-amministrativa`, `panucci-ricerca-sentenze`; testo delle norme da `lexitalia-2`, con `italia-corpus-fonti` come riserva.
- **Documenti come dati (SEC1)** nella sezione 4.
- **Errata dei plugin terzi.** Marcate da riverificare sulla versione installata; tasso legale 2027 non ancora pubblicato al 7 dicembre 2026 [DA VERIFICARE].
- Autore: Gaetano Giarrusso (mandato dell'11 giugno 2026). Riga di identità in questo file (sotto).

---

IDENTITÀ: router-legale v1.3.0 — codice ACADE1 — gate 2026-12-19
