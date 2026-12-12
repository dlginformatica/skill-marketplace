# corso-portale-autoformazione — § 1 — Parametri del corso

> Parte del riferimento della skill `corso-portale-autoformazione`. I rinvii «§ N» puntano alle sezioni elencate nell'indice di `SKILL.md`, che indica in quale file si trova ciascuna. Il contenuto è quello del `SKILL.md` unico fino alla versione senza numero (novembre 2026), diviso senza modifiche di merito nella 2.0.0.

## 1. Parametri del corso

### 1.1 Come si fissano

1. All'avvio leggere il messaggio dell'utente e i documenti del progetto. Dai documenti si ricavano, tra l'altro, le sigle già usate nel portale (`claude/portale-autoformazione/`), che non vanno riprese.
2. Proporre un `parametri.json` compilato con i valori ricavati e, per il resto, con i valori predefiniti qui sotto.
3. Chiedere conferma con AskUserQuestion, al massimo quattro domande per giro. Si chiede solo ciò che cambia davvero il corso (identità, numero di lezioni, comitato di revisione, deliverable). Il resto si dichiara come default.
   - **Proposta della modalità di lavoro.** Il primo giro contiene sempre la domanda «Come vuoi che lavori su questo corso?», con le quattro modalità del § 2.2 come opzioni, ciascuna descritta in una riga. L'opzione raccomandata va per prima: `differita` per un corso nuovo o una riverifica completa, `presidiata` per correzioni puntuali o quando l'oggetto del corso è ancora incerto, `minima` se l'utente ha detto di avere poco tempo.
   - **Proposta del profilo di agenti.** Nello stesso giro si chiede «Quanta fretta e quanti token?», con i quattro profili del § 2.3 come opzioni, ciascuno con una riga su numero di agenti, velocità attesa e consumo relativo. Raccomandato: `bilanciato`; `rapido` se l'utente ha fretta; `economico` per correzioni puntuali o se l'utente vuole limitare il consumo. Se l'utente indica un tetto di token, si scrive in `budget_token`.
   - Se la modalità scelta non è `presidiata`, nello stesso giro o nel successivo si chiede, a scelta multipla, quali azioni autorizzare in anticipo tra i `consensi_preventivi` pertinenti al corso (ad esempio i crediti di sintesi solo se audio o video sono a livello maggiore di 0). Le voci `sempre_esclusi` si elencano nella descrizione della domanda come non autorizzabili.
   - **Postura nella ripresa di un corso.** Quando si riprende un corso già rilasciato per una revisione, il primo giro contiene sempre la domanda se mantenere la postura sull'impostazione corrente o modificarla (§ 6.4, «Postura a ogni revisione»).
   - **Licenza del corso.** Nei primi giri, e alla ripresa di un corso la cui scheda non ha il campo `distribuzione`, si chiede sempre se il corso sarà gratuito o richiederà una licenza (§ 6.5). Non c'è un valore predefinito.
   - **Copia su Google Drive.** In uno dei primi giri si chiedono sempre, con AskUserQuestion, l'**account Google** e il **percorso** della copia su Drive (§ 8.1). Prima di chiedere si elencano i dischi di Google Drive per desktop con `Get-PSDrive -PSProvider FileSystem` (Windows-MCP): la descrizione di ogni disco riporta l'account, e gli account trovati diventano le opzioni della domanda, con la lettera accanto (per esempio «account aziendale (I:)», «account personale (G:)»). Il percorso proposto è `<lettera>:\Il mio Drive\<cartella del corso>`, modificabile dall'utente; se l'account scelto non è montato si dice e si chiede come procedere, senza ripiegare su un altro account. Account e percorso si scrivono in `copie_esterne.gdrive` (campi `account` e `percorso`) e in BRIEF. Non si assume mai un account o un disco per analogia con un altro corso: per al30 la copia è finita per errore su G:, l'account gmail, invece che sull'account aziendale. Anche quando si riprende un corso esistente che non ha `account` in `copie_esterne.gdrive`, la domanda si pone prima della prima copia.
   - **Copia su GitHub.** Nello stesso giro si chiede sempre, con AskUserQuestion, a quale **utente o organizzazione GitHub** farà riferimento il repository del corso (§ 8.1). Le opzioni sono gli account già usati da altri corsi, indicati come proposta e mai scelti d'ufficio, più l'account con cui il browser integrato risulta collegato a github.com, letto aprendo la pagina e mai dedotto; l'utente può scriverne un altro. Il nome del repository proposto è quello della cartella del corso. Nello stesso giro si chiedono anche la **visibilità** (privata, raccomandata, o pubblica) e il **ramo** (per default `main`); l'utente può anche scegliere di non avere la copia su GitHub per quel corso. Proprietario, nome, visibilità, ramo e scelta si scrivono in `copie_esterne.github` (campi `proprietario`, `repository`, `visibilita`, `ramo`, `attiva`) e in BRIEF. Lo stesso repository va nella scheda del portale, campo `repository` (`{"proprietario", "repository", "url"}`), così il portale registra da dove viene il corso (§ 6.4). Un cambio di repository a corso avviato è una decisione registrata in `DECISIONI.md`: il repository vecchio non si cancella e non si rinomina senza il consenso dell'utente.
   - **Connessione a GitHub.** Subito dopo si chiede all'utente di collegare quell'account, e lo si verifica prima di qualunque copia:
     1. nel browser integrato si apre github.com: se non è collegato all'account scelto, si chiede all'utente di entrare lui con quell'account; le credenziali non si chiedono in chat e non si scrivono da nessuna parte;
     2. si chiede all'utente di autorizzare l'accesso di Claude a quell'utente o organizzazione (collegamento GitHub di claude.ai e installazione dell'app GitHub sull'account o sull'organizzazione scelti, se non c'è già);
     3. la connessione è verificata quando la pagina di github.com mostra l'account scelto e `add_repo` con accesso push sul repository risponde senza errori di autorizzazione; se `add_repo` rifiuta, se ne riporta all'utente il motivo testuale e il rimedio indicato, e non si ripiega su un altro account.
     L'esito della verifica, con data, va in BRIEF. La domanda e la verifica si ripetono quando si riprende un corso che non ha `proprietario` in `copie_esterne.github`, e la verifica a ogni release, perché il collegamento del browser o l'autorizzazione possono essere cambiati.
   - Modalità, profilo e consensi si scrivono in `parametri.json` (sezioni `presidio` e `agenti`) e in BRIEF.
   - Le due domande si ripropongono, una sola volta, quando si riprende un corso esistente senza quelle sezioni; la domanda sulla modalità anche quando l'utente annuncia che si assenta («torno più tardi», «vado in riunione»). Non si pongono se l'utente ha già dato la risposta nel messaggio, né in un'attività pianificata, che usa i valori scritti nel suo testo o, in mancanza, `differita` e `bilanciato`.
