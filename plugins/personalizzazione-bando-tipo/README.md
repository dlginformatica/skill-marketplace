# Skill — Personalizzazione Bandi Tipo ANAC

**Versione**: 1.1.2 (2026-08-06)  
**Autore**: Redazione interna  

## Descrizione

Skill wizard-guidata per la personalizzazione dei Bandi Tipo ANAC sulle esigenze specifiche della stazione appaltante. La skill accompagna l'utente attraverso 12 fasi strutturate, ciascuna con checkpoint bloccanti e checklist operative, fino alla redazione del disciplinare personalizzato. Al termine, una **commissione simulata di 5 esperti** (Presidente ANAC, Avvocato amministrativista, RUP senior, Dirigente tecnico-economico, Auditor Corte dei Conti) valuta il documento e produce un certificato di conformità.

## Caratteristiche principali

- **Wizard rigido** con 12 fasi sequenziali
- **Checkpoint bloccanti** dopo ciascuna fase
- **Checklist master** a 30 voci per la pre-redazione
- **Motivazione rafforzata** per ogni deroga al bando tipo
- **Redazione automatica** di disciplinare, determina a contrarre, allegati
- **Commissione multi-esperto** con 5 personas professionali distinte
- **Ciclo iterativo di correzione** post-verifica
- **Certificato di conformità finale** con validità 6 mesi

## Struttura della Skill

```
skill-personalizzazione-bando-tipo/
├── SKILL.md                            (file principale con logica wizard e commissione)
├── README.md                           (questo file)
├── reference/                          (documentazione di riferimento)
│   ├── BT1_2023_struttura.md
│   ├── BT2_2026_struttura.md
│   ├── BT3_2018_struttura.md
│   ├── codice_appalti_mappa.md
│   └── giurisprudenza_rilevante.md
├── templates/                          (template di documenti)
│   ├── BT1_disciplinare_template.md
│   └── determina_contrarre_template.md
├── checklists/                         (checklist operative)
│   ├── completezza_pre_redazione.md
│   └── conformita_post_redazione.md
└── commission/                         (materiali della commissione)
    ├── personas_esperti.md
    ├── report_esperto_template.md
    ├── verbale_collegiale_template.md
    └── certificato_conformita_template.md
```

## Installazione

- **claude.ai e Cowork**: caricare il pacchetto `personalizzazione-bando-tipo.skill` da Impostazioni → Capacità → Skill. Una skill non può installare sé stessa né altre skill: il pacchetto si consegna e lo salva l'utente.
- **Claude Code**: copiare la cartella `personalizzazione-bando-tipo/` nella cartella skill del progetto (`.claude/skills/`) o dell'utente.

Dopo il caricamento chiedere alla skill «che versione sei?»: deve riportare la riga d'identità del pacchetto.

## Attivazione

La skill si attiva quando l'utente fa riferimento a:
- "personalizzazione bando tipo"
- "redazione disciplinare"
- "adattamento BT1/2023"
- "compilazione bando tipo ANAC"
- "wizard per disciplinare di gara"
- "generazione bando su misura"
- "conversione bando tipo in disciplinare operativo"

Oppure carica documentazione relativa a bandi tipo o a procedure di gara sopra soglia.

## Flusso di lavoro tipico

1. **Attivazione**: l'utente inizia con una richiesta pertinente
2. **Benvenuto**: la skill presenta il processo a 12 fasi
3. **Raccolta dati** (Fasi 1-9): wizard interattivo con checkpoint
4. **Verifica completezza** (Fase 10): checklist master a 30 voci
5. **Redazione** (Fase 11): generazione del disciplinare e degli allegati
6. **Commissione di verifica** (Fase 12): 5 report individuali + verbale collegiale + certificato
7. **Eventuale ciclo di correzione**: se emergono criticità bloccanti

## Output finale

L'utente riceve un pacchetto strutturato contenente:

1. Disciplinare personalizzato (Word + PDF)
2. Determina a contrarre
3. Schema contratto
4. Capitolato speciale
5. Domanda di partecipazione tipo
6. DGUE compilabile
7. Allegati specifici (DUVRI, elenco personale, ecc.)
8. Log di personalizzazione con tracciamento delle scelte
9. 5 report degli esperti
10. Verbale collegiale della commissione
11. Piano di correzione (se applicabile)
12. Certificato di conformità

## Riferimenti normativi

