# Attribuzione e licenza / Attribution and licence

**Questo file assolve un obbligo di licenza. Non rimuoverlo e non rimuovere il testo MIT riportato sotto.**

## Provenienza del contenuto

La skill `prompt-engineer` v.2.0.0 è il risultato della **fusione** di due componenti distinte:

| Componente | Origine | Licenza |
|---|---|---|
| Metodo **CARTESIO**, audit di prompt, red teaming, comandi rapidi | `prompt-engineer` v.1.x, skill originale di Gaetano Giarrusso | uso interno |
| **Tool routing**, 13 template A-M, 37 anti-pattern, Credential Safety, Input Sanitization, Diagnostic Checklist, Memory Block, Safe Techniques, criteri di verifica | `prompt-master-cowork` v.1.0.0 (Gaetano Giarrusso), a sua volta **adattamento di `prompt-master` v.1.6.0 di Nidhin Joseph Nelson**, https://github.com/nidhinjs/prompt-master | **MIT** |
| Sezioni **Eval**, **Specificità Claude**, **Regola CoT unica**, **Template N** (skill e agenti Cowork), riorganizzazione di `routing.md` per categoria con datazione | originali di questa versione, Gaetano Giarrusso 2026 | MIT |
| Voci di `routing.md` per Claude, OpenAI GPT e reasoning, Grok, Gemini, MiniMax, Claude Code, Codex; regola contro la richiesta di ragionamento nascosto; verifica di attualità del modello | `prompt-master` v.1.8.2 di Nidhin Joseph Nelson (commit `49b3a72`, 7 dicembre 2026), voci copiate in inglese e regole riformulate in italiano | **MIT** |

Il contenuto proveniente da `prompt-master` è stato **incorporato e modificato**: riorganizzato in tre file di reference caricati on-demand, tradotto in parte, datato nelle affermazioni modello-specifiche, e corretto dove era internamente contraddittorio (regola sul chain-of-thought). Nessuna sezione è stata attribuita ad altri autori: l'opera originale resta di Nidhin Joseph Nelson.

`prompt-master-cowork` è stato **dismesso** come plugin separato al momento della fusione; il suo contenuto vive qui.

## Testo di licenza MIT (conservato integralmente)

```
MIT License

Original work — prompt-master (Claude skill)
Copyright (c) 2026 Nidhin Joseph Nelson <https://github.com/nidhinjs/prompt-master>

Derivative works — prompt-master-cowork (Cowork bilingual adaptation) and
prompt-engineer v.2.0.0 (merged skill)
Copyright (c) 2026 Gaetano Giarrusso

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Nota sull'ampiezza della derivazione / Derivative scope

**Italiano.** La fusione conserva la sostanza operativa della skill upstream — routing per oltre 30 tool AI, template di prompt, anti-pattern di spreco crediti, tecniche sicure, checklist diagnostica, blocco memoria — e interviene su: (a) impacchettamento, spostando il tool routing dal corpo sempre caricato a un reference on-demand; (b) datazione e marcatura come deperibili di tutte le affermazioni modello-specifiche; (c) risoluzione della contraddizione sul chain-of-thought fra Template E e Safe Techniques; (d) rimozione del rinvio a un `REVIEW.md` mai distribuito; (e) integrazione delle nove dimensioni di intento nel framework CARTESIO del committente; (f) aggiunta di sezioni originali (eval, specificità Claude, Template N).

**English.** The merge preserves the operational substance of the upstream skill — routing for 30+ AI tools, prompt templates, credit-killing patterns, safe techniques, diagnostic checklist, memory block — and intervenes on: (a) packaging, moving tool routing out of the always-loaded body into an on-demand reference; (b) dating and staleness-marking of every model-specific claim; (c) resolution of the chain-of-thought contradiction between Template E and Safe Techniques; (d) removal of the dangling reference to a `REVIEW.md` that was never shipped; (e) folding the nine intent dimensions into the owner's CARTESIO framework; (f) addition of original sections (eval, Claude specifics, Template N).
