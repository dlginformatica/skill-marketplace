---
titolo: Vocabolario chiuso delle categorie merceologiche
skill: ricerca-internet (modalità materiale)
versione: 1.0.0
data: 2026-08-06
classificazione: USO INTERNO
---

# Vocabolario chiuso delle categorie merceologiche

## Premessa

Il campo `categoria_merceologica` della voce di lista materiali accetta uno dei valori del vocabolario chiuso documentato qui. Il vocabolario chiuso garantisce confrontabilità, raggruppabilità in lista di output, statistiche di copertura, abbinamento con il sistema di classificazione del progetto chiamante.

Il vocabolario è esteso secondo le esigenze del progetto chiamante mantenendo l'universalità della skill: le undici classi di livello superiore restano fisse, le sottocategorie possono essere arricchite tramite il file di configurazione `categorie-progetto.yaml` del progetto chiamante.

## Le undici classi di livello superiore

### audio_car

Componenti audio per automobili e mezzi simili. Comprende amplificatori, altoparlanti, subwoofer, processori DSP, sorgenti audio aftermarket, cablaggi audio specifici, materiali di insonorizzazione, antenne, accessori audio. Esempi prodotto: Audison Voce AV K3, Hertz DSK 165.3, Match M 5.4DSP.

### dashcam

Telecamere veicolari per registrazione video durante guida o parcheggio. Comprende dashcam frontali, posteriori, multi-camera, accessori per parking mode (cavetti hardwire, condensatori), supporti, schede microSD certificate alta durata. Esempi: DOD LS500W+, Viofo A229, Thinkware U1000.

### cablaggio

Cavi, connettori, materiali per cablaggio, terminazioni. Comprende cavi auto AWG 4-18, cavi audio RCA, cavi alimentazione/segnale per dashcam, cavi di rete CAT5/6/7, cavi fibra ottica, connettori automotive (Deutsch, AMP, Tyco), tubi termorestringenti, fascette, isolanti butilici. Esempi: cavi Mediakabel ASCO, terminali Hella, isolante Dynamat.

### cdc

Connettori, dispositivi di commutazione, cabling distribution components. Comprende relè, fusibili a lama, portafusibili, interruttori a bilanciere, deviatori, distribuzione di potenza (PDM, fuse blocks). Esempi: Littelfuse Mini Blade, Bussmann 32 V cube fuses.

### consumabili

Materiali di consumo per installazione e manutenzione. Comprende stagno, pasta saldante, alcol isopropilico, panni in microfibra, lubrificanti specifici (silicone, grasso al litio), adesivi (loctite, mastice, sigillante), nastro adesivo specialistico, viti, dadi, rondelle, clip plastiche di fissaggio. Esempi: Loctite 243, stagno Cooper alloy.

### accessori

Accessori non riconducibili a una categoria tecnica specifica. Comprende astucci per attrezzi, attrezzi manuali speciali (estrattori chiavi DIN, leve plastiche per smontaggio modanature), torce di lavoro, lampade portatili, organizzatori, kit di pulizia, valigette di trasporto. Esempi: Knipex extractor set, Wera screwdriver bit set.

### elettronica

Componenti elettronici generici per progettazione o riparazione. Comprende microcontroller, schede di sviluppo (Arduino, ESP32, Raspberry Pi), sensori, attuatori, schermi, moduli wireless, alimentatori da laboratorio, oscilloscopi, multimetri, saldatori, stazioni di rilavorazione, attrezzature SMD. Esempi: ESP32-S3-DevKitC-1, Hakko FX-888D, Fluke 87V.

### meccanica

Componenti meccanici e attrezzatura meccanica. Comprende viti speciali, cuscinetti, guarnizioni, materiali metallici (lastre, tubi, profilati), utensili manuali professionali, chiavi dinamometriche, ponti, sollevatori. Esempi: chiave dinamometrica Norbar 1/2", cuscinetti SKF.

### software

Licenze software, software di sviluppo, abbonamenti SaaS B2B. Comprende sistemi operativi, IDE, software CAD/CAM, software di simulazione (LTspice, Multisim), antivirus enterprise, abbonamenti cloud. Per acquisti software la verifica acquistabilità ha sfumature specifiche: la voce `link_acquisto` punta alla pagina di acquisto licenza; la fattura è regolarmente emessa per acquisti business; il «reso» segue policy del fornitore (recesso 14 giorni per consumer UE; non applicabile o limitato per software in licenza B2B).

### licenze

Licenze d'uso, certificazioni a pagamento, abbonamenti professionali. Comprende licenze tecniche (Solidworks, AutoCAD), licenze di sicurezza (firme digitali Aruba, ArubaPEC, InfoCert), corsi di certificazione professionale a pagamento. Differente dal `software` per il modello commerciale: la licenza è acquisto di diritto d'uso, spesso annuale.

### altro

Categoria residuale per prodotti non riconducibili a nessuna delle dieci precedenti. La motivazione di assegnazione viene scritta nel campo `note_acquistabilità`.

## Sottocategorie per progetto

Il progetto chiamante può definire sottocategorie. Esempio per il progetto MG3-Extreme-Install:

```yaml
# categorie-progetto.yaml del progetto chiamante
sottocategorie:
  audio_car:
    - amplificatore
    - altoparlante_woofer
    - altoparlante_tweeter
    - altoparlante_midrange
    - subwoofer
    - subwoofer_box
    - processore_dsp
    - sorgente_audio
  cablaggio:
    - cavo_potenza
    - cavo_segnale_rca
    - cavo_segnale_speaker
    - cavo_ottico
    - connettori_iso
    - connettori_din
```

La sottocategoria viene popolata nel campo facoltativo `sottocategoria_progetto` della voce di lista materiali, e usata per il raggruppamento più fine nella sintesi.

## Mappatura con sistemi del progetto chiamante

La skill è agnostica rispetto al sistema di numerazione interno del progetto. Per progetti con codice sistema (esempio: `AUDIO-AMP`, `DASHCAM`, `HEAD-UNIT`) la voce di lista materiali popola anche il campo facoltativo `sistema_correlato` con il codice del progetto. Il raggruppamento finale in deliverable può essere fatto per categoria merceologica o per sistema, secondo scelta dell'operatore.

Fine vocabolario categorie merceologiche, versione 1.0.