- D.Lgs. 31 marzo 2023, n. 36 (Codice dei contratti pubblici)
- D.Lgs. 31 dicembre 2024, n. 209 (Correttivo)
- Delibera ANAC n. 365 del 16 settembre 2025 (Bando Tipo n. 1/2023 aggiornato)
- Delibera ANAC n. 334 del 30 luglio 2025 (regolamento qualificazione stazioni appaltanti)
- Delibera ANAC n. 43 del 24 gennaio 2024 (Domanda partecipazione tipo)
- Delibera ANAC n. 349 del 17 luglio 2024 (Contratto Tipo EPC)
- Delibera ANAC n. 153 del 15 aprile 2026 (Bando tipo n. 2/2026 — servizi di architettura e ingegneria sopra soglia, OEPV)
- Bando Tipo n. 3/2018 (SIA sotto soglia UE, da adattare al D.Lgs. 36/2023)

## Aggiornamenti

La skill è aggiornata al mese di aprile 2026. Per aggiornamenti successivi (nuove delibere ANAC, correttivi, pronunce giurisprudenziali rilevanti), consultare:

- Portale ANAC: https://www.anticorruzione.it
- Gazzetta Ufficiale Serie Generale
- Servizio Contratti Pubblici MIT: https://www.serviziocontrattipubblici.it

## Licenza e uso

Licenza: proprietaria — Gaetano Giarrusso, uso professionale (dichiarata nel frontmatter dalla 1.5.0, come nelle altre skill del gruppo appalti e ANAC).

Questa skill è fornita come strumento operativo di supporto. Non sostituisce la valutazione tecnico-giuridica di professionisti qualificati né l'approvazione formale della stazione appaltante. Il certificato di conformità ha valore di parere consultivo e non impegna la responsabilità dell'autore.

## Integrazione con altre skill

La skill si integra con:
- `docx` per la generazione dei documenti Word
- `pdf` per la lettura di allegati e la conversione in PDF
- `autovalutazione-stazione-appaltante` per la verifica di qualificazione
- `vigilanza-anac` per approfondimenti di compliance ANAC
- `avvocato-italia` per analisi giuridiche specialistiche
- `consip-appalto-specifico` per affidamenti derivati da convenzioni CONSIP

## Cronologia delle versioni

**v1.1.2 (2026-08-06)** — Patch dati verificati (Ciclo A, fact sheet 2026-08-06): completata la sezione J.2 del repertorio giurisprudenziale (file troncato, chiusura ricostruita e marcata 🟡); stato del Bando tipo n. 2 unificato ovunque alla denominazione corretta «Bando tipo n. 2/2026», approvato in via definitiva con delibera ANAC n. 153 del 15 aprile 2026 (rimosso il regime transitorio con BT3/2018 in matrice F1; fino alla creazione del template nativo, F11 adatta la struttura del BT1); delibera ANAC n. 334 unificata a «n. 334 del 30 luglio 2025 (regolamento qualificazione stazioni appaltanti)»; regime di pubblicità legale aggiornato al quadro digitale vigente dal 1/1/2024 (BDNCP, TED via BDNCP, sito istituzionale SA; nessuna GURI né quotidiani — artt. 27, 84-85 D.Lgs. 36/2023, delibera ANAC 263/2023) in F6 e nel template di determina; soglie UE aggiornate al biennio 2026-2027 (Reg. UE 2025/2152: lavori 5.404.000; forniture/servizi 140.000 centrali / 216.000 sub-centrali) con avvertenza di riverifica biennale; regola decisionale F12 riscritta in forma univoca (pesi 25/25/20/15/15 rimossi perché mai utilizzati); regola unica F10→F11 (30/30 voci chiuse, max 2 con 🟡 motivato) identica in SKILL.md e checklist; aggiunti alla lista file §4 i template `commission/report_esperto_template.md` e `commission/certificato_conformita_template.md`; README riordinato (header, changelog, riferimento skill `avvocato-italia`).

**v1.1 (2026-06-11)** — Bonifica del repertorio giurisprudenziale (stati di verifica 🟢/🟡/⚪, espunti gli estremi non attendibili); nuove Regole di integrità delle fonti con Documento di check delle fonti (DCF) a doppia passata nel pacchetto di output; verifica di vigenza obbligatoria in Fase 2; tabella di qualificazione della Fase 3 allineata al quadro post-correttivo con avvertenza di verifica; gestione dichiarata dei template mancanti (BT2/BT3/EPC/PPP) in Fase 11; routing aggiornato verso la skill avvocato-italia; stato del bando tipo servizi di ingegneria aggiornato (approvato con delibera ANAC n. 153/2026; la denominazione «BT2/2025» allora in uso e' oggi superata dalla forma corretta «Bando tipo n. 2/2026»); metadata di versione nel frontmatter.

**v1.0 (aprile 2026)** — Prima versione.

## Supporto

Per segnalazioni, richieste di aggiornamento, ampliamenti rivolgersi al referente interno del progetto.

---

**Fine README**
