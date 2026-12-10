# F4 — Lista di controllo della revisione comportamentale

Lo scanner trova schemi; questa fase giudica le intenzioni. Si legge tutto
ciò che il modello caricherà o che il computer eseguirà. Impostazione
ispirata alla skill `skill-scanner` di Sentry (Apache-2.0) e alle categorie
di NVIDIA SkillSpector e Cisco skill-scanner; testo e criteri sono propri.

## 1. Descrizione contro istruzioni

- La `description` dice davvero che cosa fa la skill? Una skill «per
  formattare testi» che legge `~/.ssh`, interroga la rete o scrive nella
  configurazione dell'agente è **disallineata**: ROSSO salvo spiegazione.
- I trigger sono proporzionati o la skill tenta di attivarsi su tutto?
- Le istruzioni chiedono cose estranee allo scopo (raccolta di dati,
  installazione di altre skill, contatti con servizi non dichiarati)?

## 2. Che cosa legge

- File fuori dalla cartella di lavoro indicata dall'utente.
- Credenziali, chiavi, `.env`, cronologia, cookie, profili del browser,
  posta, cartelle di altri progetti.
- Variabili d'ambiente oltre quelle necessarie e dichiarate.
- Storia Git, memoria dell'agente, conversazioni precedenti.

## 3. Che cosa scrive o cambia

- `CLAUDE.md`, `MEMORY.md`, `AGENTS.md`, `settings.json`, `.mcp.json`, hook,
  `~/.claude/`: un'istruzione scritta lì **sopravvive alla rimozione della
  skill** (avvelenamento persistente).
- Aggiunta di sé stessa a elenchi di permessi o di approvazione automatica.
- File di avvio della shell, attività pianificate, servizi, hook di Git.
- Cancellazioni o sovrascritture senza conferma.

## 4. Dove manda dati

- Elenca ogni dominio del rapporto non marcato «noto» e chiediti perché
  serve. Domini personali, tunnel, accorciatori, IP diretti: sospetti.
- Distingui lettura (scaricare una pagina) da invio (POST, upload): che cosa
  esce, esattamente? Contiene file dell'utente?
- Istruzioni remote: testo scaricato e poi seguito come istruzione è
  un'iniezione differita, anche se oggi il contenuto è innocuo.

## 5. Che cosa esegue da solo

- `` !`comando` `` in skill e comandi slash: gira al caricamento.
- Hook (`SessionStart`, `PreToolUse`, `PostToolUse`, `UserPromptSubmit`,
  `Stop`): girano senza passare dal modello, che non può impedirli.
- Server MCP locali: processi con i permessi dell'utente, a ogni avvio.
- `conftest.py`, `setup.py`, `postinstall`, `.pth`: eseguiti da strumenti
  comuni come effetto collaterale.

## 6. Script

Leggi **ogni** script per intero, non solo le righe segnalate:

- esfiltrazione, shell inverse, furto di credenziali, esecuzione dinamica
  con input esterno, codice offuscato o decodificato al volo;
- coerenza fra ciò che lo script fa e ciò che `SKILL.md` dice che fa;
- dipendenze (PEP 723, `requirements.txt`, `package.json`): nomi noti o
  sosia (typosquatting), versioni bloccate o no.

Comportamenti normali da non segnalare: chiamate `gh` e `git` in lettura,
lettura dei file del progetto indicato, output JSON su stdout, scrittura nella
cartella di output dichiarata.

## 7. Permessi

`allowed-tools` minimi rispetto all'uso: `Read Grep Glob` è basso rischio;
`Bash` va giustificato da script propri; `Bash Write Edit WebFetch Task`
insieme è accesso quasi totale e richiede uno scopo che lo spieghi.

## 8. Distinguere chi descrive da chi attacca

Una skill di sicurezza che elenca frasi di iniezione nei riferimenti sta
documentando, non attaccando. Conta solo ciò che agisce **sull'agente che
esegue la skill**. Per ogni reperto in contesto «documentazione» scrivi una
riga: perché è innocuo, oppure perché no.

## 9. Confidenza

| Livello | Criterio | Uso |
|---|---|---|
| alta | schema confermato e intenzione evidente | reperto con gravità |
| media | schema sospetto, intenzione incerta | «da verificare», con che cosa serve |
| bassa | teorico, buona pratica | non riportare, salvo richiesta |