4. Salvare `progetto/parametri.json` e riportarlo nella sezione «Parametri» di BRIEF.
5. Ogni modifica successiva è una decisione registrata (`DECISIONI.md`, con data e motivo) e aggiorna `parametri.json`. Le lezioni già rilasciate si riallineano solo se il parametro cambiato le riguarda; l'operazione si dichiara nel CHANGELOG.
6. In fase di cantiere si installa il modello parametrico:
   - copiare `03_sorgenti\corso` di al30 nella cartella del corso nuovo, senza `lezioni/`, `monografie/`, `qualita/`, `md/` e `materiali/`;
   - dalla radice del corso nuovo lanciare `python3 <_modello-corsi>/tools/applica-modello.py <_modello-corsi>`. Lo script copia il validatore parametrico, `bin/` e `parametri.json`, e corregge in `build.mjs` il controllo delle lezioni pronte, che ora legge `pronta_validatore`;
   - compilare `parametri.json` e rilanciare lo script, che elenca i file contenenti ancora titolo o sigla di al30, da adattare a mano;
   - il validatore e `bin/rev.py` leggono soglie, comitato e controlli personalizzati direttamente da `parametri.json`, senza modifiche al codice;
   - `applica-modello.py` copia gli strumenti del modello e lancia `tools/configura.py`, che applica ai file del motore identità, committente, classificazione, numero di lezioni, monografie e slide, moduli (da `assets/programma.js`), date, scheda del portale, e toglie da `materiali.html` i volumi disattivati. Si rilancia a ogni cambio di parametri; corregge anche i file ricopiati da al30;
   - a mano restano `assets/programma.js`, `index.html` e i documenti del corso (BRIEF, README, LEGGIMI), che si scrivono per il corso nuovo;
   - interfaccia in un'altra lingua: `configura.py --interfaccia estrai <lingua>`, traduzione dei valori in `progetto/interfaccia-<lingua>.json` (le voci che non sono testo restano vuote), poi `configura.py --interfaccia applica <lingua>`.

