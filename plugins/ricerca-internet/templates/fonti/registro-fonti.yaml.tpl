# Registro fonti — template universale
# Skill: ricerca-internet (modalità fonti), versione 1.0.0
#
# Istruzioni di istanziazione: copia questo template in `fonti/registro-fonti.yaml`
# del progetto chiamante, compila i metadati di intestazione, popola la lista
# `fonti` con voci che rispettano lo schema descritto in docs/fonti/protocollo-ricerca.md
# e in docs/fonti/tassonomia-piattaforme.md.

meta:
  progetto: "(nome simbolico progetto)"
  dominio: "(dominio applicativo: automotive, legale, energetico, ...)"
  responsabile_redazione: "(nome operatore)"
  classificazione: "USO INTERNO"
  formato_codici_fonte: "tipo-NNN"   # es. forum-001, youtube-012, normativa-003
  scala_affidabilita: "1-5 (vedi docs/fonti/protocollo-ricerca.md)"
  data_inizio_registro: "AAAA-MM-GG"
  ultima_modifica: "AAAA-MM-GG"
  encoding: "UTF-8 senza BOM"
  versione_corrente_bibliografia: "r.1.0"

# Lista delle fonti registrate. Ogni voce ha 15 campi obbligatori.
# Campi facoltativi utili: `archivio_pubblico_url` (URL di istantanea Wayback/
# archive.today, quando esiste), `da_rivedere: true` (regime batch: voce da
# confermare nella revisione finale), `note`.
fonti:

  # ESEMPIO 1 — fonte normativa
  - id: "normativa-001"
    url: "https://eur-lex.europa.eu/legal-content/IT/TXT/?uri=CELEX:32023R1230"
    piattaforma: "normativa"
    dominio: "eur-lex.europa.eu"
    titolo: "Regolamento (UE) 2023/1230 sulle macchine"
    autore: "Parlamento europeo e Consiglio"
    data_pubblicazione: "2023-06-14"
    data_accesso: "2026-05-21"
    lingua: "it"
    sistema_correlato: "(dichiara il sistema/dominio cui la fonte si riferisce)"
    affidabilita: 5
    tipo_contenuto: "paragrafo normativo"
    contenuto_chiave: |
      Definizione dei requisiti essenziali di sicurezza per macchine e quasi-macchine
      destinate al mercato europeo. Articolo X richiama i requisiti di tracciabilità
      del produttore. Rilevante per il capitolo CAP-NN del manuale chiamante.
    archiviato_in: "01_FONTI/articoli/2026-05-21_eurlex_reg-2023-1230.pdf"
    citazione_per: ["CAP-NN", "CAP-MM"]

  # ESEMPIO 2 — thread di forum tecnico
  - id: "forum-001"
    url: "https://forum.audison.com/thread/12345/installazione-dsp-su-veicoli-ibridi"
    piattaforma: "forum"
    dominio: "forum.audison.com"
    titolo: "Installazione DSP su veicoli ibridi: configurazione DSP-bypass"
    autore: "MarcoTecnicoCertificato (admin)"
    data_pubblicazione: "2025-11-08"
    data_accesso: "2026-05-21"
    lingua: "it"
    sistema_correlato: "AUDIO-AMP"
    affidabilita: 3
    tipo_contenuto: "thread"
    contenuto_chiave: |
      Discussione tecnica sulla configurazione di un DSP aftermarket in serie a un
      preamplificatore stock di un veicolo ibrido. Admin con qualifica certificata
      Audison Voice riporta procedura di calibratura testata. Tre utenti confermano.
    archiviato_in: "02_MEDIA/snapshots/2026-05-21_forum-audison_thread-12345.md"
    archivio_pubblico_url: "https://web.archive.org/web/20260521/https://forum.audison.com/thread/12345/installazione-dsp-su-veicoli-ibridi"
    citazione_per: ["CAP-12"]

  # ESEMPIO 3 — video YouTube con trascrizione
  - id: "youtube-001"
    url: "https://www.youtube.com/watch?v=ABC123XYZ"
    piattaforma: "youtube"
    dominio: "youtube.com"
    titolo: "Tutorial installazione dashcam DOD su veicoli con accendisigari permanente"
    autore: "CanaleTecnicoVerificato (Down4Sound)"
    data_pubblicazione: "2025-04-12"
    data_accesso: "2026-05-21"
    lingua: "en"
    sistema_correlato: "DASHCAM"
    affidabilita: 3
    tipo_contenuto: "video"
    contenuto_chiave: |
      Video tutorial di 18 minuti che mostra il routing dei cavi e la configurazione
      parking mode per dashcam DOD LS500W+. Trascrizione integrale archiviata
      in 02_MEDIA/transcripts/. Canale ha 280k iscritti e community attiva.
    archiviato_in: "02_MEDIA/transcripts/2026-05-21_down4sound_dod-ls500w-parking.transcript.md"
    citazione_per: ["CAP-08"]

  # ESEMPIO 4 — sito specializzato
  - id: "sito-001"
    url: "https://www.quattroruote.it/news/auto-elettriche/2025/10/01/mg3-hybrid-plus-prova.html"
    piattaforma: "sito_specializzato"
    dominio: "quattroruote.it"
    titolo: "MG3 Hybrid+: la prova del nuovo full-hybrid cinese"
    autore: "Mario Rossi, redazione Quattroruote"
    data_pubblicazione: "2025-10-01"
    data_accesso: "2026-05-21"
    lingua: "it"
    sistema_correlato: "PIATTAFORMA-MG3"
    affidabilita: 4
    tipo_contenuto: "articolo"
    contenuto_chiave: |
      Prova su strada Quattroruote del MG3 Hybrid+ 2025 con misure di accelerazione,
      ripresa e consumi reali. Riporta dati tecnici dichiarati del costruttore e
      misure indipendenti del banco prova della redazione.
    archiviato_in: "01_FONTI/articoli/2025-10-01_quattroruote_mg3-hybrid-plus.pdf"
    citazione_per: ["CAP-01"]

  # ESEMPIO 5 — Reddit thread
  - id: "reddit-001"
    url: "https://www.reddit.com/r/CarAV/comments/abc123/dsp_install_mg_hybrid"
    piattaforma: "reddit"
    dominio: "reddit.com"
    titolo: "DSP install on MG3 Hybrid+: anyone done it yet?"
    autore: "u/AudioCarGuru e community r/CarAV"
    data_pubblicazione: "2025-12-15"
    data_accesso: "2026-05-21"
    lingua: "en"
    sistema_correlato: "AUDIO-AMP"
    affidabilita: 2
    tipo_contenuto: "thread"
    contenuto_chiave: |
      Thread r/CarAV con discussione su retrofit DSP. OP riporta installazione su MG3
      Hybrid+, tre commenti upvoted suggeriscono attenzione al CAN-bus della head unit
      stock. Nessun riferimento di qualifica formale degli autori.
    archiviato_in: "02_MEDIA/snapshots/2026-05-21_reddit_carav_abc123.html"
    citazione_per: ["CAP-12"]

# Le voci successive si aggiungono mantenendo lo schema. Le voci possono essere
# modificate solo all'interno di una nuova sessione di ricerca: lo script
# `build_registro.py --modalita fonti --versione r.x.y` produce automaticamente lo snapshot
# versionato in `fonti/bibliografia_r.x.y.md` e registra la sessione in DB.

# Fine template registro-fonti.yaml versione 1.0.0.
