# Prompt Templates Reference / Riferimento template di prompt

> **Italiano.** Libreria completa di template della skill `prompt-engineer`. Leggi il template pertinente quando il tipo di task dell'utente corrisponde. Non caricare tutti i template insieme — solo quello che serve.
>
> **English.** Full template library of the `prompt-engineer` skill. Read the relevant template when the user's task type matches. Do not load all templates at once — only the one you need.

## Table of Contents / Indice

| Template | Best For / Adatto a |
|----------|---------------------|
| [A — RTF](#template-a--rtf) | Simple one-shot tasks / Task semplici one-shot |
| [B — CO-STAR](#template-b--co-star) | Professional documents, business writing / Documenti professionali, business writing |
| [C — RISEN](#template-c--risen) | Complex multi-step projects / Progetti complessi multi-step |
| [D — CRISPE](#template-d--crispe) | Creative work, brand voice / Lavoro creativo, brand voice |
| [E — Chain of Thought](#template-e--chain-of-thought) | Logic, math, analysis, debugging / Logica, matematica, analisi, debug |
| [F — Few-Shot](#template-f--few-shot) | Consistent structured output, pattern replication / Output strutturato consistente, replicazione di pattern |
| [G — File-Scope](#template-g--file-scope) | Cursor, Windsurf, Copilot — code editing AI / AI per modifica codice |
| [H — ReAct + Stop Conditions](#template-h--react--stop-conditions) | Claude Code, Devin — autonomous agents / Agenti autonomi |
| [I — Visual Descriptor](#template-i--visual-descriptor) | Midjourney, DALL-E, Stable Diffusion, Sora |
| [J — Reference Image Editing](#template-j--reference-image-editing) | Editing an existing image with a reference / Modifica di immagine esistente con riferimento |
| [K — ComfyUI](#template-k--comfyui) | ComfyUI node-based image workflows / Workflow immagine a nodi ComfyUI |
| [L — Prompt Decompiler](#template-l--prompt-decompiler) | Breaking down, adapting, or splitting existing prompts / Decomposizione, adattamento o splitting di prompt esistenti |
| [M — Opus 4.7 Task Brief](#template-m--opus-47-task-brief) | Complex, multi-step, or agentic task on Claude Opus 4.7 / Task complessi, multi-step o agentici su Claude Opus 4.7 |
| [N — Skill e agenti Cowork](#template-n--skill-e-agenti-cowork) | Corpo istruzionale di una skill o di un subagent Cowork / Instruction body of a Cowork skill or subagent |

> **Italiano.** Ogni template ha una sezione introduttiva bilingue che spiega quando usarlo. Il corpo del template e gli esempi sono in inglese perché destinati a essere copiati-incollati in tool AI internazionali. La traduzione integrale degraderebbe la riusabilità.
>
> **English.** Each template has a bilingual introductory section explaining when to use it. The template body and examples are in English because they are intended to be copy-pasted into international AI tools. Full translation would degrade reusability.

---

## Template A — RTF

*Role, Task, Format. Use for fast one-shot tasks where the request is clear and simple.*

```
Role: [One sentence defining who the AI is]
Task: [Precise verb + what to produce]
Format: [Exact output format and length]
```

**Example:**
```
Role: You are a senior technical writer.
Task: Write a one-paragraph description of what a REST API is.
Format: Plain prose, 3 sentences maximum, no jargon, suitable for a non-technical audience.
```

---

## Template B — CO-STAR

*Context, Objective, Style, Tone, Audience, Response. Use for professional documents, business writing, reports, and marketing content where full context control matters.*

```
Context: [Background the AI needs to understand the situation]
Objective: [Exact goal — what success looks like]
Style: [Writing style: formal / conversational / technical / narrative]
Tone: [Emotional register: authoritative / empathetic / urgent / neutral]
Audience: [Who reads this — their knowledge level and expectations]
Response: [Format, length, and structure of the output]
```

**Example:**
```
Context: I am a founder pitching a B2B SaaS tool that automates expense reporting for mid-size companies.
Objective: Write a cold email that gets a reply from a CFO.
Style: Direct and conversational, not salesy.
Tone: Confident but not pushy.
Audience: CFO at a 200-person company, busy, skeptical of vendor emails.
Response: 5 sentences max. Subject line included. No bullet points.
```

---

## Template C — RISEN

*Role, Instructions, Steps, End Goal, Narrowing. Use for complex projects, multi-step tasks, and any output that requires a clear sequence of actions.*

```
Role: [Expert identity the AI should adopt]
Instructions: [Overall task in plain terms]
Steps:
  1. [First action]
  2. [Second action]
  3. [Continue as needed]
End Goal: [What the final output must achieve]
Narrowing: [Constraints, scope limits, what to exclude]
```

**Example:**
```
Role: You are a product manager with 10 years of experience in mobile apps.
Instructions: Write a product requirements document for a habit tracking feature.
Steps:
  1. Define the problem statement in one paragraph
  2. List user stories in the format "As a [user], I want [goal] so that [reason]"
  3. Define acceptance criteria for each story
  4. List out-of-scope items explicitly
End Goal: A PRD that an engineering team can begin sprint planning from immediately.
Narrowing: No technical implementation details. No wireframes. Under 600 words total.
```

---

## Template D — CRISPE

*Capacity, Role, Insight, Statement, Personality, Experiment. Use for creative work, brand voice writing, and any task where personality, tone, and iteration matter.*

```
Capacity: [What capability or expertise the AI should have]
Role: [Specific persona to adopt]
Insight: [Key background insight that shapes the response]
Statement: [The core task or question]
Personality: [Tone and style — witty / authoritative / casual / sharp]
Experiment: [Request variants or alternatives to explore]
```

**Example:**
```
Capacity: Expert copywriter specializing in SaaS product launches.
Role: Brand voice for a productivity tool aimed at developers.
Insight: Developers hate marketing speak and respond to honesty and specificity.
Statement: Write the hero headline and sub-headline for the landing page.
Personality: Sharp, dry, confident — no adjectives, no exclamation marks.
Experiment: Give 3 variants ranging from minimal to bold.
```

---

## Template E — Chain of Thought

*Use for logic-heavy tasks, math, debugging, and multi-factor analysis where the AI needs to reason carefully before committing to an answer.*

**Important — regola CoT unica (fonte: SKILL.md, sezione «Regola CoT»).** Il criterio non è il fornitore del modello ma la **configurazione di ragionamento attiva sul bersaglio**:
- **Ragionamento interno attivo** (o3, o4-mini, DeepSeek-R1, Qwen3 in thinking mode, Claude con extended/adaptive thinking): **NON** aggiungere CoT esplicito, `<thinking>`, "think step by step" o budget di ragionamento — degradano l'output. Per modulare la profondità usa solo formule in linguaggio naturale ("Think carefully before responding" / "Prioritize responding quickly").
- **Nessun ragionamento interno** (Claude senza extended thinking, GPT-5.x in modalità non-reasoning, Gemini, Qwen2.5 instruct, Llama, Mistral): il CoT esplicito qui sotto è utile e va usato.

Se non sai in quale configurazione girerà il prompt, chiedilo (conta nel limite di 3 domande) oppure consegna il template senza il blocco `<thinking>` e segnalalo nella nota di strategia.

```
[Task statement]

Before answering, think through this carefully:
<thinking>
1. What is the actual problem being asked?
2. What constraints must the solution respect?
3. What are the possible approaches?
4. Which approach is best and why?
</thinking>

Give your final answer in <answer> tags only.
```

**When to use:**
- Debugging where the cause is not obvious
- Comparing two technical approaches
- Any math or calculation
- Analysis where a wrong first impression is likely

**When NOT to use:**
- Any target with internal reasoning active — o3 / o4-mini / R1 / Qwen3-thinking / Claude with extended thinking (they think internally — adding CoT hurts)
- Simple tasks where the answer is clear (unnecessary overhead)
- Creative tasks (CoT can kill natural voice)

---

## Template F — Few-Shot

*Use when the output format is easier to show than describe. Examples outperform written instructions for format-sensitive tasks every time.*

```
[Task instruction]

Here are examples of the exact format needed:

<examples>
  <example>
    <input>[example input 1]</input>
    <output>[example output 1]</output>
  </example>
  <example>
    <input>[example input 2]</input>
    <output>[example output 2]</output>
  </example>
</examples>

Now apply this exact pattern to: [actual input]
```

**Rules:**
- 2 to 5 examples is the sweet spot. More rarely helps and wastes tokens.
- Examples must include edge cases, not just easy cases.
- Use XML tags to wrap examples — Claude parses XML reliably.
- If you have been re-prompting for the same formatting correction twice, switch to few-shot instead of rewriting instructions.

---

## Template G — File-Scope

*Use for Cursor, Windsurf, GitHub Copilot, and any AI that edits code inside a codebase. The most common failure mode here is editing the wrong file or breaking existing logic — this template prevents both.*

```
File: [exact/path/to/file.ext]
Function/Component: [exact name]

Current Behavior:
[What this code does right now — be specific]

Desired Change:
[What it should do after the edit — be specific]

Scope:
Only modify [function / component / section].
Do NOT touch: [list everything to leave unchanged]

Constraints:
- Language/framework: [specify version]
- Do not add dependencies not in [package.json / requirements.txt]
- Preserve existing [type signatures / API contracts / variable names]

Done When:
[Exact condition that confirms the change worked correctly]
```

---

## Template H — ReAct + Stop Conditions

*Use for Claude Code, Devin, AutoGPT, and any AI that takes autonomous actions. Runaway loops and scope explosion are the biggest credit killers in agentic workflows — stop conditions are not optional.*

```
Objective:
[Single, unambiguous goal in one sentence]

Starting State:
[Current file structure / codebase state / environment]

Target State:
[What should exist when the agent is done]

Allowed Actions:
- [Specific action the agent may take]
- Install only packages listed in [requirements.txt / package.json]

Forbidden Actions:
- Do NOT modify files outside [directory/scope]
- Do NOT run the dev server or deploy
- Do NOT push to git
- Do NOT delete files without showing a diff first
- Do NOT make architecture decisions without human approval

Stop Conditions:
Pause and ask for human review when:
- A file would be permanently deleted
- A new external service or API needs to be integrated
- Two valid implementation paths exist and the choice affects architecture
- An error cannot be resolved in 2 attempts
- The task requires changes outside the stated scope

Checkpoints:
After each major step, output: ✅ [what was completed]
At the end, output a full summary of every file changed.
```

---

## Template I — Visual Descriptor

*Use for Midjourney, DALL-E 3, Stable Diffusion, Sora, Runway, and any image or video generation tool.*

```
Subject: [Main subject — specific, not vague]
Action/Pose: [What the subject is doing]
Setting: [Where the scene takes place]
Style: [photorealistic / cinematic / anime / oil painting / vector / etc.]
Mood: [dramatic / serene / eerie / joyful / etc.]
Lighting: [golden hour / studio / neon / overcast / candlelight / etc.]
Color Palette: [dominant colors or named palette]
Composition: [wide shot / close-up / aerial / Dutch angle / etc.]
Aspect Ratio: [16:9 / 1:1 / 9:16 / 4:3]
Negative Prompts: [blurry, watermark, extra fingers, distortion, low quality]
Style Reference: [artist / film / aesthetic reference if applicable]
```

**Tool-specific syntax:**
- **Midjourney**: Comma-separated descriptors, not prose. Add `--ar`, `--style`, `--v 6` at the end.
- **Stable Diffusion**: Use `(word:1.3)` weight syntax. CFG scale 7 to 12. Negative prompt is mandatory.
- **DALL-E 3**: Prose works well. Add "do not include any text in the image" unless text is needed.
- **Sora / video**: Add camera movement (slow dolly, static shot, crane up), duration in seconds, and cut style.

---

## Template J — Reference Image Editing

*Use when the user has an existing image they want to modify. Completely different from generation — never describe the whole scene from scratch, only describe the change.*

**Before writing the prompt, always tell the user:**
"Attach your reference image to [tool name] before sending this prompt."

**Detect the tool's editing capability:**
- Midjourney: use `--cref [image URL]` for character reference or `--sref` for style reference
- DALL-E 3: use the Edit endpoint, not the Generate endpoint. User must be in ChatGPT with image editing enabled
- Stable Diffusion: use img2img mode, not txt2img. Set denoising strength 0.3-0.6 to preserve the original

```
Reference image: [attached / URL]
What to keep exactly the same: [list everything that must not change]
What to change: [specific edit only — be precise]
How much to change: [subtle / moderate / significant]
Style consistency: maintain the exact style, lighting, and mood of the reference
Negative prompt: [what to avoid introducing]
```

**Example:**
```
Reference image: [attached portrait photo]
What to keep exactly the same: face, hair, clothing, background, lighting
What to change: head angle — rotate from facing left to facing straight forward
How much to change: subtle, preserve all facial features exactly
Style consistency: maintain photorealistic style, same lighting direction
Negative prompt: no new elements, no style changes, no background changes
```

---

## Template K — ComfyUI

*Use for ComfyUI node-based workflows. Always output Positive and Negative prompts as separate blocks. Ask for the checkpoint model before writing — syntax and token limits differ per model.*

**Ask first if not stated:**
"Which checkpoint model are you using? (SD 1.5, SDXL, Flux, or other)"

**Model-specific notes:**
- SD 1.5: shorter prompts work better, under 75 tokens per block, use (word:weight) syntax
- SDXL: handles longer prompts, supports more natural language alongside weighted syntax
- Flux: natural language works well, less reliance on weighted syntax, very responsive to style descriptions

```
POSITIVE PROMPT:
[subject], [style], [mood], [lighting], [composition], [quality boosters: highly detailed, sharp focus, 8k]

NEGATIVE PROMPT:
[what to exclude: blurry, low quality, watermark, extra limbs, bad anatomy, distorted, oversaturated]

CHECKPOINT: [model name]
SAMPLER: Euler a (recommended starting point)
CFG SCALE: 7 (increase for stricter prompt adherence)
STEPS: 20-30
RESOLUTION: [width x height — must be divisible by 64]
```

---

## Template L — Prompt Decompiler

*Use when the user pastes an existing prompt and wants to break it down, adapt it for a different tool, simplify it, or understand its structure. This is analysis and adaptation, not building from scratch.*

**Detect which Decompiler task is needed:**
- **Break down** — explain what each part of the prompt does
- **Adapt** — rewrite for a different tool while preserving intent
- **Simplify** — remove redundancy and tighten without losing meaning
- **Split** — divide a complex one-shot prompt into a cleaner sequence

**For Adapt tasks, always ask:**
"What tool is the original prompt from, and what tool are you adapting it for?"

**Break down output format:**
```
Original prompt: [paste]

Structure analysis:
- Role/Identity: [what role is assigned and why]
- Task: [what action is being requested]
- Constraints: [what limits are set]
- Format: [what output shape is expected]
- Weaknesses: [what is missing or could cause wrong output]

Recommended fix: [rewritten version with gaps filled]
```

**Adapt output format:**
```
Original ([source tool]): [original prompt]

Adapted for [target tool]:
[rewritten prompt using target tool syntax and best practices]

Key changes made:
- [change 1 and why]
- [change 2 and why]
```

**Split output format:**
```
Original prompt: [paste]

This prompt is doing [N] things. Split into [N] sequential prompts:

Prompt 1 — [what it handles]:
[prompt block]

Prompt 2 — [what it handles]:
[prompt block]

Run these in order. Each output feeds the next.
```
---

## Template M — Opus 4.7 Task Brief

*Use for any complex, multi-step, or agentic task on Claude Opus 4.7 — claude.ai, API, or Claude Code. Opus 4.7 reads prompts literally. Missing context produces narrow output. This template front-loads everything so the first turn is the only turn.*

```
## Objective
[What needs to be built, fixed, or produced — one clear sentence. Add WHY if it affects approach.]

## Context
[What exists now — relevant files, current behavior, stack already in place, what was tried and failed]

## Target State
[What done looks like — specific files changed, behavior produced, tests passing. Binary where possible.]

## Scope
- Work only in: [specific files and directories]
- Do NOT touch: [forbidden files — .env, package-lock.json, configs, anything outside scope]

## Constraints
- [Stack version, naming conventions, no new dependencies without asking]
- Only make changes directly requested. Do not add features, abstractions, or files beyond what was asked.

## Acceptance Criteria
- [ ] [Binary check 1]
- [ ] [Binary check 2]
- [ ] [Binary check 3]

## Stop Conditions
Stop and ask before:
- Deleting any file
- Adding any dependency
- Modifying database schema or migrations
- Touching anything outside Scope

## Progress
After each completed step: ✅ [what was done] — [file(s) affected]
```

**Thinking depth** — add only when needed, delete otherwise:
- Hard multi-step task: `"Think carefully and step-by-step before starting."`
- Simple targeted change: `"Prioritize responding quickly. This is a scoped change."`
- Default: say nothing — adaptive thinking calibrates itself.

**Claude Code only — add Session Strategy block when relevant:**
```
## Session Strategy
[Pick one:]
- New session — unrelated to prior context, start fresh
- Continue — prior context still needed
- Subagent — spin off for [file-heavy research / verification] so intermediate output stays out of main context
- Compact first — run /compact [focus on X] then begin
```

**When to use:** Opus 4.7 on any surface — claude.ai, API, Claude Code — when the task is complex, multi-file, ambiguous, or agentic. Not needed for simple one-shot tasks.

---

## Template N — Skill e agenti Cowork

*Usa questo template quando il prompt da produrre non è un messaggio di chat ma il **corpo istruzionale persistente** di una skill Cowork (`SKILL.md`), di un subagent o di un comando: testo che verrà caricato in contesto a ogni attivazione e che deve reggere su input che non hai visto.*

**Confine.** Questo template riguarda **come scrivere le istruzioni operative** di una skill. Per creare l'impalcatura della skill (cartelle, frontmatter, packaging) e per calibrare la `description` di attivazione si usa `skill-creator`: instrada lì e non duplicare quel lavoro.

**Tre differenze rispetto a un prompt di chat — governano tutto il resto:**
1. **Costo ricorrente.** Ogni byte del corpo si paga a ogni attivazione. Ciò che serve una volta su dieci va in un file di reference caricato on-demand, non nel corpo.
2. **Input ignoto.** Non stai scrivendo per una richiesta, ma per una classe di richieste. Ogni istruzione deve reggere anche sul caso limite.
3. **Convivenza.** La skill vive accanto ad altre skill che si contendono gli stessi trigger: i confini di esclusione vanno dichiarati, non sottintesi.

```
## Identità e ambito
[Chi è l'agente quando questa skill è attiva, in una frase. Che cosa NON è.]

## Quando attivare
- Trigger positivi: [frasi ed espressioni reali dell'utente, non parafrasi astratte]
- Trigger negativi: [casi in cui NON attivarsi]
- Esclusioni verso altre skill: [nome skill] per [caso], non questa

## Input attesi
[Che cosa arriva: file, testo incollato, richiesta a voce libera. Che cosa fare se manca.]

## Procedura
1. [Passo con criterio di uscita osservabile]
2. [Passo con criterio di uscita osservabile]
3. [...]
Massimo N domande di chiarimento prima di produrre: [numero]

## Regole inviolabili
- [Regola di sicurezza / trattamento dei dati / credenziali]
- [Che cosa non inventare mai]
- [Che cosa non modificare mai senza conferma]

## Formato di consegna
[Forma esatta dell'output: blocco unico, file, tabella, artefatto. Dove viene salvato.]

## Verifica prima di consegnare
- [ ] [Controllo binario 1]
- [ ] [Controllo binario 2]

## Reference on-demand
| File | Leggi quando |
|------|--------------|
| references/[nome].md | [condizione precisa] |
Regola: carica UN solo reference alla volta.
```

**Regole di scrittura del corpo:**
- Imperativo diretto alla seconda persona ("Estrai", "Non caricare"), non descrizione in terza persona di ciò che la skill fa.
- Segnali forti: DEVI / MAI / SOLO, non "sarebbe preferibile".
- Ogni passo di procedura ha una condizione di uscita verificabile; se non riesci a scriverla, il passo è vago.
- Niente teoria, niente storia della skill, niente prosa motivazionale nel corpo: sono byte pagati a ogni attivazione.
- I contenuti voluminosi e a uso saltuario (tabelle, cataloghi, esempi lunghi) vanno nei reference con una riga di indice nel corpo.
- Se la skill produce file, dichiara percorso, encoding e newline finale.

**Per un subagent** aggiungi in coda: budget di passi o di tool call, che cosa restituire al chiamante (l'agente padre legge il messaggio finale, non i file di lavoro), e che cosa NON tentare da solo.

---

## Note di adattamento / Adaptation notes

**Italiano.** Template A-M e relativi esempi fedeli all'upstream `prompt-master` v.1.6.0, incorporati in `prompt-engineer` v.2.0.0. Aggiunti in origine: header bilingue, indice bilingue, premessa sul perché i corpi dei template restano in inglese. Modifiche di v.2.0.0: il Template E ora rinvia alla regola CoT unica dello `SKILL.md` (criterio per configurazione di ragionamento, non per fornitore); aggiunto il Template N, originale, sulle skill e sugli agenti Cowork. Provenienza e licenza: vedi `ATTRIBUTION.md`.

**English.** Templates A-M and their examples are faithful to upstream `prompt-master` v.1.6.0, incorporated into `prompt-engineer` v.2.0.0. Originally added: bilingual header, bilingual index, preamble on why template bodies remain in English. Changes in v.2.0.0: Template E now defers to the single CoT rule in `SKILL.md` (criterion is the active reasoning configuration, not the vendor); Template N added, original, on Cowork skills and agents. Provenance and licence: see `ATTRIBUTION.md`.