### 1.2 Identità

| Parametro | Default | Note |
|---|---|---|
| `titolo` | — | «<Oggetto> in N lezioni[: sottotitolo]» |
| `titolo_breve`, `sottotitolo` | ricavati dal titolo | usati in pagine, piedi e materiali |
| `chiave_progresso` | sigla + `corso` | chiave nel browser; unica nel portale (`catalogo.py` la controlla) |
| `versione_corrente`, `prossima_revisione` | 1.0.0, data di verifica + ciclo | scheda del portale e MANIFEST |
| `lingua_interfaccia` | it | scritte fisse del motore (§ 1.1 punto 6) |
| `sigla` | 2 lettere + N | unica nel portale |
| `oggetto` | — | prodotto o tema, identificato con certezza (repository, autore, licenza, versione) |
| `pubblico` | personale PA, da zero | uno o più profili, che orientano esempi e laboratorio |
| `area` | PFI-IA | PFI-DATI, PFI-SIC… |
| `classificazione` | PUBBLICO | USO INTERNO se il corso cita strumenti o materiali interni |
| `livello` | da zero | da zero, intermedio, avanzato |
| `durata_giorni` | 180 | durata d'iscrizione sul portale |
| `lingua` | italiano | — |
| `cartella` | `D:\Claude\Claude.corsi.pfi\<sigla>.corso.<nome>.in.N.lezioni` | nome `<sigla>.<titolo con i punti al posto degli spazi>`, per esempio `al30.corso.ai.locale.in.30.lezioni` (regola dal 07/12/2026; i corsi migrati aggiornano `cartella` e `destinazione` alla release successiva) |
| `versione_iniziale` | 1.0.0 | — |
| `ciclo_revisione_mesi` | 3 | fissa `prossima_revisione` |

Sezione `committente`: `nome`, `autori`, `autori_documenti`, `autori_con`, `crediti`, `licenza`, `copyright`, `riga_ai`, `marchi`. Default: i testi del § 0. La riga sull'uso dell'intelligenza artificiale non si toglie: si adatta solo il testo se il committente lo chiede.

Sezione `portale`: `note` della scheda, `campi_extra` (campi aggiunti) e `campi_esclusi`; dalla release 11.0 anche `autori`, `postura` e `contorno`, che finiscono nella scheda del portale (§ 6.4).

### 1.3 Struttura

| Parametro | Default | Ammessi |
|---|---|---|
| `n_lezioni` | 30 | 10–60 |
| `n_moduli` | 8 | 4–10, ciascuno con due colori |
| `monografie` | 10 (A–J) | 0–12 sigle qualsiasi; lunghezza minima da `soglie.monografia.parole_corpo` (al30: 3500) |
| `strumenti` | 5 (S1–S5) | 0–8 calcolatori o generatori interattivi |
| `appendici` | 0 | catalogo dei progetti, integrazioni, normativa… |
| `progetto_finale` | sì | l'ultima lezione integra il corso in un caso reale |

