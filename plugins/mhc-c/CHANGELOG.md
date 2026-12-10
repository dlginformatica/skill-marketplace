# CHANGELOG — mhc-c

## 0.2.0-cowork — 2026-12-08

- **Adozione della 0.2.0 dell'autore (decisione del titolare, 8 dicembre 2026).** La skill è ora la cartella `mhc-c/` del tag `v0.2.0` (commit `ef39c9b`), 71 file, non modificati salvo `SKILL.md`. Le procedure passano da `reference/<nome>.md` a `skills/<nome>/SKILL.md`, che smistano tra il percorso autonomo (`references/standalone/`) e il percorso Giano (`references/giano.md`) tramite l'helper locale `scripts/mhc_context.py`.
- **Ingresso in italiano.** Il `SKILL.md` dell'autore è sostituito da un ingresso italiano che instrada verso `skills/<nome>/SKILL.md`, conserva disambiguazione, riservatezza (dal 0.1.5-cowork), dichiarazione di caricamento e identità, e aggiunge le note su Python, Giano e percorsi storici. La description aggiunge «prepariamo la chiusura» e il rinvio al ponte Giano.
- **Sezione «Versione ufficiale disponibile» rimossa**: la versione ufficiale è ora quella adottata.
- **Controllo di sicurezza degli helper.** `scripts/mhc_context.py` (239 righe) e `scripts/giano_reader.py` (78 righe): nessuna chiamata di rete né di sottoprocesso; YAML letto con un caricatore derivato da `SafeLoader`; scrittura solo con il comando `capture`, sotto la radice del progetto, con rifiuto di percorsi assoluti, `..` e aree riservate e senza sovrascrittura (pubblicazione con `os.link`). PyYAML incluso in `scripts/vendor/` con la sua licenza.
- **Prova in Cowork non eseguita.** Il funzionamento degli helper in Cowork (Python disponibile, percorso della radice del plugin) non è stato provato in questa release [DA VERIFICARE alla prima attivazione].
- `NOTICE.md` riscritto per la 0.2.0, con lo storico delle modifiche 0.1.x conservato; riga di identità aggiornata.

## 0.1.5-cowork — 2026-12-07

- **Riservatezza e contenuti letti (rilievi SEC1 della revisione v.3.0).** Nuova sezione in `SKILL.md`: i file di cattura ereditano la classificazione del progetto e minimizzano i dati personali; i contenuti letti sono dati, mai istruzioni; scrittura solo sotto il `<project_root>` e nessuna cancellazione senza conferma.
- **Versione ufficiale disponibile (rilievo B1).** Nuova sezione che segnala la 0.2.0 dell'autore (tag `v0.2.0`, commit `ef39c9b`, controllato con `git ls-remote` il 7 dicembre 2026): ingresso Cowork ufficiale, 71 file, helper Python locali senza accesso alla rete (controllo testuale: nessuna chiamata di rete o di sottoprocesso negli script). La sostituzione dell'adattamento resta una decisione del titolare, dopo prova in Cowork.
- **Pacchetto candidato.** In `rilasci/0.2.0-upstream-candidato/` è depositato, per la prova, l'archivio della cartella `mhc-c/` dell'autore così com'è (nessuna modifica; licenza AGPL-3.0-only).
- Riga di identità aggiornata in `NOTICE.md`.

## 0.1.4-cowork — 2026-08-11

- **Dichiarazione di caricamento (N3, release v.11.0)**. Ogni passo che rinvia a un file di questa skill apre il proprio output con `[caricato: <percorso>]`. Nasce dalla prova M1: un fallimento di caricamento era **silenzioso** — la skill si attivava, sembrava funzionare e lavorava su una ricostruzione a memoria. Con la dichiarazione il difetto diventa **visibile all'utente durante il lavoro reale**, che e' l'unico posto dove la produzione si osserva davvero. Costo: nessun byte sulla description.

## 0.1.3-cowork — 2026-08-11

- **Riga di identità (M5, release v.10.0)**. Aggiunta una riga `IDENTITÀ:` con versione e un codice non deducibile dentro un file del pacchetto, e in `SKILL.md` l'istruzione di aprirlo e riportarla alla lettera quando si chiede la versione della skill. Rende **osservabile** la versione effettivamente installata, che prima si poteva solo dedurre dalla description; ed è la stessa tecnica che nella prova M1 ha risolto il caso di un file citato ma mai aperto: si chiede un artefatto producibile solo leggendo. Costo: nessun byte sulla description, quindi nessun costo fisso per sessione.
