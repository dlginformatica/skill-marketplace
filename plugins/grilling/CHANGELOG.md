# CHANGELOG — grilling

## 5.5.0 — 2026-12-07

Release di manutenzione che applica la revisione del 7 dicembre 2026 (B1–B3, SEC1, punto 4.4).

- **Nome (B1).** Nessuna ridenominazione: la collisione con la skill `grilling` di mattpocock/skills si verifica solo se quel plugin viene installato, e al 2026-12-07 non lo è. Se lo si installa, la skill va rinominata (proposta: `interrogatorio-rischio`) per evitare che due skill omonime competano.
- **Metodo dall'upstream (B2).** Separazione netta tra fatti (li accerta l'agente) e decisioni (le prende l'utente); domande formulate in modo che «sì» accetti la raccomandazione.
- **Licenza (B3).** Dichiarata nel frontmatter.
- **Modalità asincrona (4.4).** Questionario unico per l'utente assente, con avanzamento solo sulle parti reversibili e assunzioni dichiarate nel ledger.
- **Riservatezza (SEC1).** Ledger e sintesi restano nel progetto, con minimizzazione.

## 5.4.0 — 2026-08-11

- **Dichiarazione di caricamento (N3, release v.11.0)**. Ogni passo che rinvia a un file di questa skill apre il proprio output con `[caricato: <percorso>]`. Nasce dalla prova M1: un fallimento di caricamento era **silenzioso** — la skill si attivava, sembrava funzionare e lavorava su una ricostruzione a memoria. Con la dichiarazione il difetto diventa **visibile all'utente durante il lavoro reale**, che e' l'unico posto dove la produzione si osserva davvero. Costo: nessun byte sulla description.

## 5.3.2 — 2026-08-11

- **Riga di identità (M5, release v.10.0)**. Aggiunta una riga `IDENTITÀ:` con versione e un codice non deducibile dentro un file del pacchetto, e in `SKILL.md` l'istruzione di aprirlo e riportarla alla lettera quando si chiede la versione della skill. Rende **osservabile** la versione effettivamente installata, che prima si poteva solo dedurre dalla description; ed è la stessa tecnica che nella prova M1 ha risolto il caso di un file citato ma mai aperto: si chiede un artefatto producibile solo leggendo. Costo: nessun byte sulla description, quindi nessun costo fisso per sessione.

## 5.3.1 — 2026-08-11

- **Cancello di aderenza — prova di apertura**: la prova di caricamento M1 (release v.10.0) ha misurato una prova su due in cui `checklist.yaml` **non è stato aperto** benché la risposta ne citasse il percorso. L'imperativo «aprilo prima di eseguire il cancello», da solo, non basta. L'esito sintetico del cancello si apre ora con una riga che riporta il campo `version` di `checklist.yaml`: un numero che non si può scrivere senza aver letto il file. Se manca, il cancello non è stato eseguito.

Registro versioni della skill. Creato nel Ciclo B del 2026-08-06: in precedenza la skill non
aveva changelog interno (la storia delle versioni fino alla 5.2.1 vive nel registro di progetto).

## 5.3.0 — 2026-08-06 (Ciclo B — dieta token)

- `SKILL.md`: description 852 → 417 byte. Tenuti i trigger che funzionano («grigliami»,
  «interrogami», «mettimi alla prova», «stress-test del piano», «grill me») e la portata
  multi-deliverable; tolta la descrizione del metodo (rubrica, accoppiamento, anteprima-scheletro),
  che non serve al motore di attivazione. Aggiunte le esclusioni: quiz e interrogazioni di studio
  → `learn`; registrazione dell'esito di uno schema già provato, a verbo passato →
  `beccaria-prova-schema`.
- `SKILL.md`: corpo 18.310 → 15213 byte.
  - Cancello di aderenza: le 15 voci erano scritte per esteso qui e in `checklist.yaml`, che lo
    stesso file dichiara «fonte di verità». Nel corpo restano id + titolo (una riga) e l'obbligo di
    aprire il YAML prima di eseguire il cancello; regola, evidenza, evasioni e applicabilità
    stanno solo nel YAML.
  - Brief del sub-agente verificatore spostato in `checklist.yaml`, campo `verifier_brief`: il
    corpo lo richiama e prescrive di copiarlo alla lettera.
  - §9 «Cosa non fare» ridotta: era la ri-enunciazione delle regole già date e delle `evasions`
    già censite nel YAML; restano il rinvio e le tre tentazioni più frequenti.
  - §0.c e §0.d compresse (elenco al posto della tabella, prosa asciugata) senza togliere regole:
    rubrica pesata, soglie, punteggio provvisorio, ri-valutazione, tetto minimo per rischio,
    conferma reale, modalità esperto e le tre domande di setup con esempi sono tutte conservate.
- `checklist.yaml`: version 1 → 2, `source_skill` allineato a 5.3, aggiunto `verifier_brief`.
- Nessuna regola di metodo rimossa o modificata nel merito.
