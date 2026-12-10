---
titolo: Tassonomia chiusa delle piattaforme
skill: ricerca-internet (modalità fonti)
versione: 1.0.0
data: 2026-08-06
classificazione: USO INTERNO
---

# Tassonomia chiusa delle classi piattaforma

## Premessa

Il registro fonti accetta nel campo `piattaforma` esclusivamente uno dei dodici valori definiti in questa tassonomia. Il vocabolario chiuso garantisce confrontabilità, raggruppabilità in bibliografia, statistiche di copertura. Una piattaforma che non si lascia ricondurre a una delle dodici classi viene mappata su `altro` e nella sintesi `contenuto_chiave` ne viene dichiarata la natura.

## Le dodici classi

### normativa

Comprende fonti normative cogenti di qualsiasi rango: regolamenti dell'Unione europea, leggi ordinarie e decreti legislativi italiani, regolamenti governativi, atti regionali e provinciali, delibere di autorità indipendenti (ANAC, Banca d'Italia, AGCM, Garante Privacy, AGCOM, ARERA), sentenze pubblicate su raccolte ufficiali, circolari interpretative ministeriali, norme tecniche armonizzate (UNI, CEI, EN, ISO, IEC) di natura cogente o di riferimento. Affidabilità default: 5.

### manuale_ufficiale

Manuali di produttore con numero di edizione e data di pubblicazione verificati. Comprende manuali utente, manuali officina, manuali di installazione, schede tecniche del costruttore, datasheet di componenti, brochure di prodotto con specifiche misurate, documentazione di omologazione (declaration of conformity, EC-type approval). Esempi: manuale officina SAIC Motor Hybrid+, manual Hertz DSK 165.3 release 2025-03, datasheet Audison Voce AV K3 edizione 2024. Affidabilità default: 5.

### manuale_terze_parti

Manuali tecnici di terze parti professionali con autore identificabile e numero ISBN o equivalente. Comprende manuali Haynes, Bentley, manuali specializzati di editori tecnici (McGraw-Hill, Reed Elsevier, Tecniche Nuove), manuali di scuole tecniche, manuali di certificazione professionale (MOSCONI INSTALLER manual, Audison Voce certification book). Affidabilità default: 4.

### sito_specializzato

Siti web di testate o portali tecnici riconosciuti nel settore di interesse. Comprende riviste tecniche online con redazione professionale (Quattroruote.it, Elaborare.it, AudioReview.it, Elektor.com, RWW.de), portali di settore con autori firma costante (Audiotuning.it, Carstereo.com.au, Diymobileaudio.com per audio car), wiki di settore mantenute da community organizzate (RepairManual.eu). Affidabilità default: 3-4 secondo qualità della firma e profondità del contributo.

### sito_generalista

Siti web di informazione generalista che trattano occasionalmente l'argomento di interesse. Comprende quotidiani online (Corriere, Repubblica, Il Sole 24 Ore, Le Monde, The Guardian, Süddeutsche Zeitung), settimanali, portali multi-settore (Il Post, Wired Italia, Wired US, The Verge, ArsTechnica). Affidabilità default: 2-3 secondo qualità del riporto.

### forum

Forum di discussione tematici di community organizzate con moderazione attiva. Comprende forum storici di settore (per audio car: elettromedia-club.it, forum.audison.com; per automotive italiano: Quattroruote.it Forum, Autoappassionati.it; per fai-da-te elettrico: elettroyou.it; per software: Stack Overflow; per fotografia: Juzaphoto.it). Affidabilità default: 2-3 secondo qualifica autori del thread specifico.

### reddit

La piattaforma Reddit nelle sue diverse community (subreddit). Trattata come classe separata per il pattern specifico di valutazione (sintesi del thread e dei commenti più upvoted, non singolo commento). Esempi: r/CarAV per audio car, r/MechanicAdvice per officina, r/legaladvice per consulenza legale informale, r/learnprogramming per coding. Affidabilità default: 2-3 secondo qualità del thread e qualifica esplicita degli utenti coinvolti.

### youtube

Video YouTube con trascrizione disponibile (auto o ufficiale). La trascrizione è obbligatoria per l'ingresso nel registro. Comprende canali tecnici con autore identificabile e community ampia che corregge gli errori (per automotive: ScannerDanner, Eric the Car Guy; per audio car: Down4Sound, BeatTheHeat; per elettronica: EEVBlog, Big Clive). Affidabilità default: 2-4 secondo qualità del canale e firma dell'autore.

### facebook

Gruppi Facebook tematici di community organizzate. Trattati con cautela per la difficoltà di archiviazione (contenuto soggetto a rimozione, accesso limitato per ricercatori esterni). Affidabilità default: 1-2 salvo qualifica esplicita degli utenti del thread.

### instagram

Post Instagram di account verificati di produttori, di personaggi del settore, di testate ufficiali. Trattati per il valore visivo (immagini di installazioni, prototipi, modifiche). Affidabilità default: 1-2; affidabilità 3 solo per account ufficiali del produttore con caption tecniche verificate.

### newsgroup

Gruppi di discussione Usenet (it.alt.macchine, it.hobby.elettronica, sci.electronics.repair). Archivi accessibili via Google Groups o via archivi specializzati (groups.google.com, Mailgate, Web Archive di newsgroup). Affidabilità default: 2-3 secondo qualità del thread; alcuni gruppi tecnici storici hanno autori di alta qualità.

### altro

Categoria residuale per piattaforme non riconducibili a nessuna delle undici precedenti. Esempi: archivi storici (Archive.org Wayback Machine, archive.today), repository di codice (GitHub, GitLab) trattati come fonte non come strumento, dataset pubblici (Kaggle, Zenodo, Hugging Face), conference proceedings non peer-reviewed, blog personali senza qualifica istituzionale dell'autore. Affidabilità default: variabile, dichiarata caso per caso.

## Regole di mappatura

Una stessa fonte può apparire su più piattaforme: un articolo di Quattroruote pubblicato anche su Facebook conta come `sito_specializzato`, non come `facebook` (si preferisce la classe di affidabilità maggiore). Un manuale Hertz pubblicato in PDF sul sito ufficiale e ricondiviso su un forum conta come `manuale_ufficiale`, non come `forum`.

Quando la stessa informazione è disponibile su due piattaforme, si registra la fonte di affidabilità maggiore e si annota nel campo `note` del registro la disponibilità della copia secondaria.

## Espansione della tassonomia

La tassonomia chiusa è stabile per versione. Una nuova classe può essere aggiunta solo con bump di versione minor della skill (da 1.0 a 1.1) e con motivazione documentata in `CHANGELOG.md`. Le nuove classi previste per la versione 1.1 sono `blog_aziendale_ufficiale` (whitepaper-style su corporate blog), `whitepaper_corporate` (PDF firmati), `repository_codice_pubblico` (GitHub e simili come fonte e non come strumento), `dataset_pubblico` (Kaggle, Zenodo, Hugging Face).

Fine tassonomia, versione 1.0.
