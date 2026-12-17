# Esportazione verso altri harness e simulazione

Comandi da lanciare come `python scripts/cbs.py …`. Fonte: specifica funzionale di Claude
Bridge 4.0.0, capitolo 21 ter.1 (RF-54) e 21 ter.9 (RF-64), e il codice del motore
(`harness.py`, `simulate.py`).

## 1. Esportazione verso altri harness (RF-64)

```
harness list
simulate harness PROGETTO --verso codex [--md rapporto.md]
harness export PROGETTO --verso codex|gemini|copilot|kimi|opencode|cursor|devin|agents|tutti --anteprima
harness export PROGETTO --verso codex [--out DIR | --nel-progetto] [--skill NOME]… [--plugin NOME]… [--utente]
```

Che cosa si raccoglie:

- istruzioni di progetto (`CLAUDE.md`) e memoria;
- con `--utente`, anche il `CLAUDE.md` dell'utente;
- skill (cartella completa), comandi, agenti;
- server MCP del progetto;
- plugin scomposti in skill, comandi, agenti, MCP e hook;
- riassunto delle richieste delle ultime sessioni.

L'uscita predefinita è una cartella separata. Con `--nel-progetto` si scrive dentro il
progetto.

La scrittura non sovrascrive mai: un file esistente e diverso riceve la versione nuova
accanto, come `<nome>.cbridge-nuovo`.

