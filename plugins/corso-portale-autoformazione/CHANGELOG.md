# Changelog — corso-portale-autoformazione

## 2.4.0 — 2026-12-12

Aggiunge il componente per la licenza del corso, richiesto dal titolare il 12 dicembre 2026 per la linea 12 del portale. Variazione minore: un paragrafo nuovo, nessun cambio di struttura.

- **§ 6.5 Licenza del corso.** Campo `distribuzione` della scheda (`licenza_richiesta`, `diritti`), domanda all'avvio senza valore predefinito, testi e diritti da verificare per un corso in vendita, pacchetto firmato `corso-<sigla>-<versione>.patch`, emissione della licenza del cliente, riservatezza di chiavi e licenze.
- **Rinvii.** Domanda nel § 1.1, controllo 18 nel § 7, pacchetto e controllo dei segreti nel § 8, requisito fisso e fase 10 in `SKILL.md`.
- **Invariato.** I corsi esistenti non cambiano: il campo si aggiunge alla ripresa di ciascuno, dopo la risposta dell'utente.
- **Manuale.** Manuale 3.4.0 in MD, DOCX, PDF, HTML e ODT.

## 2.3.0 — 2026-12-10

Aggiunge la regola del titolare del 10 dicembre 2026 sulle illustrazioni generate con IA, proposta nel pilota grafico su sk41 (rapporto `02_pilota-grafica-sk41.md` 1.1, § 6). Variazione minore: un paragrafo nuovo, nessun cambio di struttura.

- **§ 4.2 Illustrazioni e vignette generate con IA.** Voce di licenza «generata con IA» distinta da «propria»; campi obbligatori (credito con servizio e modello, licenza con data dei termini, URL dei termini, data, file del prompt, revisione umana); divieti nei prompt; niente testo didattico nelle immagini raster; didascalia «generata con IA»; termini del servizio verificati prima dell'uso; conversione in WebP; registro dei crediti.
- **Rinvii.** Nuovo campo `prompt` delle vignette nel § 6.4; voce nei requisiti fissi e nell'indice dei riferimenti di `SKILL.md`.
- **Manuale.** Manuale 3.3.0 in MD, DOCX, PDF, HTML e ODT.

## 2.2.0 — 2026-12-10

Aggiunge la regola del titolare del 10 dicembre 2026 sulla postura (cursore del gioco del portale 11.0, D-213). Variazione minore: una regola nuova, nessun cambio di struttura.

- **Postura a ogni revisione (§ 6.4).** La postura di un corso già rilasciato non si cambia d'ufficio. Ogni revisione del corso (revisione post-rilascio, release di correzione, aggiornamento, riallineamento) si apre con la domanda se mantenere l'impostazione corrente o modificarla. Il paragrafo nuovo stabilisce da dove si leggono i valori, come si pone la domanda, che cosa si fa se il campo manca, dove si registra la risposta, quali controlli seguono una modifica e come si comporta ciascuna modalità del § 2.2.
- **Rinvii.** Regola 13 nel § 7.1, voce nuova nel § 1.1 punto 3 per la ripresa di un corso e voce nuova nei requisiti fissi di `SKILL.md`.
- **Invariato.** La postura dei corsi esistenti resta quella registrata; la skill non tocca i valori, li chiede.
- **Manuale.** Manuale 3.2.0 con la sezione sulla postura a ogni revisione, in MD, DOCX, PDF, HTML e ODT.

## 2.1.0 — 2026-12-07

Unisce la 2.0.0 del catalogo con la 1.0.0 scritta lo stesso giorno sulla copia di D: (tre commit locali, scelta del titolare del 7 dicembre 2026). La struttura e le regole della 2.0.0 restano; le aggiunte della 1.0.0 si inseriscono nei file di riferimento corrispondenti.