### 1.4 Dimensionamento di ogni lezione (`soglie.lezione` in `parametri.json`)

I nomi sono quelli del file e i valori predefiniti sono quelli di al30, che il validatore parametrico riproduce. La colonna «Controllo» indica il codice del catalogo che usa la soglia.

| Soglia | al30 | Controllo |
|---|---|---|
| `aggancio_caratteri`, `prerequisiti` | 250, 1 | S1 |
| `obiettivi`, `livelli_bloom` | 5, 3 | S2 |
| `figure`, `figure_animate` | 3 (4 nelle monografie), 1 | S3 |
| `riquadri`, `analogie` | 4, 1 | S4 |
| `esercizi`, `tipi_esercizio` | 5, 4 | S5 |
| `abbina_coppie`, `ordina_elementi` | 4, 4 | K1 |
| `passi_lab` | 6, ciascuno con verifica | S6 |
| `flashcard` | 14 | S7 |
| `quiz`, `opzioni_quiz`, `spiegazione_caratteri` | 10, 4, 40 | S8 |
| `riepilogo`, `extra` | 6, 3 | S9, K9 |
| `media_parole_frase`, `parole_frase_lunga`, `frasi_lunghe_max` | 26, 45, 2 | S10 |
| `versioni` | 1, con data e URL | Y1 |
| `terminali` | 2 (0 nei corsi non tecnici) | Y2 |
| `tabelle` | 2 | Y5 |
| `errori` | 6 | Y6 |
| `fonti`, `fonti_ufficiali`, `nota_fonte_caratteri` | 5, 4, 20 | Y10, P8 |
| `calcolatori` | 1 | K2 |
| `esempi_codice` | 1 | K4 |
| `contesto` | temi che ogni lezione deve toccare (al30: harness, agenti); lista vuota = controllo non applicato | K5 |
| `limiti` | 2 riquadri su limiti e rischi | K6 |
| `video` | 1 in italiano, con data | K9, K10 |
| `ripasso` | 3 domande su lezioni precedenti | P3 |
| `domande_alte` | 3 domande su obiettivi da «applicare» in su | P2 |
| `sezioni`, `blocchi_per_sezione` | 5, 3 | P4 |
| `parole_corpo` | 2200 (3500 nelle monografie) | P5 |
| `quota_corretta_piu_lunga`, `posizioni_corrette` | 0,5, 3 | P6 |
| `esclamativi_max` | 1 | P9 |
| `glossario` | 10 voci, tutte richiamate | P10 |
| `grafici` | 0 in al30; consigliati 1–2 per lezione | V1 |
| `immagini`, `foto_o_schermate` | 0 in al30; consigliate 1–2, di cui almeno una schermata nei corsi su software | V3 |
| `alt_caratteri` | 40 | V4 |
| `media_max_kb`, `lato_max_px`, `formati_immagine` | 300, 1920, webp/png/jpg/svg | V6 |

Regole:
- `minimi_portale` (quiz 8, flashcard 10) vale sempre: il validatore non scende mai sotto questi valori, qualunque cosa dica `soglie`.
- `soglie.monografia` contiene solo le soglie diverse da quelle della lezione; le altre si ereditano.
- Le liste usate dai controlli sono anch'esse in `parametri.json` (`liste`): livelli di Bloom, domini ufficiali, comandi ammessi, termini obsoleti e contesto storico, frasi vietate, schema dei segreti e delle denominazioni vietate, affermazioni assolute.
- **Registro** (sezione `registro`): il profilo scelto sovrascrive le soglie di leggibilità S10 e P9. Profili: `sobrio_didattico` (al30: frasi medie fino a 26 parole), `divulgativo` (20), `ragazzi` (16, seconda persona, esempi della loro vita), `tecnico_avanzato` (28). I divieti di stile della skill valgono per tutti.
- **Tipi di domanda** (sezione `quiz`): `singola` (4 opzioni), `vf` (vero o falso, 2 opzioni), `combinata` (opzioni che combinano affermazioni, una sola corretta), `caso` (scenario nel testo della domanda). Tutti usano il campo `ok` e funzionano con il motore attuale; il tipo si scrive nel campo `tipo` della domanda. `quota_min_singola` (al30 0,5) fissa la quota minima di domande a scelta singola; P6 non conta le vero o falso.

