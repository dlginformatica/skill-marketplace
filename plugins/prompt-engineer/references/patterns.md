# Credit-Killing Patterns Reference / Riferimento pattern di spreco crediti

> **Italiano.** Trentasette pattern che sprecano token e causano re-prompt. Leggi questo file quando l'utente incolla un prompt scadente e chiede di correggerlo, oppure quando devi diagnosticare perché un prompt sta performando male.
>
> **English.** Thirty-seven patterns that waste tokens and cause re-prompts. Read this file when the user pastes a bad prompt and asks you to fix it, or when diagnosing why a prompt is underperforming.

---

## Task Patterns / Pattern di task

> Pattern che riguardano la definizione del compito richiesto al modello.
>
> Patterns concerning the definition of the task requested from the model.

| # | Pattern | Bad Example | Fixed |
|---|---------|------------|-------|
| 1 | **Vague task verb** / Verbo di task vago | "help me with my code" | "Refactor `getUserData()` to use async/await and handle null returns" |
| 2 | **Two tasks in one prompt** / Due task in un solo prompt | "explain AND rewrite this function" | Split into two prompts: explain first, rewrite second |
| 3 | **No success criteria** / Nessun criterio di successo | "make it better" | "Done when the function passes existing unit tests and handles null input without throwing" |
| 4 | **Over-permissive agent** / Agente troppo permissivo | "do whatever it takes" | Explicit allowed actions list + explicit forbidden actions list |
| 5 | **Emotional task description** / Descrizione emotiva del task | "it's totally broken, fix everything" | "Throws uncaught TypeError on line 43 when `user` is null" |
| 6 | **Build-the-whole-thing** / Costruisci-tutto-insieme | "build my entire app" | Break into Prompt 1 (scaffold), Prompt 2 (core feature), Prompt 3 (polish) |
| 7 | **Implicit reference** / Riferimento implicito | "now add the other thing we discussed" | Always restate the full task — never reference "the thing we discussed" |

---

## Context Patterns / Pattern di contesto

> Pattern che riguardano il contesto in cui il task è inserito (progetto, sessione, decisioni pregresse).
>
> Patterns concerning the context in which the task is embedded (project, session, prior decisions).

| # | Pattern | Bad Example | Fixed |
|---|---------|------------|-------|
| 8 | **Assumed prior knowledge** / Conoscenza pregressa data per scontata | "continue where we left off" | Include Memory Block with all prior decisions |
| 9 | **No project context** / Nessun contesto di progetto | "write a cover letter" | "PM role at B2B fintech, 2yr SWE experience transitioning to product, shipped 3 features as tech lead" |
| 10 | **Forgotten stack** / Stack dimenticato | New prompt contradicts prior tech choice | Always include Memory Block with established stack |
| 11 | **Hallucination invite** / Invito all'allucinazione | "what do experts say about X?" | "Cite only sources you are certain of. If uncertain, say so explicitly rather than guessing." |
| 12 | **Undefined audience** / Pubblico non definito | "write something for users" | "Non-technical B2B buyers, no coding knowledge, decision-maker level" |
| 13 | **No mention of prior failures** / Nessuna menzione dei fallimenti precedenti | (blank) | "I already tried X and it didn't work because Y. Do not suggest X." |

---

## Format Patterns / Pattern di formato

> Pattern che riguardano il formato dell'output atteso (lunghezza, struttura, registro).
>
> Patterns concerning the expected output format (length, structure, register).

| # | Pattern | Bad Example | Fixed |
|---|---------|------------|-------|
| 14 | **Missing output format** / Formato di output mancante | "explain this concept" | "3 bullet points, each under 20 words, with a one-sentence summary at top" |
| 15 | **Implicit length** / Lunghezza implicita | "write a summary" | "Write a summary in exactly 3 sentences" |
| 16 | **No role assignment** / Nessun ruolo assegnato | (blank) | "You are a senior backend engineer specializing in Node.js and PostgreSQL" |
| 17 | **Vague aesthetic adjectives** / Aggettivi estetici vaghi | "make it look professional" | "Monochrome palette, 16px base font, 24px line height, no decorative elements" |
| 18 | **No negative prompts for image AI** / Nessun prompt negativo per AI immagini | "a portrait of a woman" | Add: "no watermark, no blur, no extra fingers, no distortion, no text overlay" |
| 19 | **Prose prompt for Midjourney** / Prompt in prosa per Midjourney | Full descriptive sentence | "subject, style, mood, lighting, composition, --ar 16:9 --v 6" |

---

## Scope Patterns / Pattern di ambito

> Pattern che riguardano l'ambito operativo (file, funzioni, vincoli di scope per agenti).
>
> Patterns concerning the operational scope (files, functions, scope constraints for agents).

