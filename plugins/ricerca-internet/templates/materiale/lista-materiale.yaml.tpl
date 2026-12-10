# Lista materiale acquistabile — template universale
# Skill: ricerca-internet (modalità materiale), versione 1.0.0
#
# Istruzioni di istanziazione: copia questo template in
# `lista_materiale/lista-materiale.yaml` del progetto chiamante, compila i
# metadati di intestazione, popola la lista `voci` con voci che rispettano lo
# schema descritto in docs/materiale/protocollo-verifica-acquistabilita.md.

meta:
  progetto: "(nome simbolico progetto)"
  dominio_merceologico: "(es. ricambi audio aftermarket, componenti elettronici, materiale edile)"
  responsabile_buyer: "(nome operatore)"
  classificazione: "USO INTERNO"
  formato_codici_voce: "mat-NNN"   # es. mat-001, mat-012
  destinazione_default: "Italia, (città)"
  valuta_default: "EUR"
  iva_inclusa_default: true
  data_inizio_lista: "AAAA-MM-GG"
  ultima_modifica: "AAAA-MM-GG"
  encoding: "UTF-8 senza BOM"
  versione_corrente_lista: "l.1.0"

# Campi facoltativi utili: `sottocategoria_progetto`, `sistema_correlato`,
# `alternativa_di`, `monopolista`, `flag_verifica_manuale`, `nota_dazi`,
# `da_rivedere: true` (regime batch: voce da confermare nella revisione finale).
#
# Esito della verifica automatica (campo `esito_verifica`, prodotto da
# `scripts/verifica_link.py` nel campo omonimo del suo JSON):
#   accettato | accettato_con_riserva | da_verificare_manualmente | scartato
# `da_verificare_manualmente` e' lo stato intermedio: la pagina risponde ma la
# verifica automatica e' impedita (challenge anti-bot, captcha, 403/429 di
# blocco, oppure corpo senza testo utile). NON e' un rifiuto: la voce resta nel
# registro con `flag_verifica_manuale: true` e `motivo_verifica` valorizzato
# (`bot_block` o `contenuto_non_analizzabile`), e il quality gate della
# modalita' materiale la tratta come warning (GIALLO) invece che come errore
# bloccante sul punteggio. `scartato` significa pagina inesistente o store non
# idoneo: la voce va sostituita, il gate la respinge come errore.
voci:

  # ESEMPIO 1 — voce primaria con fattura elettronica IT (tier 1)
  - id: "mat-001"
    descrizione: |
      Amplificatore audio car DSP integrato, 4 canali, potenza 4x100W RMS,
      DSP a 31 bande con software di calibratura PC, ingressi RCA e high level
      con autosense, telecomando ROC incluso.
    marca: "Audison"
    modello: "Voce AV K3"
    codice_produttore: "AVK3"
    categoria_merceologica: "audio_car"
    sottocategoria_progetto: "amplificatore_dsp"
    sistema_correlato: "AUDIO-AMP"
    quantita: 1
    unita_misura: "pz"
    link_acquisto: "https://www.elettromedia.it/it/audison/voce/av-k3"
    tier_piattaforma: "italia"
    piattaforma_nome: "Elettromedia (sito ufficiale)"
    prezzo_corrente: 1799.00
    valuta: "EUR"
    iva_inclusa: true
    data_verifica_link: "2026-05-21"
    fattura_disponibile: "elettronica_it"
    garanzia_mesi: 24
    note_acquistabilita: |
      Verificato 2026-05-21: pagina prodotto attiva, spedizione Italia 2-3 giorni
      lavorativi, fattura elettronica IT su richiesta, garanzia 24 mesi consumer.
      Punteggio acquistabilità: 4/4.
    punteggio_acquistabilita: 4
    alternativa_di: null
    monopolista: false
    flag_verifica_manuale: false
    flag_verifica_iva_manuale: false
    nota_dazi: false

  # ESEMPIO 2 — voce alternativa europea (tier 2)
  - id: "mat-001b"
    descrizione: "Stesso prodotto della voce mat-001 su distributore europeo."
    marca: "Audison"
    modello: "Voce AV K3"
    codice_produttore: "AVK3"
    categoria_merceologica: "audio_car"
    sottocategoria_progetto: "amplificatore_dsp"
    sistema_correlato: "AUDIO-AMP"
    quantita: 1
    unita_misura: "pz"
    link_acquisto: "https://www.thomann.de/it/audison_voce_av_k3.htm"
    tier_piattaforma: "europa"
    piattaforma_nome: "Thomann (Germania)"
    prezzo_corrente: 1740.00
    valuta: "EUR"
    iva_inclusa: true
    data_verifica_link: "2026-05-21"
    fattura_disponibile: "altra_fattura"
    garanzia_mesi: 36
    note_acquistabilita: |
      Verificato 2026-05-21: pagina attiva, spedizione Italia 2-4 giorni lavorativi
      a costo aggiuntivo €12, fattura tedesca con reverse charge per partita IVA UE,
      garanzia commerciale Thomann 36 mesi. Punteggio acquistabilità: 4/4.
    punteggio_acquistabilita: 4
    alternativa_di: "mat-001"
    monopolista: false
    flag_verifica_manuale: false
    flag_verifica_iva_manuale: false
    nota_dazi: false

  # ESEMPIO 3 — consumabile su catena italiana (tier 1)
  - id: "mat-002"
    descrizione: |
      Cavo di alimentazione AWG 4 rosso, conduttore in rame OFC, per linea
      batteria-amplificatore. Lunghezza necessaria: 5 m.
    marca: "Connection by Audison"
    modello: "FT 414.2"
    codice_produttore: "FT414.2"
    categoria_merceologica: "cablaggio"
    sottocategoria_progetto: "cavo_potenza"
    sistema_correlato: "AUDIO-AMP"
    quantita: 5
    unita_misura: "m"
    link_acquisto: "https://www.norauto.it/p/connection-audison-ft414-2"
    tier_piattaforma: "italia"
    piattaforma_nome: "Norauto.it"
    prezzo_corrente: 9.90
    valuta: "EUR"
    iva_inclusa: true
    data_verifica_link: "2026-05-21"
    fattura_disponibile: "elettronica_it"
    garanzia_mesi: 24
    note_acquistabilita: |
      Verificato 2026-05-21: spedizione Italia veloce, fattura elettronica IT,
      acquistabile in lunghezza al metro. Punteggio: 4/4.
    punteggio_acquistabilita: 4
    alternativa_di: null
    monopolista: false
    flag_verifica_manuale: false
    flag_verifica_iva_manuale: false
    nota_dazi: false

  # ESEMPIO 4 — voce extra-UE con flag dazi (tier 3)
  - id: "mat-003"
    descrizione: |
      Cavo Y-splitter RCA stereo, 1 maschio a 2 femmine, gold-plated,
      lunghezza 30 cm, per smistamento segnale subwoofer.
    marca: "Mediabridge"
    modello: "MPC-RCAYG-1M2F"
    codice_produttore: "MPC-RCAYG-1M2F"
    categoria_merceologica: "cablaggio"
    sottocategoria_progetto: "cavo_segnale_rca"
    sistema_correlato: "AUDIO-AMP"
    quantita: 2
    unita_misura: "pz"
    link_acquisto: "https://www.amazon.com/dp/B00HSJ4VEW"
    tier_piattaforma: "mondo"
    piattaforma_nome: "Amazon.com (USA)"
    prezzo_corrente: 5.50
    valuta: "EUR"
    iva_inclusa: false
    data_verifica_link: "2026-05-21"
    fattura_disponibile: "altra_fattura"
    garanzia_mesi: 12
    note_acquistabilita: |
      Verificato 2026-05-21: prodotto disponibile su Amazon USA via Amazon Global,
      spedizione Italia 10-12 giorni con dazi liquidati al ritiro (IOSS sotto soglia),
      fattura commercial invoice in inglese. Tier 3 motivato perché prodotto
      non disponibile su tier 1/2. Punteggio: 3/4 (passaggio 4 garanzia ambiguo).
    punteggio_acquistabilita: 3
    alternativa_di: null
    monopolista: true
    flag_verifica_manuale: false
    flag_verifica_iva_manuale: false
    nota_dazi: true

  # ESEMPIO 5 — store legittimo con blocco anti-bot: stato intermedio
  # (verifica automatica impedita, NON scartato)
  - id: "mat-004"
    descrizione: "Portafusibile ANL 80A con base, per linea batteria."
    marca: "Connection by Audison"
    modello: "SFH 21"
    codice_produttore: "SFH21"
    categoria_merceologica: "cablaggio"
    quantita: 1
    unita_misura: "pz"
    link_acquisto: "https://www.esempio-store.it/p/sfh-21"
    tier_piattaforma: "italia"
    piattaforma_nome: "Esempio Store (whitelist tier 1)"
    prezzo_corrente: 24.90
    valuta: "EUR"
    iva_inclusa: true
    data_verifica_link: "2026-08-11"
    fattura_disponibile: "verifica"
    garanzia_mesi: 24
    note_acquistabilita: |
      2026-08-11: la pagina risponde ma restituisce una challenge anti-bot
      (HTTP 403 con pagina Cloudflare): i passaggi 2-4 non sono valutabili in
      automatico. Store in whitelist tier 1: verificare a mano spedizione,
      fattura e garanzia prima di sostituire la voce.
    punteggio_acquistabilita: 1
    esito_verifica: "da_verificare_manualmente"
    motivo_verifica: "bot_block"
    alternativa_di: null
    monopolista: false
    flag_verifica_manuale: true
    flag_verifica_iva_manuale: false
    nota_dazi: false

# Le voci successive si aggiungono mantenendo lo schema. Le voci possono essere
# modificate solo all'interno di una nuova versione di lista: lo script
# `build_registro.py --modalita materiale --versione l.x.y` produce automaticamente lo snapshot
# versionato in `lista_materiale/lista_l.x.y.md` e registra la versione in DB.

# Fine template lista-materiale.yaml versione 1.0.0.