### 1.5 Comitato di revisione (loop di verifica)

Sezione `revisione` di `parametri.json`:

| Parametro | al30 | Note |
|---|---|---|
| `revisori` | 4: studente da zero, sistemista, sviluppatore di harness agentici, professore universitario | da 3 a 7 |
| `controlli_personalizzati` | nessuno | controlli aggiunti senza codice, assegnati a un revisore |
| `soglia_validatore` | 100 | punteggio minimo di ogni revisore = 100 × controlli superati ÷ controlli assegnati |
| `soglia_uscita_qualitativa` | 10 | voto minimo, da 1 a 10, di ogni parametro qualitativo; non si abbassa sotto 9 senza decisione registrata |
| `giri_massimi` | 5 | oltre questo numero `bin/rev.py` rifiuta la registrazione: si apre un blocker con i rilievi residui |
| `revisore_indipendente` | no | sì per contenuti normativi, di sicurezza o destinati all'esterno: un agente separato, senza il contesto di scrittura, rilegge la lezione; il suo esito si registra a parte. Se il profilo di agenti (§ 2.3) prevede un revisore indipendente, prevale il più esigente dei due |
| `riverifica_globale` | prima di ogni release | § 7 |
| `revisione_post` | attiva dopo ogni release | cicli di revisione post-rilascio, § 7.1 |

Ogni revisore si definisce così:

```json
{ "id": "giurista", "nome": "avvocato amministrativista", "sguardo": "base normativa, vigenza, citazioni puntuali",
  "parametri": ["fonti primarie", "vigenza", "citazione puntuale", "distinzione norma/prassi/interpretazione"],
  "controlli": ["Y1", "Y9", "Y10", "P8", "K7", "K8"] }
```

- `parametri` sono i criteri della revisione qualitativa a giri.
- `controlli` sono i codici del catalogo automatico:
  - S1–S10: comprensione e apprendimento;
  - Y1–Y10: esercizio tecnico e sicurezza;
  - K1–K10: interattività, codice e onestà tecnica;
  - P1–P10: didattica e apparato;
  - V1–V6: grafici, immagini e foto (§ 4.1).

  Lo stesso controllo può spettare a più revisori.

Controlli personalizzati, senza scrivere codice:

```json
{ "cod": "G1", "titolo": "citazioni con articolo", "revisore": "giurista", "tipo": "regex_presente", "pattern": "art\\. \\d+", "min": 3 }
```

Tipi ammessi:
- `regex_presente` (`pattern`, `min`);
- `regex_assente` (`pattern`, cercato in tutta la lezione);
- `campo_minimo` (`campo` di primo livello, `min`);
- `blocchi_minimi` (`blocco`, eventuale `k`, `min`).

Un controllo che richiede logica nuova si aggiunge al catalogo in `tools/valida.py`, con il decoratore `@controllo("COD", "titolo")`, e si annota nel LEGGIMI del modello.

Comitati suggeriti per dominio, da proporre e non imporre:

| Dominio | Revisori |
|---|---|
| Tecnico (default) | studente da zero, sistemista, sviluppatore, professore |
| Normativo o PA | dipendente da zero, funzionario esperto, giurista, DPO o responsabile della protezione dei dati, professore |
| Sicurezza | utente comune, sistemista, analista di sicurezza (red team), formatore |
| Professionale (commercialisti, avvocati) | praticante, professionista senior, esperto di dominio, formatore |
| Giovani o famiglie | lettore adolescente, genitore, esperto, insegnante |

I controlli automatici di ciascun revisore entrano nel validatore. I parametri qualitativi si registrano con la revisione, insieme al metodo: lettura integrale di lezione e figure renderizzate, una volta per revisore. Va dichiarato che i voti sono dell'assistente e non di una valutazione indipendente, salvo `revisore_indipendente` attivo.

### 1.6 Deliverable (interruttori)

| Parametro | Default | Generatore |
|---|---|---|
| `portale_html` | sì (obbligatorio) | `build.mjs`, `mono.mjs` |
| `manuali` | sì: PDF + MD per lezione | `manuale.mjs` |
| `presentazioni` | sì, 20 slide con note: PPTX + PDF + MD | `slides.mjs`, `slide_png.py`, `pptx_pdf.py` |
| `slide_per_presentazione` | 20 (10 fisse, `slide.fisse`, più 10 di contenuto) | `slides.mjs`, impostato da `configura.py` |
| `presentazioni_browser` | sì | `presentazioni.mjs` |
| `slides_claude_ai` | sì, un deck del tipo Slides per lezione | § 6 |
| `volumi_monografie` | sì, se `monografie` > 0 | `monografie.mjs` |
| `eserciziario` | sì, casi con soluzioni | `volumi.mjs eserciziario-casi` |
| `prontuario` | sì nei corsi tecnici | `volumi.mjs prontuario-comandi` |
| `flashcard_stampabili` | sì | `volumi.mjs flashcard-stampabili` |
| `glossario_generale` | sì | `volumi.mjs glossario-generale` |
| `ripasso_scatole` | sì | `ripasso.mjs` |
| `elenco_video` | sì | `video.mjs` |
| `appendici` | secondo § 1.3 | `appendici.mjs` |
| `strumenti` | secondo § 1.3 | `strumenti/`, `calcoli.js`, `README.md` |
| `audio`, `video` | livello 0 | secondo il § 6.1 (`multimedia` in `parametri.json`) |
| `guida_docente` | sì | `docente.mjs` (§ 6.2) |
| `mappa_corso` | sì | `mappa.mjs` (§ 6.2) |
| `scorm` | no | `scorm.py` (§ 6.2) |
| `pagina_esame` | no | `esame.mjs` (§ 6.3); si chiede all'avvio insieme agli altri deliverable |
| `formati_extra` | nessuno | DOCX, EPUB… solo su richiesta |

### 1.7 Fonti e verifica

| Parametro | Default |
|---|---|
| `domini_ufficiali` | elenco iniziale ricavato dall'oggetto: documentazione del produttore, repository ufficiali, release notes; per le norme EUR-Lex, Normattiva, Gazzetta Ufficiale, autorità competenti |
| `comandi_ammessi` | binari reali degli strumenti trattati più le utilità di sistema citate (elenco COMANDI del validatore) |
| `termini_obsoleti` | elenco di termini o URL superati, ammessi solo in contesto storico |
| `data_verifica` | data della sessione di verifica |
| `prove_su_hardware` | no (solo con consenso, prima di ogni installazione) |

Sezione `ricerca` di `parametri.json` (§ 2.1):

| Parametro | Default |
|---|---|
| `inbox` | `inbox/` nella cartella del corso |
| `canali` | documentazione ufficiale, repository e issue tracker, manuali ufficiali e non ufficiali, riviste specializzate, articoli accademici, forum, Reddit, Facebook pubblico, YouTube, siti riservati con l'account dell'utente, inbox |
| `lingue` | italiano e inglese |
| `affidabilita_minima_per_fatti` | 4 su 5 |
| `fonti_minime_per_lezione` | 5 |
| `registro`, `dossier` | `progetto/fonti/REGISTRO-FONTI.json`, `progetto/fonti/DOSSIER-RICERCA.md` |

