# fiscalprompt — guida all'installazione

Pacchetto preparato per il corso «Claude allo Studio» il 18/11/2026. Autore della skill: **Gaetano Giarrusso**.

## Che cosa fa

Assistente fiscale-tributario: ricerca normativa e di prassi con fonti verificate, analisi di atti, bozze di pareri e ricorsi, scadenze, libreria di prompt per 10 aree, mappa della riforma fiscale e protocollo di verifica finale.

Lezioni del corso in cui si usa: 4, 20, 21, 22, 23.

## Dipendenze

**Altre skill da installare prima**
- nessuna

**Server MCP, connettori o estensioni**
- nessuna

**Librerie Python** 
- nessuna

**Programmi di sistema**
- nessuna

**Siti che la skill deve poter raggiungere**
- normattiva.it, def.finanze.it, agenziaentrate.gov.it e gazzettaufficiale.it, se la ricerca web è attiva

## Installazione

### A. Nell'app Claude (web, desktop, mobile)
1. Apri **Impostazioni → Funzionalità** e verifica che sia attiva l'esecuzione del codice con creazione di file: senza di essa la sezione delle skill non compare.
2. Apri **Personalizza → Skill**, premi **+**, poi **Crea skill → Carica una skill**.
3. Scegli il file `01-fiscalprompt.zip` della cartella `pacchetti/`, **senza decomprimerlo**, e conferma.
4. Controlla che l'interruttore accanto al nome sia acceso.
6. Se il tuo piano limita l'accesso di rete dell'ambiente di esecuzione, aggiungi i domini elencati sopra tra quelli consentiti, oppure chiedi all'amministratore dell'organizzazione di farlo (piani Team ed Enterprise).

### B. Piani Team ed Enterprise
Le impostazioni «Skill» ed «Esecuzione del codice» possono essere controllate dall'amministratore. Se non le vedi, chiedi a chi gestisce gli account dello studio di abilitarle; l'amministratore può anche caricare la skill per tutta l'organizzazione.

### C. Claude Code o app desktop con cartella locale
Copia la cartella `fiscalprompt/` della directory `sorgenti/` in `~/.claude/skills/` (Windows: `%USERPROFILE%\.claude\skills\`). Poi esegui dalla cartella del corso lo script `installa-skill.ps1` (Windows) o `installa-skill.sh` (macOS e Linux), che copia tutte le skill e installa le librerie Python necessarie.

## Prova di funzionamento

Apri una nuova conversazione e scrivi:

> Un cliente ha ricevuto un avviso di accertamento notificato il 10 luglio 2026: entro quando possiamo presentare ricorso? Indica la norma, il calcolo e le verifiche da fare.

Se la risposta segue il metodo della skill (e cita le fonti con la verifica), l'installazione è riuscita. Se Claude non sembra usarla, scrivi all'inizio della richiesta «Usa la skill fiscalprompt».

## Licenza e attribuzione

Opera dell'autore del corso, messa a disposizione per il libero uso didattico nell'ambito di «Claude allo Studio».

Avvertenza: la skill è uno strumento di supporto all'attività professionale. Ogni risultato va verificato e validato dal professionista che lo firma.
