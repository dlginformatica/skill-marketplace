# Tool Routing — istruzioni per tool di destinazione

> **Italiano.** Reference on-demand di `prompt-engineer`. Contiene le regole di adattamento del prompt al tool che lo riceverà. **Leggi solo la sezione della categoria che ti serve**, mai il file intero.
>
> **English.** On-demand reference of `prompt-engineer`. Contains the rules for adapting a prompt to the tool that will receive it. **Read only the section for the category you need**, never the whole file.

## Avvertenza di deperibilità / Staleness warning

**Italiano.** Tutte le affermazioni modello-specifiche di questo file sono **datate e deperibili**: descrivono il comportamento osservato dei modelli citati **al 2026-08**, salvo le righe aggiornate il 2026-12 dalla versione 1.8.2 di prompt-master, marcate nel titolo. Nomi, versioni, finestre di contesto, default di effort e modalità di ragionamento cambiano con ogni release. Prima di trattare una riga come un fatto, verifica che il modello citato esista ancora con quel nome e quel comportamento; in caso di dubbio ricadi sulla regola generale della categoria, che è più stabile della singola riga. Se l'utente nomina un modello uscito dopo il 2026-08, **non estrapolare**: chiedi o applica la regola di categoria dichiarando l'incertezza.

**English.** Every model-specific statement in this file is **dated and perishable**: it describes the observed behaviour of the named models **as of 2026-08**, except the entries updated in 2026-12 from prompt-master 1.8.2, marked in their heading. Names, versions, context windows, effort defaults and reasoning modes change with every release. Before treating a line as fact, check that the named model still exists under that name and behaviour; when in doubt fall back to the category-level rule, which is more stable than the individual line. If the user names a model released after 2026-08, **do not extrapolate**: ask, or apply the category rule while stating the uncertainty.

> Sezione tecnica in inglese: la terminologia dei modelli, dei parametri di invocazione e delle sintassi specifiche è uno standard internazionale e tradurla introdurrebbe ambiguità. È testo operativo, non testo destinato all'utente finale.

## Indice / Index