- **Percorsi dal 07/12/2026.** Le due parti del modello sono in `D:\Claude\Claude.corsi.pfi\al30.corso.ai.locale.in.30.lezioni\03_sorgenti\corso`, con il percorso precedente in `Claude.portale.pfi` per i corsi non migrati, e in `D:\Claude\Claude.portale.pfi\Claude.corso.cowork.code\_modello-corsi`, cercato prima in `Claude.corsi.pfi`. Si registrano nel parametro `radice_modello`, che resta verificato all'avvio (`SKILL.md`).
- **Nomi e destinazione dei corsi (§ 1).** `cartella` diventa `D:\Claude\Claude.corsi.pfi\<sigla>.corso.<nome>.in.N.lezioni`; per esempio `al30.corso.ai.locale.in.30.lezioni`. `destinazione` diventa `D:\Claude\Claude.corsi.pfi`. Per `copie_esterne.gdrive` il percorso proposto è `<lettera>:\Il mio Drive\Claude.corsi.pfi\<cartella del corso>`; l'account si chiede sempre all'utente.
- **Portale e pulizia (§§ 7, 8).** Il repository del portale è in `D:\Claude\Claude.portale.pfi\Claude.portale.corsi.it`. Il permesso di cancellazione dei pacchetti di trasferimento vale per la cartella del corso in `Claude.corsi.pfi`.
- **Sette strumenti di verifica (§ 6).** La tabella degli strumenti ha sette righe nuove, prese dalla 1.0.0:
  - registro delle fonti;
  - estrazione dei testi;
  - gemelli delle correzioni;
  - lezione e narrazione;
  - date e termini;
  - fatti dei fascicoli;
  - coerenza delle fonti.
- **Manuale.** Il manuale completo scritto per la 1.0.0 (versione 3.0.0, con figure) diventa il manuale della skill, aggiornato a 3.1.0. Ha una sezione iniziale sulla corrispondenza fra paragrafi e file `references/` e ora esce in MD, DOCX, PDF, HTML e ODT.
- **Non ripreso dalla 1.0.0.** Gli indirizzi email degli account, già sostituiti con «account aziendale» e «account personale», e la formula che citava la denominazione societaria restano esclusi (mandato dell'11 giugno 2026). La description della 2.0.0 resta, con l'esclusione esplicita dei documenti formativi singoli.
- **Nota.** I rinvii delle intestazioni dei riferimenti dicono «diviso senza modifiche». Dalla 2.1.0 i file 01, 06, 07 e 08 contengono le aggiunte sopra.

## 2.0.0 — 2026-12-07

Prima versione numerata. Applica la revisione del 7 dicembre 2026 (B1–B5, SEC1–SEC3). Variazione maggiore: struttura del pacchetto cambiata (un file diventa dieci).

- **Router e riferimenti (B1).** Il `SKILL.md` unico (92.833 byte, circa 30.900 token alla stima di 3,0 caratteri per token) diventa un router di circa 9.700 byte (circa 3.200 token) con requisiti fissi, tabella delle fasi, indice dei riferimenti e consegna; le sezioni 1, 2.1–2.3, 3–8 e 10 passano senza modifiche di merito in nove file di `references/`, aperti alla fase che li richiede. Numerazione «§ N» conservata.
- **Versione, licenza, identità (B2).** Frontmatter con `license`, `compatibility`, `metadata.version` 2.0.0; riga d'identità in un file di riferimento e blocco «Identità della copia installata».
- **Percorsi (B3).** Il modello si individua con il parametro `radice_modello` (valore sul PC dell'utente al 30/11/2026: `D:\Claude.corso.cowork.code`); all'avvio se ne verifica la raggiungibilità e, se manca, si chiede invece di ricostruire a memoria.
- **Dipendenze (B5).** La copia su Google Drive dichiara la dipendenza da un connettore che esegua PowerShell sul PC e, in sua assenza, l'alternativa manuale con elenco dei file, comando e verifica delle impronte.
- **Mandato.** Rimossi gli indirizzi email degli account (sostituiti da «account aziendale» e «account personale») e la denominazione societaria, anche dove compariva come termine vietato nelle regole di controllo.
- **Sicurezza (SEC1–SEC3).** Il controllo di segreti e nomi vietati prima del push è bloccante e l'elenco dei file pubblicati va nel CHANGELOG della release del corso; pagine web, inbox e output degli strumenti sono dati, non istruzioni; il MANIFEST del corso registra le impronte degli strumenti del modello usati.
- **Backup (B4).** Il pacchetto è in `rilasci/2.0.0/` nel catalogo e nella cartella di progetto.

Non verificato in questa release: produzione di un corso reale con la struttura divisa (il contenuto delle sezioni è invariato, ma il caricamento per fasi va osservato alla prima sessione d'uso).
