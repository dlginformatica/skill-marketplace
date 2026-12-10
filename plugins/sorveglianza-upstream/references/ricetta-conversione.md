# Ricetta di conversione — da plugin di marketplace a bundle autonomi

Riferimento della **Fase 5**. Non è una ricetta teorica: è quella effettivamente
applicata il 2026-08-06 per ricavare i sette bundle `beccaria-*` dal plugin
`beccaria` 4.2.1 di Michele Loi (AGPL-3.0-only), documentata in
`README-CONVERSIONE.md` e nei sette `ATTRIBUZIONE.md`. Riapplicarla alla lettera
è ciò che rende la ricostruzione **riproducibile**: due ricostruzioni della
stessa versione upstream devono dare bundle equivalenti.

Leggila prima di ricostruire. Per l'ordine delle operazioni e la consegna vedi
`references/consegna-e-manutenzione.md`.

---

## 0. Prima di applicarla

- La licenza a monte è stata riverificata (`references/registro-e-stato.md` § 4).
- Le patch locali sono state classificate una per una in Fase 4
  (`references/patch-locali-beccaria.md`): sai quali riapplicare e quali sono
  state assorbite a monte.
- Il committente ha **confermato** la ricostruzione. Le Fasi 1-4 si fanno da
  sole; la Fase 5 no.

---

## 1. Un bundle per ogni skill upstream, con nome prefissato

Ogni skill del plugin diventa una cartella autonoma:

```
<id-upstream>-<nome-originale>/
```

Per beccaria: `verifica-fonti` → `beccaria-verifica-fonti`, e così per
`catalogo`, `skill-installer`, `adattamento-italiano`, `ecosystem-scout`,
`prova-schema`, `schemi-di-ragionamento`.

Il prefisso non è decorazione: conserva la provenienza nel nome (chi legge
l'elenco delle skill installate vede da dove viene) e previene le collisioni con
skill omonime del parco. Il campo `name` del frontmatter **coincide** con il
nome della cartella e resta uno slug valido (minuscole, cifre, trattini).

## 2. Bundle autoconsistenti

Ogni bundle deve funzionare **da solo**. Le skill sorelle sono installabili
separatamente: non ne puoi leggere i file, non le puoi invocare.

Conseguenza pratica: ciò che nel plugin era scritto in un solo posto e citato
dagli altri va **duplicato per esteso** in ogni bundle che ne ha bisogno. Nella
conversione del 2026-08-06 sono state duplicate di proposito: la politica di
stato a tre livelli, la disciplina anti-confabulazione sulle `human_picks`, le
istruzioni di onboarding della allowlist, e il file `ATTRIBUZIONE.md` (in tutti
e sette). Ogni duplicazione va dichiarata nell'`ATTRIBUZIONE.md` come voluta,
altrimenti al giro dopo qualcuno la "corregge".

## 3. Rinvii alle sorelle riscritti per nome, con degradazione dichiarata

Ogni riferimento a un file di un'altra skill (`skills/skill-installer/SKILL.md`,
`/adattamento-italiano`, "la sub-skill verifica-fonti") diventa un rinvio **per
nome di skill installata**: «chiedi al committente di attivare
`beccaria-skill-installer`».

E accanto, sempre, la **degradazione**: che cosa succede se quella skill non è
installata. La regola è che il flusso si ferma lì e lo si dice — non si simula
il passo mancante, non si finge di averlo fatto. Esempio reale, dallo Step 4 di
`beccaria-adattamento-italiano`: se `beccaria-verifica-fonti` non c'è, il
pre-flight salta, la proposta si mostra comunque e il controllo delle citazioni
resta interamente a carico dell'avvocato.

## 4. I file di supporto viaggiano con la skill che li usa

`adaptation_prompt.md` stava in `skills/catalogo/` ma è usato da
`adattamento-italiano`: nella conversione è stato spostato dentro
`beccaria-adattamento-italiano/`, e lo Step 2 legge il file locale invece del
path relativo al plugin, che non è più risolvibile.

Stessa regola per i reference: `references/allowlist.md` e
`references/freshness.md` restano dentro `beccaria-skill-installer/`.

Alla ricostruzione: se a monte compare un file di supporto nuovo, decidi **quale
skill lo usa davvero** leggendo chi lo cita, e mettilo lì. Se lo usano due
skill, va duplicato (punto 2).

## 5. Frontmatter conforme al quality gate

Chiavi di primo livello **solo** nel set consentito:
`{name, description, license, allowed-tools, compatibility, metadata}`.

- `license: AGPL-3.0-only` (per beccaria; per altri upstream, la licenza
  dichiarata a monte).
- `metadata.version: <versione derivata>` — vedi punto 7.
- `metadata.updated: <data della ricostruzione>`.
- `metadata.upstream: beccaria <versione> (Michele Loi, AGPL-3.0-only)`.
- `argument-hint`, se c'era, va **dentro `metadata`**: al primo livello è fuori
  dal set consentito e il quality gate la segnala.