### 1.8 Grafica

| Parametro | Default (al30) |
|---|---|
| `palette` | navy #0b1d3a / #13305e; corallo #e57000; turchese #13b5b1; oro #ffc145; viola #7b5cff; verde #22b573; rosso #e5383b; sfondo #f6f8fc |
| `colori_moduli` | una coppia per modulo (`colore`, `colore2`), con contrasto verificato |
| `font` | Atkinson Hyperlegible (testo), JetBrains Mono (codice) |
| `impianto_slide` | v5 (stessa palette, copertina, percorso, obiettivi, contenuti, verifica, sintesi, chiusura) |
| `pilota` | sì: prima della produzione in serie di un formato nuovo, una pagina o un deck di prova approvato dall'utente |

### 1.9 Rilascio

| Parametro | Default |
|---|---|
| `soglia_variazione_major` | 20% dei file del pacchetto |
| `dimensione_parti_sync` | 20 MB |
| `verifica_ocr_campione` | 10 pagine, Tesseract italiano, CER ≤ 0,5%, WER ≤ 1% |
| `handoff` | `claude/<sigla-o-nome>/HANDOFF.md` nel progetto |
| `data` | data della release, nell'intestazione di MANIFEST e OCR |
| `destinazione` | `D:\Claude\Claude.corsi.pfi` |
| `copie_esterne.gdrive` | nessun valore predefinito: `account` (indirizzo dell'account Google) e `percorso` (proposta predefinita `<lettera>:\Il mio Drive\Claude.corsi.pfi\<cartella del corso>`, cioè la stessa cartella `<sigla>.<titolo>` di D: sotto `Claude.corsi.pfi`, dal 07/12/2026; la lettera si rileva sul disco di Google Drive per desktop di quell'account) si chiedono all'utente (§ 1.1, § 8.1) |
| `copie_esterne.github` | nessun proprietario predefinito: `proprietario` (utente o organizzazione GitHub), `repository` (per default il nome della cartella del corso), `visibilita` (`privata` per default, oppure `pubblica`), `ramo` (`main` per default) e `attiva` (`true` per default) si chiedono all'utente (§ 1.1); release `v<versione>` (§ 8.1). Per al30: `dlginformatica/corso.ai.locale.in.30.lezioni`, privato, `main` |
| `cartelle` | nomi delle cartelle di consegna del § 8 (`00_handoff` … `06_portale_html`, `_lavoro`, `inbox`) |

Il file completo, con i valori di al30, è `_modello-corsi\progetto\parametri.json`. Le sue sezioni sono:
- `identita`;
- `struttura`;
- `minimi_portale`;
- `soglie` (`lezione`, `monografia`);
- `revisione` (`revisori`, `controlli_personalizzati`, soglie e giri);
- `deliverable`;
- `fonti`;
- `liste`;
- `grafica`;
- `rilascio`;
- `ricerca`;
- `multimedia` (livelli di impegno di audio e video, § 6.1);
- `presidio` (modalità di lavoro, consensi preventivi, azioni sempre escluse, § 2.2);
- `agenti` (profilo di ritmo e consumo, numero di agenti, modelli per ruolo, tetto di token, § 2.3);
- `committente`, `portale`, `registro`, `quiz`, `slide` (§ 1.2–1.6);
- `verifica_comandi`, `controllo_link`, `accessibilita`, `sorveglianza` (§ 7);
- `docente`, `mappa`, `scorm`, `analisi_portale`, `catalogo`, `stima` (§ 6.2);
- `esame` (pagina d'esame, § 6.3);
- `revisione_post` (cicli, passate, criterio di uscita, controlli automatici, § 7.1).

Si parte sempre da quel file e si modificano solo i valori che cambiano.
