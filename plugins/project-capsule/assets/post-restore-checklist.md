# Checklist post-restore dell'ambiente Claude — {{HOST_TARGET}}

Ambiente file ripristinato il {{DATE}} dalla capsula `{{CAPSULE}}`
(origine: {{HOST_SOURCE}}, {{OS_SOURCE}}). I file sono identici all'origine,
verificati per hash. Restano TRE passi che nessuno script può fare al posto
tuo, più due verifiche finali.

## Passi manuali obbligatori

- [ ] **1. Installazione delle app.** Se non già presenti su questo
  computer, installa Claude Desktop/Cowork e/o Claude Code nelle versioni
  registrate nel manifest della capsula (sezione `source`). I binari non
  viaggiano nella capsula.
- [ ] **2. Login all'account.** Accedi con il tuo account Anthropic in ogni
  client. I token di autenticazione sono legati alla macchina d'origine e al
  suo portachiavi: non sono trasportabili. Con il login ritrovi anche le
  conversazioni cloud, che seguono l'account.
- [ ] **3. Ri-approvazioni di sicurezza.** Riconcedi nell'interfaccia: gli
  accessi alle cartelle di lavoro (in Cowork: connetti le cartelle dei
  progetti ripristinati e approva lettura/scrittura), le autorizzazioni dei
  connettori MCP e le eventuali approvazioni di computer-use. Il sistema
  operativo e l'app esigono il tuo clic: è una garanzia, non un difetto.

## Verifiche finali

- [ ] **4. Skill e istruzioni.** Apri una sessione e verifica che le skill
  ripristinate compaiano fra quelle disponibili e che le istruzioni globali
  (CLAUDE.md) siano attive; se il client le gestisce da interfaccia,
  incollale dal file ripristinato.
- [ ] **5. Ripresa del lavoro.** Apri un progetto ripristinato e chiedi a
  Claude un riepilogo da STATUS.md: se il contesto torna coerente, la
  migrazione di ambiente è completa.

Esito e anomalie vanno annotati in coda a questo file.
