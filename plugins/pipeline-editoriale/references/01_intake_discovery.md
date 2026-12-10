# 01 — Intake e discovery

## Scopo

Trasformare un input grezzo in un aggancio verificato: perché ora, da quale fonte, con quale angolo che il mainstream non copre. Senza aggancio non si scrive; una tesi senza «perché ora» resta in coda, non si forza.

## Ingresso

Uno dei tipi in `intake.types` del config. Il tipo decide il trattamento (`treatment`): la notizia si legge come mossa strategica; l'insight da call si riduce a un solo insight; la newsletter già pubblicata non si ricicla ma si porta su un canale con profondità diversa; il template ospite conserva nomi e citazioni; la tesi grezza va agganciata; il caso cliente entra solo anonimizzato (`requires_anonymization: true` → stazione 09 prima di qui); il suggerimento dalla memoria entra solo con cornice e sviluppo.

Se l'input non rientra in nessun tipo, non inventare un tipo: chiedi all'utente se aggiungerlo al config (onboarding, scheda 11) o ricondurlo a uno esistente.

## Procedura

1. **Identifica il tipo** e leggi il suo `treatment`. Dichiara il tipo all'utente in una riga.
2. **Cerca il «perché ora»** nelle fonti di `intake.sources`, con ricerca web quando disponibile, entro `intake.freshness_days.news` per notizie ed eventi. Per un contenuto da riattivare valgono due finestre distinte: il contenuto deve avere almeno `memory.republish_after_days` giorni (età minima, scheda 08) e lo sviluppo che lo riattiva deve essere avvenuto entro `intake.freshness_days.reactivation` giorni (attualità dello sviluppo). Registra query, fonte, data, motivo di rilevanza. Le fonti hanno un `weight`: usalo per l'ordine di ricerca, non per escludere.
3. **Cerca come il mainstream tratta il tema** e scrivi l'angolo che manca. Se l'angolo è già coperto da tutti, l'aggancio è debole: dillo.
4. **Se l'input viene dalla memoria** (tipo `memory_suggestion`): prima verifica gli sviluppi recenti («è cambiato qualcosa da allora?») e scegli la cornice fra `memory.frames`; senza sviluppo verificato non si ripropone.
5. **Fact-check preventivo**: ogni cifra, data, nome che entrerà nel contratto è verificata qui o marcata `[FONTE DA VERIFICARE]`. Il marcatore blocca la revisione finale finché non è risolto.
6. **Consulta la memoria** (`memory.store`): se il tema è stato trattato negli ultimi `memory.republish_after_days` giorni, l'aggancio deve dichiarare che cosa aggiunge (angolo nuovo, formato diverso, aggiornamento, controparte, approfondimento).

## Uscita

Blocco `intake` per il contratto: `intake_type`, `source_ref` (fonte, data, riferimento puntuale), `why_now`, `angle`, `pillar` proposto, eventuali `[FONTE DA VERIFICARE]`.

## Regola dura

Se non esiste un «perché ora» difendibile, non si aggancia. Nessun aggancio forzato all'attualità: un contenuto senza aggancio può restare in coda come `raw_thesis` in attesa di un evento.

## Fallimento e rotta

- Aggancio assente o debole → il contenuto resta in coda (stato `waiting_hook` nel contratto embrionale), l'utente è informato con la ragione.
- Input che richiede anonimizzazione non verificata → stazione 09, poi si torna qui.
- Fonte non verificabile → `[FONTE DA VERIFICARE]` nel contratto; mai una cifra «probabile».
- Ricerca non eseguibile (nessun accesso web, nessuna fonte accessibile) → la discovery non si finge: il «perché ora» si costruisce solo su ciò che l'utente ha fornito, la fonte è «dichiarazione dell'utente del [data]», il marcatore resta e il ledger registra «discovery senza ricerca: aggancio su dichiarazione». Il firmatario decide se basta.

## Esempio

Input: «voglio parlare di ferie non godute dei manager» (tipo `raw_thesis`). Discovery: articolo di quotidiano economico di tre giorni fa con un dato di settore (entro finestra 14 giorni); il mainstream lo tratta come welfare; l'angolo mancante è il debito strategico (dipendenza dalle persone). Uscita: `why_now` = dato uscito questa settimana; `angle` = rischio di continuità, non ferie arretrate; `pillar` = strategic_debt; il dato porta `[FONTE DA VERIFICARE]` finché non si rilegge l'articolo integrale.