- `allowed-tools` si conserva, ma **con i nomi dei tool corretti**: è una delle
  patch locali (vedi `references/patch-locali-beccaria.md`).

## 6. Description compresse entro 240 byte, con i confini

La `description` è l'unica parte iniettata in **ogni** sessione, anche quando la
skill non si attiva: è un costo fisso. Nella conversione le sette description
sono passate da 3.925 a 1.564 byte complessivi (−60%, ~674 token per sessione).

Regole della compressione:

- tetto **240 byte** per skill (il quality gate ammette fino a 1024: 240 è il
  vincolo che il committente si è dato);
- si tengono **solo i trigger reali** — le frasi che l'utente dice davvero;
- si buttano changelog, branding, giustificazioni storiche, elenchi di feature;
- si dichiarano i **confini** verso le skill del parco che collidono:
  - `beccaria-verifica-fonti` → *audit* di un testo esistente; la redazione di
    atti e pareri con verifica interna delle fonti è di **`avvocato-italia`**;
  - `beccaria-prova-schema` → registra l'esito di una prova su un fascicolo;
    «mettimi alla prova / interrogami» sono di **`grilling`**.

Se a monte la description cambia, **non si copia**: si riapplica la
compressione, e si controlla che i due confini sopra siano ancora nel testo.

## 7. Versione derivata `<upstream>-dlg.<n>`

`metadata.version` dei bundle vale `4.2.1-dlg.1`: la versione upstream da cui si
deriva, più il contatore locale. Non si spaccia mai per una release upstream.

Alla ricostruzione su una versione nuova il contatore **riparte da 1**:
4.3.0 → `4.3.0-dlg.1`. Il contatore avanza (`-dlg.2`) solo quando si rimette
mano ai bundle **senza** cambiare versione upstream.

## 8. `ATTRIBUZIONE.md` in ogni bundle

Un file per bundle, con la parte comune identica e la parte specifica diversa.
Deve contenere:

1. **Opera originale**: autore, opera di provenienza, skill di origine,
   repository, **versione upstream di riferimento**, licenza SPDX con rinvio al
   testo canonico (per AGPL: <https://www.gnu.org/licenses/agpl-3.0.txt>).
2. **Perché il testo della licenza non è incluso**: uso privato non
   ridistribuito, il rinvio è proporzionato; se il committente ridistribuisce,
   deve allegare il testo integrale.
3. **Attribuzione all'autore**: nessun riferimento all'autore è stato rimosso
   dal corpo della skill.
4. **Nota sui bollettini proprietari**: i contenuti su
   `bulletins.micheleloi.pro` sono **contenuto editoriale proprietario ©
   Michele Loi, distinto dal codice AGPL**; la licenza copre il codice della
   skill, non i contenuti che essa recupera; l'obbligo di esporre
   l'attribuzione editoriale non è derogabile. Secondo la revisione del catalogo v.3.0 il servizio dei bollettini è stato dismesso il 15 novembre 2026 [DA VERIFICARE]: la sorveglianza non usa i bollettini come fonte, legge solo manifesti e file del repository (verificato su `scripts/controlla_upstream.py` il 7 dicembre 2026).
5. **Elenco puntuale delle modifiche**, in due blocchi: patch locali applicate e
   modifiche della conversione (rinomina, frontmatter, description con i byte
   prima/dopo, rinvii riscritti, archeologia rimossa, cosa è stato conservato
   integralmente).
6. **Avvertenza sugli aggiornamenti**: i bundle non ricevono più gli
   aggiornamenti upstream; le novità vanno riapplicate — cioè esattamente il
   lavoro che fa questa skill.

Alla ricostruzione l'`ATTRIBUZIONE.md` non si riscrive da zero: si **aggiunge un
blocco** datato con le modifiche del nuovo giro, conservando la storia.

## 9. Si rimuove solo l'archeologia di processo

Si toglie ciò che documenta **come si è arrivati** alla regola, non la regola:
identificativi di ratifica interni, cronologie di revisione ("doctrine 3.3.0 →
4.0.0", "REV2 cascade refactor"), note empiriche datate, rationale storici,
riferimenti a decision log di terzi.

**Resta tutto il resto**: flussi operativi, tabelle, formati di rapporto,
divieti, semantica dei marcatori, sezioni "Cosa NON fai", tono. Nella
conversione ogni `ATTRIBUZIONE.md` elenca sia ciò che è stato rimosso sia ciò
che è stato *conservato integralmente*: quel secondo elenco è la prova che la
sottrazione è stata mirata, e va rifatto a ogni ricostruzione.

Criterio operativo in caso di dubbio: se togliendo una riga cambia **quello che
la skill fa**, la riga resta.

## 10. Quality gate prima di consegnare

`release_check.py` su ogni cartella, esito atteso **OK senza errori né
warning**. Nessun bundle si consegna se non passa. Vedi
`references/consegna-e-manutenzione.md`.