Tabella dei destinatari: specifica 21 ter.9, manuale 18 ter.1 e `harness.py`. La guida per ciascun harness (verifica dopo l'esportazione, domande frequenti) è nel manuale di Claude Bridge 4.0, capitoli 18 ter.2–18 ter.10. I marcatori `[DA VERIFICARE]`
sono quelli della specifica e del rapporto, mantenuti senza modifiche.

| Chiave | Harness | Istruzioni | Skill | MCP | Altro |
| --- | --- | --- | --- | --- | --- |
| `codex` | OpenAI Codex | `AGENTS.md` | `.agents/skills/` | `.codex/config.toml`, tabella `[mcp_servers.<nome>]` [DA VERIFICARE] | comandi come skill `cmd-<nome>`; agenti come ruoli nelle istruzioni |
| `gemini` | Gemini CLI | `GEMINI.md` | `.gemini/skills/` | `.gemini/settings.json` (`mcpServers`) | comandi TOML in `.gemini/commands/` con `{{args}}`; agenti in `.gemini/agents/`; plugin come estensione `.gemini/extensions/<nome>/gemini-extension.json` |
| `copilot` | GitHub Copilot | `.github/copilot-instructions.md`, `AGENTS.md` | `.github/skills/` | `.vscode/mcp.json`, chiave `servers` [DA VERIFICARE] | comandi `.github/prompts/*.prompt.md` [DA VERIFICARE]; agenti `.github/agents/*.agent.md` [DA VERIFICARE] |
| `kimi` | Kimi Code | `AGENTS.md` [DA VERIFICARE] | `.kimi-code/skills/` | `.kimi-code/mcp.json` [DA VERIFICARE] | plugin `kimi-plugins/<nome>/kimi.plugin.json` [DA VERIFICARE], da installare in `$KIMI_CODE_HOME/plugins/managed/` [DA VERIFICARE] |
| `opencode` | OpenCode | `AGENTS.md` | `.opencode/skills/` | `opencode.json` [DA VERIFICARE] | comandi `.opencode/command/` e agenti `.opencode/agent/` [DA VERIFICARE] |
| `cursor` | Cursor | `.cursor/rules/claude-md.mdc`, `AGENTS.md` | regole `.mdc` [DA VERIFICARE] | `.cursor/mcp.json` [DA VERIFICARE] | comandi `.cursor/commands/` [DA VERIFICARE] |
| `devin` | Devin Desktop/CLI (già Windsurf) | `AGENTS.md`, `.devin/rules/` | `.devin/skills/` | `.devin/mcp_config.json` | comandi come skill `cmd-<nome>` |
| `agents` | standard Agent Skills | `AGENTS.md` | `.agents/skills/` | `mcp.json` neutro [DA VERIFICARE] | utile per qualunque harness compatibile |

Regole di traduzione (RF-64):

- **Skill.** `SKILL.md` conserva `name` e `description`. I campi propri di Claude Code
  (`allowed-tools`, `model`, `disable-model-invocation` e simili) si tolgono, se l'harness
  non li ammette, e si annotano come ADATTATO.
- **Comandi.** Diventano skill o il formato nativo: TOML per Gemini, `.prompt.md` per
  Copilot.
- **Conversazioni.** Il riassunto delle richieste va in `docs/conversazioni-claude.md`
  (ADATTATO). Le trascrizioni complete sono PERSO: una sessione non si riprende in un
  altro harness.
- **Segreti MCP.** I valori segreti diventano `${NOME}`. Il rimedio automatico scrive
  `.env.example` con le chiavi da completare.
- **Hook.** Sono PERSO dove non c'è un equivalente verificato, con il rimedio indicato:
  Gemini ha gli hook, gli altri no.
- **Rapporto.** Ogni elemento produce la riga `{tipo, elemento, esito, come, rimedio}`.
  `RAPPORTO-HARNESS.md` accompagna i file.

Avvertenza da dare all'utente: la traduzione è prudente ma non collaudata negli harness
reali (specifica, capitolo «limiti»). Le voci [DA VERIFICARE] vanno controllate sulla
documentazione dell'harness o su un'installazione reale prima dell'uso.

Le voci senza marcatore riportano la documentazione ufficiale consultata il 2026-12-17
dalla proposta della 4.0. La proposta non indica gli indirizzi puntuali delle pagine:
[FONTE DA VERIFICARE: indirizzi puntuali].

## 2. Simulazione (RF-54)

`simulate OPERAZIONE OGGETTO [opzioni] [--md FILE] [--json] [--mitiga]`

| Operazione | Oggetto | Opzioni |
| --- | --- | --- |
| `sync`, `push`, `pull` | progetto | `--peer P`: rete o cartella |
| `harness` | progetto | `--verso CHIAVE` |
| `account` | progetto o `'*'` | `--da A --a B` |
| `chats` | zip dell'esportazione di claude.ai | nessuna |

La simulazione non scrive nulla. Classifica ogni elemento come:

- **IDENTICO**: arriva byte per byte, peso 1;
- **ADATTATO**: arriva trasformato, per esempio con i percorsi riscritti, la memoria
  messa nelle istruzioni o i comandi convertiti in skill; peso 0,6;
- **PERSO**: non arriva o non funziona; peso 0.

**Indice di fedeltà** = (somma dei pesi per numero di elementi) / (numero di elementi). Le
note e i rimedi accompagnano ogni PERSO e ogni ADATTATO.

Esempi di rimedio:

- ricostruire le librerie con `deps restore PROGETTO --apply`;
- accedere a Claude sull'altro PC con `claude`;
- attivare un componente non incluso nel progetto;
- completare `.env.example` con i segreti MCP.

`--mitiga` applica solo i rimedi locali, sicuri e reversibili:

- attivare un componente del progetto (per esempio la storia o la memoria);
- scrivere `.env.example`.

Non installa nulla e non trasmette nulla. Prima di usarlo serve il consenso dell'utente.

Nota sulla cartella condivisa: la simulazione di `push`, `pull` e `sync` verso una
cartella funziona allo stesso modo. Se l'altro PC non ha pubblicato l'ambiente
(`cartella ambiente`), la nota lo dice e il confronto con il suo ambiente si salta.

## 3. Come presentare il risultato

1. Indice di fedeltà e numero di elementi per esito.
2. Tutti i PERSO, con la causa e il rimedio.
3. Gli ADATTATO che cambiano il comportamento: memoria non più aggiornata da sola,
   comandi diventati skill, campi tolti.
4. Le voci [DA VERIFICARE].
5. La domanda all'utente: procedere, applicare i rimedi automatici o rinunciare.
