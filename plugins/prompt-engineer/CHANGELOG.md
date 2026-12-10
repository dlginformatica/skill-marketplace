# Changelog — prompt-engineer

Formato: voci in ordine cronologico inverso. Le versioni seguono `metadata.version` nello `SKILL.md`.

## 2.1.0 — 2026-12-07

- **Mandato dell'11 giugno 2026.** `metadata.author` e `ATTRIBUTION.md` riportano il solo nome del creatore, senza denominazione societaria né indirizzo di posta.
- **Allineamento all'upstream (B1).** Confronto fra prompt-master 1.6.0 (`19e700d`) e 1.8.2 (`49b3a72`, ultimo commit del ramo principale al 7 dicembre 2026, letto con `git clone`): 4 file cambiati, 240 righe aggiunte e 123 tolte. Recepiti in `references/routing.md` le voci Claude (famiglia 5: Fable, Opus, Sonnet, Haiku; pensiero adattivo e controllo dell'effort), ChatGPT/OpenAI GPT, modelli di ragionamento OpenAI, Grok (nuova), Gemini, MiniMax, Claude Code e Codex (nuova): sei voci sostituite, due aggiunte, ciascuna marcata nel titolo «da prompt-master 1.8.2, al 2026-12, non riverificato sulla documentazione del fornitore» (B2). In `SKILL.md`: regola contro la richiesta di ragionamento nascosto e verifica di attualità del modello. Non recepiti in questa release: le modifiche a `templates.md` (Template M e N) e a `patterns.md` dell'upstream [da valutare alla prossima release].
- **Sovrapposizione (B4).** La description dichiara che la skill assorbe `prompt-master-cowork` e che, se sono attive entrambe, si usa questa.
- **Dati reali (SEC1).** Nuova regola nella sezione Sicurezza: esempi, prove ed eval con dati fittizi o pseudonimizzati.
- **Identità (B3).** Riga di identità della copia installata in questo file (sotto).

## 2.0.0 — 2026-08-06

**Fusione di `prompt-engineer` (skill account) e `prompt-master-cowork` (plugin) in una skill unica.**

Motivo: le due skill si contendevano gli stessi trigger («scrivi un prompt», «ottimizza questo prompt») con metodologie diverse, e l'attivazione era di fatto casuale. `prompt-engineer` valeva per il framework proprietario CARTESIO ma era una scheda minima da 3.218 byte; `prompt-master-cowork` aveva contenuto ricco ma mal impacchettato, con uno `SKILL.md` da 35.757 byte (~9.500 token a ogni attivazione) di cui circa 14 KB di tool routing per oltre 30 tool, mentre in un dato momento ne serve uno solo.

### Provenienza
- `prompt-master-cowork` v.1.0.0 — adattamento di `prompt-master` v.1.6.0 di Nidhin Joseph Nelson, licenza MIT. Attribuzione e testo di licenza conservati in `ATTRIBUTION.md`. Il plugin separato è dismesso: il contenuto vive qui.

### Aggiunto
- `references/routing.md` — nuovo. Accoglie l'intero tool routing prima inline nel corpo, indicizzato in 9 categorie (LLM generalisti, agenti di coding e IDE AI, ricerca e browser agent, immagine, 3D, video, voce, workflow, tool ignoto) più la sottosezione 1a con le meccaniche di prompting Claude. Nello `SKILL.md` resta solo una riga di indice che dice quale categoria leggere.
- Avvertenza di deperibilità in testa a `routing.md` e datazione «al 2026-08» su ogni affermazione modello-specifica, con istruzione esplicita di non estrapolare su modelli usciti dopo quella data.
- Sezione **Eval** nello `SKILL.md`: 3-5 casi di prova definiti *prima* di ottimizzare (1 normale, 1-2 limite, 1 avversariale), criterio di superamento binario, tabella di confronto v0/v1 e pass-rate. Il red teaming riusa la stessa tabella con le categorie di attacco e la metrica ASR.
- Sezione **Specificità Claude**: tag XML e distinzione system/user nel corpo; prefill, schema per tool use, extended thinking e letteralità di Claude 4.x in `routing.md` §1a.
- **Template N — Skill e agenti Cowork** in `templates.md`: corpo istruzionale di una skill o di un subagent, con il confine dichiarato verso `skill-creator`. Mancava in entrambe le skill di partenza.
- `ATTRIBUTION.md` e questo `CHANGELOG.md`.

### Modificato
- `SKILL.md` ridotto da 3.218 + 35.757 byte a **9.991 byte**, con la regola esplicita «carica UN SOLO reference alla volta».
- Le **9 dimensioni di intento** di prompt-master sono state assorbite nelle lettere di CARTESIO invece di convivere come tassonomia parallela: *Task*→A, *Output format*→S, *Constraints* e *Success criteria*→I, *Input* e *Context*→C, *Audience*→T, *Examples*→E; *Target tool* diventa il passo 1 della pipeline, che precede CARTESIO. La tabella CARTESIO porta ora una colonna di criticità che dice quando la lacuna giustifica una domanda.
- **Risolta la contraddizione sul chain-of-thought.** Il Template E vietava il CoT con extended thinking mentre la sezione «Safe Techniques» lo autorizzava genericamente per Claude. La regola unica è ora nel corpo e il criterio non è il fornitore del modello ma la configurazione di ragionamento attiva sul bersaglio: con ragionamento interno attivo (o3, o4-mini, DeepSeek-R1, Qwen3 thinking, Claude con extended/adaptive thinking) niente CoT esplicito e si governa solo la profondità in linguaggio naturale; senza ragionamento interno il CoT esplicito resta utile. Template E e `routing.md` rinviano a questa regola invece di ripeterla in forme divergenti.
- `description` riscritta in italiano (491 byte con le virgolette), con i trigger reali di entrambe le skill, i trigger negativi di prompt-master e l'esclusione esplicita verso `skill-creator`.
- Frontmatter conforme al validatore: `name: prompt-engineer` in forma slug, `license`, `metadata` con `version`, `updated`, `author`, `incorporates`, `attribution`.

### Rimosso
- Rinvio a un `REVIEW.md` mai distribuito, presente in `patterns.md` in entrambe le lingue.
- Duplicazioni fra corpo e reference: le indicazioni Claude su letteralità e sovra-ingegnerizzazione stanno solo in `routing.md`.
- Affermazioni modello-specifiche presentate come fatti atemporali: tutte datate o ricondotte alla regola di categoria.

## 1.x — precedente

Scheda `prompt-engineer` da 3.218 byte: metodo CARTESIO, audit di prompt, tecniche avanzate, red teaming, comandi rapidi. Nessun file di reference, nessuna sezione di sicurezza, nessun routing per tool.

---

IDENTITÀ: prompt-engineer v2.1.0 — codice 5896C9 — gate 2026-12-07