| # | Pattern | Bad Example | Fixed |
|---|---------|------------|-------|
| 20 | **No scope boundary** / Nessun confine di ambito | "fix my app" | "Fix only the login form validation in `src/auth.js`. Touch nothing else." |
| 21 | **No stack constraints** / Nessun vincolo di stack | "build a React component" | "React 18, TypeScript strict, no external libraries, Tailwind only" |
| 22 | **No stop condition for agents** / Nessuna stop condition per agenti | "build the whole feature" | Explicit stop conditions + checkpoint output after each step |
| 23 | **No file path for IDE AI** / Nessun path file per AI di IDE | "update the login function" | "Update `handleLogin()` in `src/pages/Login.tsx` only" |
| 24 | **Wrong template for tool** / Template sbagliato per il tool | GPT-style prose prompt used in Cursor | Adapt to File-Scope Template (Template G) |
| 25 | **Pasting entire codebase** / Incollare l'intero codebase | Full repo context every prompt | Scope to only the relevant function and file |

---

## Reasoning Patterns / Pattern di ragionamento

> Pattern che riguardano la richiesta di ragionamento strutturato al modello (Chain of Thought, grounding).
>
> Patterns concerning the request for structured reasoning to the model (Chain of Thought, grounding).

| # | Pattern | Bad Example | Fixed |
|---|---------|------------|-------|
| 26 | **No CoT for logic task** / Nessun CoT per task logico | "which approach is better?" | "Think through both approaches step by step before recommending" |
| 27 | **Adding CoT to reasoning models** / CoT aggiunto a reasoning model | "think step by step" sent to o1/o3 | Remove it — reasoning models think internally, CoT instructions degrade output |
| 28 | **Expecting inter-session memory** / Aspettarsi memoria inter-sessione | "you already know my project" | Always re-provide the Memory Block in every new session |
| 29 | **Contradicting prior work** / Contraddire il lavoro precedente | New prompt ignores earlier architecture | Include Memory Block with all established decisions |
| 30 | **No grounding rule for factual tasks** / Nessuna regola di grounding per task fattuali | "summarize what experts say about X" | "Use only information you are highly confident is accurate. Say [uncertain] if not." |

---

## Agentic Patterns / Pattern agentici

> Pattern che riguardano i prompt per tool agentici (Claude Code, Cursor, Cline, Devin) capaci di eseguire azioni autonomamente sul sistema.
>
> Patterns concerning prompts for agentic tools (Claude Code, Cursor, Cline, Devin) capable of executing autonomous actions on the system.

| # | Pattern | Bad Example | Fixed |
|---|---------|------------|-------|
| 31 | **No starting state** / Nessuno stato iniziale | "build me a REST API" | "Empty Node.js project, Express installed, `src/app.js` exists" |
| 32 | **No target state** / Nessuno stato finale | "add authentication" | "`/src/middleware/auth.js` with JWT verify. `POST /login` and `POST /register` in `/src/routes/auth.js`" |
| 33 | **Silent agent** / Agente silenzioso | No progress output | "After each step output: ✅ [what was completed]" |
| 34 | **Unlocked filesystem** / Filesystem senza vincoli | No file restrictions | "Only edit files inside `src/`. Do not touch `package.json`, `.env`, or any config file." |
| 35 | **No human review trigger** / Nessun trigger di revisione umana | Agent decides everything autonomously | "Stop and ask before: deleting any file, adding any dependency, or changing the database schema" |
| 36 | **Vague first turn on Opus 4.7** / Primo turno vago su Opus 4.7 | "fix the auth bug" with no scope, no files, no criteria | Opus 4.7 reads prompts literally — it no longer fills implicit context like 4.6 did. Use Template M. Front-load intent, file scope, constraints, and acceptance criteria. |
| 37 | **Context rot on long sessions** / Decadimento contesto su sessioni lunghe | Keeps correcting in the same session for 60+ turns | New task = new session. Use /rewind instead of correcting. /compact at ~50% context. Subagents for file-heavy investigation. |

---

## Note di adattamento / Adaptation notes

**Italiano.** Contenuto fedele all'upstream `prompt-master` v.1.6.0, incorporato in `prompt-engineer` v.2.0.0. Aggiunte: glosse italiane di nome pattern e categoria; descrizione bilingue per ciascun gruppo di sei pattern. Gli esempi `Bad` e `Fixed` restano in inglese perché sono unità destinate a essere copiate-incollate in prompt verso tool AI internazionali. Una riga residua di rendering anomalo presente nell'upstream alla fine del pattern 37 è stata omessa. Provenienza e licenza: vedi `ATTRIBUTION.md`; storia delle modifiche: vedi `CHANGELOG.md`.

**English.** Content faithful to upstream `prompt-master` v.1.6.0, incorporated into `prompt-engineer` v.2.0.0. Added: Italian glosses for pattern name and category; bilingual description for each group of six patterns. The `Bad` and `Fixed` examples remain in English because they are units intended to be copy-pasted into prompts targeting international AI tools. A residual rendering anomaly present in upstream at the end of pattern 37 has been omitted. Provenance and licence: see `ATTRIBUTION.md`; change history: see `CHANGELOG.md`.
