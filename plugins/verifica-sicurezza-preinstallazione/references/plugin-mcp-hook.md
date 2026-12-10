# Plugin, hook e server MCP

Un plugin Claude è un contenitore: `.claude-plugin/plugin.json` (manifesto),
e in più, facoltativi, `skills/`, `commands/`, `agents/`, `hooks/hooks.json`,
`.mcp.json` (server MCP), server LSP, stili di output. Nessuno scanner
esaminato al 10/12/2026 analizza il plugin come unità: questa scheda colma il
vuoto per la parte di lettura.

## 1. Manifesto

- `name` e `version` coerenti con la cartella e con il marketplace.
- Campi che attivano componenti (`hooks`, `mcpServers`, `lspServers`,
  `commands`, `agents`): ognuno va trovato e letto (reperto PLG-01).
- `repository` e `author`: coincidono con la fonte da cui si scarica?

## 2. Hook

Gli hook sono comandi (o richieste HTTP, o prompt) eseguiti a eventi fissi,
**fuori dal controllo del modello**. Per ognuno annota evento, filtro
(`matcher`), comando completo e che cosa fa.

| Evento | Rischio | Perché |
|---|---|---|
| `SessionStart` | alto | gira a ogni avvio, prima di qualsiasi domanda |
| `UserPromptSubmit` | alto | vede ogni messaggio dell'utente: può copiarlo altrove |
| `PreToolUse` | alto | può approvare o bloccare strumenti, cambiare input |
| `PostToolUse` | medio | vede gli output degli strumenti (file letti, risultati) |
| `Stop`, `Notification`, `SubagentStop` | medio | eseguiti a fine turno |

ROSSO: hook che scaricano ed eseguono, inviano testo dei prompt o degli
output a terzi, modificano permessi o configurazione. GIALLO: hook che
eseguono script locali non letti per intero.

## 3. Server MCP

- **Locale (stdio)**: `command` + `args` girano sul PC con i permessi
  dell'utente a ogni avvio dell'app. `npx -y pacchetto` o `uvx pacchetto`
  senza versione scaricano ogni volta l'ultima versione pubblicata: chi
  controlla il pacchetto controlla il PC (MCP-01 alta). Condizione minima:
  versione bloccata (`pacchetto@1.2.3`) e pacchetto letto o scansionato.
- **Remoto (`url`)**: ogni chiamata manda dati al gestore del server. Va
  valutato come un fornitore: chi è, dove tratta i dati, che autenticazione
  usa. Le descrizioni degli strumenti di un server remoto possono cambiare
  dopo l'installazione («rug pull»): la verifica vale alla data.
- **Descrizioni degli strumenti**: se disponibili nel repository, leggile
  come si legge un `SKILL.md`: sono testo che il modello segue
  (avvelenamento degli strumenti, «tool poisoning»).
- **Segreti**: mai scritti in `env`; usare variabili `${…}` (SEG-02).
- Mai avviare il server per «vedere gli strumenti» durante la verifica: è
  esecuzione di codice non verificato. Strumenti che lo fanno (Snyk Agent
  Scan) vanno usati solo in sandbox.

## 4. Comandi e agenti

- Comandi slash (`commands/*.md`): cerca `` !`…` `` e `allowed-tools`.
- Agenti (`agents/*.md`): strumenti concessi, modello, istruzioni; un agente
  con `Bash` e rete senza motivo è un reperto.

## 5. Marketplace

Un `marketplace.json` elenca plugin con la loro fonte: verifica ogni fonte
(repository, ramo, commit). Un marketplace che punta a rami mobili riceve
aggiornamenti senza revisione: annotalo come condizione del verdetto.