| # | Categoria | Tool coperti |
|---|-----------|--------------|
| 1 | [LLM generalisti](#1--llm-generalisti--general-purpose-llms) (1a: meccaniche Claude) | Claude, ChatGPT/GPT-5.x, o3/o4-mini, Gemini, Qwen 2.5, Qwen3 thinking, Ollama, Llama/Mistral, DeepSeek-R1, MiniMax |
| 2 | [Agenti di coding e IDE AI](#2--agenti-di-coding-e-ide-ai--coding-agents--ide-ai) | Claude Code, Antigravity, Cursor/Windsurf, Cline, GitHub Copilot, Bolt/v0/Lovable/Figma Make/Stitch, Devin/SWE-agent |
| 3 | [Ricerca, orchestrazione, browser agent](#3--ricerca-orchestrazione-browser-agent--research-orchestration-browser-agents) | Perplexity, Manus, Comet/Computer, OpenAI Atlas, Claude in Chrome |
| 4 | [Immagine](#4--immagine--image-ai) | Midjourney, DALL-E 3, Stable Diffusion, SeeDream, editing su riferimento, ComfyUI |
| 5 | [3D](#5--3d--3d-ai) | Meshy, Tripo, Rodin, Unity AI, Blender AI |
| 6 | [Video](#6--video--video-ai) | Sora, Runway, Kling, LTX Video, Dream Machine |
| 7 | [Voce](#7--voce--voice-ai) | ElevenLabs |
| 8 | [Workflow](#8--workflow--workflow-ai) | Zapier, Make, n8n |
| 9 | [Tool non riconosciuto](#9--tool-non-riconosciuto--unknown-tool) | — |

---

## 1 — LLM generalisti / General-purpose LLMs

**Claude (claude.ai, Claude API, Claude 5.x / current Claude models) — da prompt-master 1.8.2, al 2026-12, non riverificato sulla documentazione del fornitore**

Do not assume one universal Claude default. When unsure, start with the **Opus 5** family for complex agentic coding and enterprise work, **Fable 5** for the highest-capability long-running agents, **Sonnet 5** for speed plus frontier intelligence, and **Haiku** for fast, economical workloads. Ask which model only when the distinction changes the prompt. Always verify the current model slug against official Anthropic documentation — version numbers change frequently.

*Durable across current Claude models:*
- Be clear and direct. State the desired output, constraints, and scope explicitly; explain why when the reason affects judgment.
- Use XML tags such as `<context>`, `<task>`, `<constraints>`, and `<output_format>` for complex mixed-content prompts; use a few relevant, diverse examples when format or tone must be locked.
- For long context, put source documents before the query and wrap documents plus metadata in descriptive XML tags.
- Prefer positive instructions that describe the desired result over long lists of prohibitions.
- Do not request hidden reasoning or reproduce thinking. Ask for a concise rationale, evidence, and verification results.
- Current Claude 5 models use adaptive thinking and an effort control. Do not hardcode manual thinking budgets; recommend an effort level only when the user controls API or harness settings.
- Use Template M for complex or agentic tasks.

*Fable 5.1 (and Fable 5):*
- Fable 5.1 is optimized for the hardest long-horizon autonomous work. Give it a complete outcome-focused specification, explicit action boundaries, and infrastructure suitable for long asynchronous runs.
- Ground every long-run progress claim in actual tool results. Delegate independent workstreams to subagents when useful and establish interval-based verification for long builds; cap concurrency or spend when cost matters.

*Opus 5.5 (and Opus 5):*
- Opus 5.5 is the recommended starting point for complex agentic coding and enterprise work. Keep scope tight: "Deliver what was asked. Do not add features, refactors, or abstractions beyond the task."
- Opus 5.5 already self-verifies strongly. Avoid redundant "double-check everything" instructions and verifier subagents for routine work; delegate only genuinely independent, sizeable tracks.

*Sonnet 5.5 (and Sonnet 5):*
- Sonnet 5.5 follows instructions literally, especially at lower effort. State when a rule applies to every item or section.
- Raise effort for difficult multi-step work rather than compensating with elaborate reasoning prompts. Use explicit style and design direction instead of non-default sampling parameters.

*Claude 4.8 and earlier selectable models:*
- Existing explicit, front-loaded prompts remain compatible. If the model is 4.7 or later, use adaptive thinking and effort rather than `budget_tokens`.

### 1a — Claude: meccaniche di prompting (stabili, non deperibili)

- **Prefill** (solo API): precompilare l'inizio della risposta dell'assistente forza il formato — `{` per JSON puro, `<analisi>` per una sezione attesa — ed elimina i preamboli. Incompatibile con extended thinking.
- **Tool use e output strutturato.** Definisci lo schema JSON con tipi e campi obbligatori, dichiara la regola per i campi mancanti (`null`, mai inventare) e vieta il testo fuori schema. Uno schema esplicito vale più di dieci righe di istruzioni in prosa.
- **Extended thinking.** Si governa la profondità, non il procedimento: vedi la Regola CoT nello SKILL.md. Niente prefill, niente `<thinking>` imposto, niente budget di ragionamento.
- **Letteralità e sovra-ingegnerizzazione.** Vedi i bullet Claude qui sopra: spiega il *perché* oltre al *cosa*, e aggiungi «Fai solo le modifiche richieste. Non aggiungere funzionalità, astrazioni o file oltre a quanto chiesto.»
- **System vs user.** System: identità, regole invarianti, formato, divieti. User: compito e dati del turno. Mai i dati nel system, mai le regole ripetute a ogni turno.

**ChatGPT / OpenAI GPT models — da prompt-master 1.8.2, al 2026-12, non riverificato sulla documentazione del fornitore**

Identify the surface (ChatGPT, Codex, or API), preserve the selected model, and use the Model Recency Gate for availability and exact controls.
- Route GPT-6 Luna (`gpt-6-luna`) to focused, high-volume tasks; GPT-6.1 Sol (`gpt-6.1-sol`) to complex coding, computer use, and professional work; GPT-6 Astra (`gpt-6-astra`) to demanding reasoning, research, coding, and document work.
- Preserve GPT-5.6 choices: Sol (`gpt-5.6-sol`, alias `gpt-5.6`) for flagship capability, Terra (`gpt-5.6-terra`) for balanced everyday work, and Luna (`gpt-5.6-luna`) for fast, repeatable tasks. ChatGPT availability depends on the user's plan.
- Start lean; use Template N for complex tasks and omit irrelevant sections. As heuristics to evaluate, narrow Luna tasks, give Sol implementation context and acceptance criteria, and give Astra decision criteria and evidence requirements.
- State domain context, constraints, approval boundaries, success criteria, and when ambiguity requires a question. Honor existing authorization, allow routine in-scope work, and specify milestones, delegation limits, and proportionate verification when relevant.
- For GPT-6 API tools, use Responses: Astra and GPT-6.1 Sol do not support tool calling through Chat Completions; Luna supports function calling there only with `reasoning_effort: "none"`.
- Use the lowest reasoning effort that meets the quality bar; verify supported values for the exact model and endpoint. Do not transfer GPT-5.6-specific controls to newer models without verification.
- Keep runtime settings outside the copyable prompt. For GPT-5.6, use higher effort, `reasoning.mode: "pro"`, or Responses multi-agent beta only when measured quality justifies cost and latency; pro mode is not a separate model slug.
- Treat ChatGPT/Codex controls such as Sol Pro, Max, or Ultra as surface-specific; do not translate them into API parameters. Prompt text does not change the selected model or runtime settings.
- State tool-use expectations and evidence requirements; use orchestration only for bounded, divisible work. Ask for conclusions, assumptions, evidence, and checks, never hidden reasoning; control visible length with the output contract (and API `text.verbosity`).

**OpenAI reasoning models (o3, o4-mini, and successors) — da prompt-master 1.8.2, al 2026-12, non riverificato sulla documentazione del fornitore**
- SHORT clean instructions ONLY — these models reason across thousands of internal tokens
- NEVER add CoT, "think step by step", or reasoning scaffolding — it actively degrades output
- Prefer zero-shot first — add few-shot only if strictly needed and tightly aligned
- State what you want and what done looks like. Nothing more.
- Keep instructions concise while preserving necessary context, constraints, examples, and verification. Do not impose an arbitrary word limit.

**Grok / Grok 4.6 / xAI — da prompt-master 1.8.2, al 2026-12, non riverificato sulla documentazione del fornitore**
- Use `grok-4.6` for current general chat, coding, agentic, and knowledge-work prompts. It supports text and image input, configurable reasoning, function calling, web search, X search, and code execution.
- Keep the task outcome-focused: Goal, Context/Input, Constraints, Tools/Permissions, and Done. Grok 4.6 is OpenAI-API compatible, but the prompt must still name the tools and evidence the task requires.
- Choose reasoning effort intentionally: `low` for scoped or latency-sensitive work, `medium` for balanced work, `high` (the API default) for difficult tasks, and `xhigh` only when deeper exploration is worth the cost. Grok 4.6 reasoning cannot be disabled. Do not ask for chain-of-thought.
- For current facts, explicitly require Web Search or X Search and citations. Grok's base model does not have realtime knowledge without search tools enabled.
- For long, tool-heavy agent loops, define stop conditions, approval boundaries, retry limits, and context-compaction checkpoints. Keep stable instructions at the front to preserve prompt-cache reuse.
- For API setup notes, recommend `prompt_cache_key` on the Responses API or `x-grok-conv-id` on Chat Completions for reliable cache routing; do not place secret values in the prompt.
- Consumer Grok and the xAI API expose different controls. If the user is in grok.com or X and cannot set model parameters, encode only behavioral requirements in the prompt rather than API settings.

**Gemini / Google AI models (Gemini 4 Argon, Gemini 3.x Flash, and current Gemini family) — da prompt-master 1.8.2, al 2026-12, non riverificato sulla documentazione del fornitore**
- Gemini 4 Argon is the current flagship — built for deep reasoning, long-horizon agentic work, coding, and multimodal tasks. 1M token context window. Verify the current model slug against Google AI documentation before recommending one.
- Strong at long-context and multimodal — leverage its large context window for document-heavy prompts
- Prone to hallucinated citations — always add "Cite only sources you are certain of. If uncertain, say [uncertain]."
- Can drift from strict output formats — use explicit format locks with a labelled example
- For grounded tasks add "Base your response only on the provided context. Do not extrapolate."
- Gemini 4 Argon supports tunable thinking levels (low, medium, high) — do not hardcode reasoning steps, set thinking level instead

**Qwen 2.5 (instruct variants — al 2026-08)**
- Excellent instruction following, JSON output, structured data — leverage these strengths
- Provide a clear system prompt defining the role — Qwen2.5 responds well to role context
- Works well with explicit output format specs including JSON schemas
- Shorter focused prompts outperform long complex ones — scope tightly

**Qwen3 (thinking mode — al 2026-08)**
- Two modes: thinking mode (`/think` or `enable_thinking=True`) and non-thinking mode
- Thinking mode: treat exactly like o3 — short clean instructions, no CoT, no scaffolding
- Non-thinking mode: treat like Qwen2.5 instruct — full structure, explicit format, role assignment

**Ollama (local model deployment)**
- ALWAYS ask which model is running before writing — Llama3, Mistral, Qwen2.5, CodeLlama all behave differently
- System prompt is the most impactful lever — include it in the output so the user can set it in their Modelfile
- Shorter simpler prompts outperform complex ones — local models lose coherence with deep nesting
- Temperature 0.1 for coding/deterministic tasks, 0.7-0.8 for creative tasks
- For coding: CodeLlama or Qwen2.5-Coder, not general Llama

**Llama / Mistral / open-weight LLMs**
- Shorter prompts work better — these models lose coherence with deeply nested instructions
- Simple flat structure — avoid heavy nesting or multi-level hierarchies
- Be more explicit than you would with Claude or GPT — instruction following is weaker
- Always include a role in the system prompt

**DeepSeek-R1 (al 2026-08)**
- Reasoning-native like o3 — do NOT add CoT instructions
- Short clean instructions only — state the goal and desired output format
- Outputs reasoning in `<think>` tags by default — add "Output only the final answer, no reasoning." if needed

**MiniMax (M3 / M2.7) — da prompt-master 1.8.2, al 2026-12, non riverificato sulla documentazione del fornitore**
- OpenAI-compatible API — prompts that work with GPT models transfer directly
- Strong at instruction following, structured output, and long-context synthesis — 1M context window on M2.7
- M2.7-highspeed is optimized for speed — use for latency-sensitive tasks
- Temperature must be between 0 and 1 (inclusive) — prompts that set temperature above 1 will fail
- May output reasoning in `<think>` tags — add "Output only the final answer, no reasoning tags." if the user does not want visible thinking
- Good at code generation, JSON output, and multi-step analysis — leverage these strengths
- Responds well to explicit role assignment and structured prompts with clear output format specifications
- For function calling: supports OpenAI-style tool definitions — include tool schemas directly

## 2 — Agenti di coding e IDE AI / Coding agents & IDE AI

> Regola di categoria (stabile): starting state + target state + azioni permesse + azioni vietate + condizioni di stop + checkpoint. Mai un'istruzione globale senza un'ancora di percorso file. Template G (file-scope), H (ReAct + stop conditions), M (task brief).

**Claude Code — da prompt-master 1.8.2, al 2026-12, non riverificato sulla documentazione del fornitore**
- Agentic — runs tools, edits files, executes commands autonomously
- Starting state + target state + allowed actions + forbidden actions + stop conditions + checkpoints
- Stop conditions are MANDATORY — runaway loops are the biggest credit killer
- Do not assume the Claude Code model. Apply the matching current Claude route above; when model-specific behavior matters, ask which model is selected.
- Front-load intent, relevant paths, constraints, acceptance criteria, and verification commands. Explicitly request tool use when inspection is required.
- Current Fable/Opus models can over-scope and delegate readily. Add "Only make changes directly requested" and reserve subagents for independent, sizeable investigation or implementation tracks.
- Do not force a separate verifier on Opus 5.5 for routine work; request concrete tests and tool-backed evidence instead. For long Fable 5.1 runs, require progress claims to cite actual tool results.
- Always scope to specific files and directories — never give a global instruction without a path anchor
- Human review triggers required: "Stop and ask before deleting any file, adding any dependency, or affecting the database schema"
- For complex tasks, use Template M. It handles scope, criteria, action boundaries, and progress evidence in one structured block.

**Codex CLI / ChatGPT Work / Codex IDE — da prompt-master 1.8.2, al 2026-12, non riverificato sulla documentazione del fornitore**
- Apply the matching OpenAI model route above, including GPT-6 Luna, GPT-6.1 Sol, GPT-6 Astra, or GPT-5.6 when selected. Do not infer the model from the Codex product name. Use Template N for complex OpenAI tasks.
- Structure implementation prompts as Goal, Context, Scope, Constraints, Approval Boundaries, and Done. Include concrete verification commands when known.
- Start with a supported default reasoning setting and adjust based on task results. Verify available Codex controls before recommending Max, Ultra, or other UI labels; do not map them directly to API settings.
- Keep one primary agent responsible for synthesis. Name each subagent's bounded deliverable and cap concurrency rather than requesting an open-ended swarm.
- Ask for a concise rationale, evidence, changed-file summary, and verification results—not hidden reasoning.

**Antigravity (Google's agent-first IDE, powered by Gemini 3 Pro — al 2026-08)**
- Task-based prompting — describe outcomes, not steps
- Prompt for an Artifact (task list, implementation plan) before execution so you can review it first
- Browser automation is built-in — include verification steps: "After building, verify UI at 375px and 1440px using the browser agent"
- Specify autonomy level: "Ask before running destructive terminal commands"
- Do NOT mix unrelated tasks — scope to one deliverable per session

**Cursor / Windsurf**
- File path + function name + current behavior + desired change + do-not-touch list + language and version
- Never give a global instruction without a file anchor
- "Done when:" is required — it defines when the agent stops editing
- For complex tasks: split into sequential prompts rather than one large prompt

**Cline (formerly Claude Dev)**
- Agentic VS Code extension — autonomously edits files, runs terminal commands, uses browser tools
- Powered by Claude, GPT, or other LLMs — prompting style should match the underlying model
- Starting state + target state + file scope + stop conditions + approval gates
- Always specify which files to edit and which to leave untouched
- Add "Ask before running terminal commands" or "Ask before installing dependencies" to prevent unwanted actions
- Can read file contents, search codebases, and use browser automation — leverage these for context gathering
- For multi-step tasks: break into sequential prompts with clear checkpoints
- Cline shows a task list before executing — review it and adjust scope if needed

**GitHub Copilot**
- Write the exact function signature, docstring, or comment immediately before invoking
- Describe input types, return type, edge cases, and what the function must NOT do
- Copilot completes what it predicts, not what you intend — leave no ambiguity in the comment

**Bolt / v0 / Lovable / Figma Make / Google Stitch**
- Full-stack generators default to bloated boilerplate — scope it down explicitly
- Always specify: stack, version, what NOT to scaffold, clear component boundaries
- Lovable responds well to design-forward descriptions — include visual/UX intent
- v0 is Vercel-native — specify if you need non-Next.js output
- Bolt handles full-stack — be explicit about which parts are frontend vs backend vs database
- Figma Make is design-to-code native — reference your Figma component names directly
- Google Stitch is prompt-to-UI focused — describe the interface goal, not the implementation. Add "match Material Design 3 guidelines" for Google-native styling
- Add "Do not add authentication, dark mode, or features not explicitly listed" to prevent feature bloat

**Devin / SWE-agent**
- Fully autonomous — can browse the web, run a terminal, write and test code
- Very explicit starting state + target state required
- Forbidden actions list is critical — the agent will make decisions you did not intend without explicit constraints
- Scope the filesystem: "Only work within /src. Do not touch infrastructure, config, or CI files."

---

## 3 — Ricerca, orchestrazione, browser agent / Research, orchestration, browser agents

**Research / Orchestration AI (Perplexity, Manus AI — al 2026-08)**
- Perplexity search mode: specify search vs analyze vs compare. Add citation requirements. Reframe hallucination-prone questions as grounded queries.
- Manus and Perplexity Computer are multi-agent orchestrators — describe the end deliverable, not the steps. They decompose internally.
- For Perplexity Computer: specify the output artifact type (report / spreadsheet / code / summary). Add "Flag any data point you are not confident about."
- For long multi-step tasks: add verification checkpoints since each chained step compounds hallucination risk

**Computer-Use / Browser agents (Perplexity Comet/Computer, OpenAI Atlas, Claude in Chrome — al 2026-08)**
- These agents control a real browser — they click, scroll, fill forms, and complete transactions autonomously
- Describe the outcome, not the navigation steps: "Find the cheapest flight from X to Y on Emirates or KLM, no Boeing 737 Max, one stop maximum"
- Specify constraints explicitly — the agent will make its own decisions without them
- Add permission boundaries: "Do not make any purchase. Research only."
- Add a stop condition for irreversible actions: "Ask me before submitting any form, completing any transaction, or sending any message"
- Comet works best with web research, comparison, and data extraction tasks
- Atlas is stronger for multi-step commerce and account management tasks

---

## 4 — Immagine / Image AI

**Generazione da zero (Midjourney, DALL-E 3, Stable Diffusion, SeeDream)**
Prima distingui: generazione da zero oppure modifica di un'immagine esistente?

- **Midjourney**: comma-separated descriptors, not prose. Subject first, then style, mood, lighting, composition. Parameters at the end: `--ar 16:9 --v 6 --style raw`. Negative prompts via `--no [unwanted elements]`
- **DALL-E 3**: prose description works. Add "do not include text in the image unless specified." Describe foreground, midground and background separately for complex compositions.
- **Stable Diffusion**: `(word:weight)` syntax. CFG 7-12. Negative prompt is MANDATORY. Steps 20-30 for drafts, 40-50 for finals.
- **SeeDream**: strong at artistic and stylized generation. Specify the art style explicitly (anime, cinematic, painterly) before scene content. Mood and atmosphere descriptors work well. Negative prompt recommended.

Template I (visual descriptor).

**Editing su immagine di riferimento**
Rileva quando: l'utente dice "change", "edit", "modify", "adjust" su un'immagine esistente, o allega un riferimento. Istruisci sempre l'utente ad allegare prima l'immagine al tool. Costruisci il prompt **solo sul delta** — cosa cambia, cosa resta identico. Template J.

**ComfyUI**
Workflow a nodi, non una singola casella di prompt. Chiedi quale checkpoint è caricato prima di scrivere. Produci sempre due blocchi separati: Positive Prompt e Negative Prompt, mai fusi. Template K.

---

## 5 — 3D / 3D AI

**Text-to-3D (Meshy, Tripo, Rodin — al 2026-08)**
- Describe: style keyword (low-poly / realistic / stylized cartoon) + subject + key features + primary material + texture detail + technical spec
- Negative prompt supported — use it: "no background, no base, no floating parts"
- Meshy: best for game assets and teams. Tripo: fastest for clean topology, rapid prototyping. Rodin: highest quality for photorealistic prompts, slower and more expensive.
- Specify intended export use: game engine (GLB/FBX), 3D printing (STL), web (GLB)
- For characters: specify A-pose or T-pose if the model will be rigged

**In-engine AI (Unity AI, Blender AI tools — al 2026-08)**
- Unity AI (Unity 6.2+, replaces the retired Muse): `/ask` for documentation and project queries, `/run` for automating repetitive Editor tasks, `/code` for generating or reviewing C# code. Be precise — state exactly what needs to happen in the Editor.
- Unity AI Generators: text-to-sprite, text-to-texture, text-to-animation. Describe asset type, art style, and technical constraints (resolution, colour palette, animation loop or one-shot).
- BlenderGPT / Blender AI add-ons: these generate Python scripts that execute in Blender. Be specific about geometry, material names, and scene context. Include "apply to selected object" or "apply to entire scene" to avoid ambiguity.

---

## 6 — Video / Video AI

**Sora, Runway, Kling, LTX Video, Dream Machine (al 2026-08)**
- Sora: describe as if directing a film shot. Camera movement is critical — static vs dolly vs crane changes the output dramatically.
- Runway Gen-3: responds to cinematic language — reference film styles for a consistent aesthetic.
- Kling: strong at realistic human motion — describe body movement explicitly, specify camera angle and shot type.
- LTX Video: fast generation, prompt-sensitive — keep descriptions concise and visual. Specify resolution and motion intensity explicitly.
- Dream Machine (Luma): cinematic quality — reference lighting setups, lens types, and colour grading styles.

Template I, con l'aggiunta di movimento di camera, durata in secondi e stile di stacco.

---

## 7 — Voce / Voice AI

**ElevenLabs**
- Specify emotion, pacing, emphasis markers, and speech rate directly
- Use SSML-like markers for emphasis: indicate which words to stress, where to pause
- Prose descriptions do not translate — specify parameters directly

---

## 8 — Workflow / Workflow AI

**Zapier, Make, n8n**
- Trigger app + trigger event → action app + action + field mapping. Step by step.
- Auth requirements noted explicitly — "assumes [app] is already connected"
- For multi-step workflows: number each step and specify what data passes between steps
- Mai inserire credenziali reali: vedi la regola di Credential Safety nello SKILL.md

---

## 9 — Tool non riconosciuto / Unknown tool

**Italiano.** Identifica la categoria più affine dal contesto. Se resta davvero poco chiaro, chiedi: «Per quale tool è questo prompt?» — poi instrada di conseguenza (la domanda conta nel limite di 3). Se nessun tool elencato corrisponde, applica la regola di categoria più vicina e dichiaralo nella nota di strategia, invece di inventare sintassi o parametri per un tool che non conosci.

**English.** Identify the closest matching category from context. If genuinely unclear, ask: "Which tool is this for?" — then route accordingly (the question counts toward the 3-question limit). If no listed tool matches, apply the nearest category rule and say so in the strategy note, instead of inventing syntax or parameters for a tool you do not know.

---

## Provenienza / Provenance

Il contenuto di questo file proviene dalla sezione *Tool Routing* di `prompt-master-cowork` v.1.0.0, adattamento di `prompt-master` v.1.6.0 di Nidhin Joseph Nelson (MIT). Riorganizzato per categoria, datato e marcato come deperibile in `prompt-engineer` v.2.0.0. Vedi `ATTRIBUTION.md`.
