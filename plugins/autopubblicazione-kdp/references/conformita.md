# Conformità giuridica, fiscale e contrattuale per l'autore residente in Italia

Riferimento per la skill `autopubblicazione-kdp`. Data di verifica delle fonti: 30 ottobre 2026.
Legenda dello stato epistemico: **verificato** su fonte primaria; **probabile** (interpretazione
fondata ma non confermata da fonte ufficiale); **incerto** (fonti assenti o contrastanti); **da verificare**.
Questa sezione informa l'autore e orienta la skill; non è un parere legale né fiscale: per le scelte
fiscali e per i casi dubbi l'autore si rivolge a un professionista abilitato.

## Indice
1. Contratto KDP: account, identità, fisco statunitense, pagamenti, automazione
2. Regole KDP su contenuti e metadati
3. Diritto d'autore (L. 633/1941) e immagini generate con AI
4. ISBN
5. Deposito legale
6. Prezzo dei libri (L. 128/2011) e IVA
7. Imposte sui redditi dell'autore
8. Sicurezza dei prodotti (GPSR) e accessibilità (EAA)
9. Scadenze da sorvegliare (motivi di aggiornamento)

## 1. Contratto KDP

| Tema | Contenuto | Stato | Fonte |
|---|---|---|---|
| Account unico | Un solo account per persona; nessun nuovo account dopo la chiusura (T&C §4.2) | verificato | https://kdp.amazon.com/terms-and-conditions |
| Uso da parte di terzi | Divieto di consentire a terzi l'uso del programma tramite il proprio account (§4.3) | verificato | idem |
| Verifica dell'identità | Documento con foto e selfie; nome e Paese devono coincidere con il documento; pubblicazione bloccata fino all'esito | verificato | https://kdp.amazon.com/en_US/help/topic/GH7TYHP6FR9QAUM9 |
| Intervista fiscale | Profilo fiscale con modulo W-8 per i non statunitensi; ritenuta predefinita 30%; aliquota convenzionale richiedibile con il codice fiscale del Paese di residenza; il modulo scade alla fine del terzo anno solare successivo alla firma | verificato | https://kdp.amazon.com/en_US/help/topic/G201274690 |
| Aliquota Italia | Royalty su diritti d'autore (codice 12): 0% ai sensi dell'art. 12(2) della Convenzione Italia–USA | verificato | https://www.irs.gov/pub/irs-lbi/tax-treaty-table-1.pdf ; https://kdp.amazon.com/en_US/help/topic/G201274700 |
| Pagamenti | Nessun pagamento senza dati bancari validi (§5.4.6); pagamento circa 60 giorni dopo la fine del mese (§5.4.2); dal 1° agosto 2026 solo conti bancari diretti o fornitori aderenti | verificato | T&C; https://kdp.amazon.com/help/topic/G6GLVRHVQZY4V4FX |
| API di pubblicazione | Nessuna API pubblica per creare titoli, caricare file o impostare prezzi | probabile (ricerca negativa) | — |
| Automazione dei moduli | Le T&C KDP non la vietano espressamente, ma incorporano le Conditions of Use di Amazon, che escludono «robots» e strumenti analoghi e, dal maggio 2025, impongono agli agenti di identificarsi | probabile restrizione | https://www.amazon.com/gp/help/customer/display.html?nodeId=508088 (lettura tramite copie secondarie) |

**Conseguenza operativa per la skill.** Le azioni che comportano dichiarazioni personali, dati
fiscali o bancari, accettazione di termini e la pubblicazione stessa restano all'autore. La
precompilazione assistita nel browser è un modulo facoltativo, disattivato per impostazione
predefinita, che si attiva solo dopo che l'autore ha letto l'avvertenza in `caricamento-kdp.md` e ha
confermato in conversazione di accettarne il rischio.

## 2. Regole KDP su contenuti e metadati

Fonti: https://kdp.amazon.com/help/topic/G200672390 ; https://kdp.amazon.com/en_US/help/topic/G201097560 ;
https://kdp.amazon.com/en_US/help/topic/G201298500 (verificato).

- **Pubblico dominio**: ammesso, ma KDP non accetta versioni non differenziate di opere già
  disponibili gratuitamente nel negozio e può chiedere prova dei diritti; i libri composti
  prevalentemente da testi di pubblico dominio sono esclusi da KDP Select.
- **Contenuti ingannevoli o deludenti**: vietati; i metadati con finalità pubblicitarie o
  fuorvianti sono soggetti a «tolleranza zero».
- **Titolo**: nessun riferimento non autorizzato ad altri titoli, autori o marchi; niente
  «bestseller», «gratis», parole chiave ripetute, HTML; titolo più sottotitolo sotto 200 caratteri.
- **Parole chiave**: fino a sette; vietati nomi di altri autori o loro libri, termini non pertinenti,
  temporanei o soggettivi, virgolette, nomi di programmi Amazon (es. Kindle+, già Kindle Unlimited, e KDP Select).
- **Descrizione**: niente URL o recapiti, recensioni o testimonianze, richieste di recensioni, pubblicità.
- **Contenuti AI**: vanno dichiarati testi, immagini o traduzioni **generati** con AI, anche se poi
  rivisti in modo esteso; i contenuti **assistiti** dall'AI (revisione, suggerimenti, correzione) non
  richiedono dichiarazione. La skill registra la scelta dell'autore in `contenuti_ai` e la riporta
  nella scheda; non la decide.

## 3. Diritto d'autore e immagini generate con AI

- **Nascita del diritto**: il diritto d'autore si acquista con la creazione dell'opera, senza
  formalità (L. 22 aprile 1941, n. 633, art. 6). Verificato:
  https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1941-04-22;633~art6
- **Presunzione di paternità**: chi è indicato come autore nelle forme d'uso, o con pseudonimo
  notorio, è reputato autore fino a prova contraria (art. 8). È il fondamento del nome sul
  frontespizio e nel colophon. Verificato: …;633~art8
- **Registro pubblico generale delle opere protette** (art. 103): la registrazione fa fede, fino a
  prova contraria, dell'esistenza e della pubblicazione dell'opera; è facoltativa. Ufficio e procedura
  attuali: da verificare. Verificato quanto al testo: …;633~art103
- **Simbolo ©**: non è richiesto dall'ordinamento italiano (conseguenza dell'assenza di formalità; nessuna
  norma specifica reperita). Probabile.
- **Opere create con l'ausilio dell'AI**: la Legge 23 settembre 2025, n. 132, art. 25, ha modificato
  l'art. 1 della L. 633/1941: sono protette le opere dell'ingegno umano anche se create con l'ausilio
  di strumenti di intelligenza artificiale, purché costituiscano risultato del lavoro intellettuale
  dell'autore. Verificato: https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2025-09-23;132~art25
  Conseguenza interpretativa: un'immagine di copertina **interamente** generata con AI è con ogni
  probabilità priva di tutela autoriale in Italia (stato: dipendente da interpretazione); va inoltre
  dichiarata a KDP.
- **AI Act, Reg. (UE) 2024/1689, art. 50**: gli obblighi di marcatura leggibile da macchina gravano sul
  fornitore dello strumento; per chi utilizza l'output l'obbligo di segnalazione riguarda i deep fake e
  i testi pubblicati per informare il pubblico. Un'illustrazione stilizzata di copertina difficilmente
  è un deep fake; un'immagine fotorealistica di persone o luoghi reali che possa sembrare autentica può
  richiedere la segnalazione. Stato: verificato quanto al testo citato
  (https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-50), interpretazione quanto alla copertina.
- **Indicazione prudenziale della skill**: nella via «immagine AI» la skill non chiede immagini che
  imitino personaggi, marchi, opere o stili riconoscibili di artisti viventi, propone la riga di credito
  per il colophon e imposta `contenuti_ai.immagini: generato` solo dopo conferma dell'autore.

## 4. ISBN

- **Agenzia**: Agenzia ISBN per l'area di lingua italiana, gestita da EDISER srl (AIE). Verificato:
  https://www.isbn.it/
- **Tariffe per autori e richiedenti occasionali** (listino non datato, © 2026): 1 codice 60 €,
  2 codici 110 €, 3 codici 150 €, 4 codici 180 €, 5 codici 200 €, IVA esclusa; massimo 5 codici
  singoli; «ISBN Express» per autori 25 € + IVA. Verificato: https://www.isbn.it/TARIFFE.aspx
  Possibilità per una persona fisica di acquistare un prefisso editoriale: da verificare.
- **ISBN gratuito KDP**: solo per il cartaceo, utilizzabile solo su KDP; il marchio editoriale indicato è
  «Independently published». Gli ebook su KDP non richiedono ISBN (ricevono un ASIN). Verificato:
  https://kdp.amazon.com/en_US/help/topic/G201834170
- **Flessibile e rigida** sono edizioni distinte e richiedono ISBN distinti (vedi `specifiche-kdp.md`).
- **Effetto IVA sugli ebook**: l'aliquota del 4% per gli ebook presuppone l'identificazione con ISBN
  (§6). Un ebook senza ISBN venduto in Italia sconta il 22%: elemento da far valutare all'autore.

## 5. Deposito legale

- **Norma**: L. 15 aprile 2004, n. 106 (art. 1, c. 3–4; art. 3; art. 4) e D.P.R. 3 maggio 2006, n. 252
  (artt. 1, 2, 7, 10). Verificato:
  https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2004-04-15;106~art1 ;
  https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:2006-05-03;252~art1
- **Soggetto obbligato**: l'editore o comunque il responsabile della pubblicazione, persona fisica o
  giuridica (L. 106/2004, art. 3); responsabile è chi ha prodotto o commissionato il documento
  (D.P.R. 252/2006, art. 2, lett. h). Termine: 60 giorni dalla prima distribuzione (art. 1 D.P.R.).
- **Indicazione della BNCF** (pagina aggiornata l'11 febbraio 2026): nell'autopubblicazione l'autore è
  editore di sé stesso; le opere autopubblicate godono sempre dell'esenzione parziale: 2 copie, una alla
  Biblioteca Nazionale Centrale di Firenze e una all'archivio regionale; la piattaforma può depositare per
  conto dell'autore. Sanzione: fino a tre volte il valore commerciale, raddoppiata in caso di recidiva,
  con limite di 1.500 € per documento. Verificato: https://bncf.cultura.gov.it/en/services/legal-deposit/
- **Stampa su richiesta all'estero tramite Amazon**: caso non affrontato espressamente. Due letture:
  (a) l'autore italiano che commissiona l'opera la «produce» almeno in parte in Italia, quindi l'obbligo
  si applica; (b) la stampa all'estero da parte di una piattaforma straniera esula dall'art. 1, c. 3.
  Stato: **incerto**. Raccomandazione prudenziale: depositare le 2 copie entro 60 giorni dalla prima
  distribuzione, acquistandole come copie d'autore. Istituto depositario della Regione Lazio e degli
  altri archivi regionali: da verificare sull'elenco ministeriale.
- **Ebook**: rientrano nella legge, ma il regolamento attuativo per i documenti diffusi in rete non
  risulta adottato; il deposito è volontario tramite il servizio Magazzini Digitali. Stato: probabile.

## 6. Prezzo dei libri e IVA

- **L. 27 luglio 2011, n. 128, art. 2** (come modificato dalla L. 13 febbraio 2020, n. 15): il prezzo al
  consumatore, IVA inclusa, è fissato liberamente dall'editore (c. 1); le vendite al consumatore, anche
  tramite piattaforme digitali, ammettono uno sconto massimo del 5% (15% per i libri scolastici) (c. 2);
  una volta l'anno per marchio, sconto fino al 20% nei mesi fissati con decreto, mai a dicembre e non sui
  titoli pubblicati nei sei mesi precedenti (c. 3); vietate promozioni oltre i limiti (c. 4); esclusioni
  al c. 5, tra cui i libri pubblicati da almeno 20 mesi. Verificato:
  https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2011-07-27;128~art2
  Mesi stabiliti dal decreto: da verificare.
- **Ebook**: l'art. 2 non li menziona; KDP indica l'Italia come Paese a prezzo fisso per i soli libri
  stampati. Stato: incerto. Conseguenza pratica, salvo le esclusioni del c. 5 (fra cui i libri
  pubblicati da almeno 20 mesi): per le edizioni cartacee su amazon.it una promozione di prezzo superiore
  al 5% decisa dall'autore-editore è vietata fuori dalla finestra annuale del c. 3.
  Fonte KDP: https://kdp.amazon.com/en_US/help/topic/G201834350
- **IVA**: aliquota del 4% per i libri, comprese le pubblicazioni identificate da ISBN veicolate in
  forma elettronica (Tab. A, parte II, n. 18, D.P.R. 633/1972, letta con L. 190/2014, art. 1, c. 667;
  Agenzia delle Entrate, Risoluzione n. 120/E del 28 settembre 2017, che richiama la Circolare 20/E/2016:
  l'ISBN è necessario ma non sufficiente). Verificato tramite la risoluzione:
  https://agenziaentrate.gov.it/portale/documents/20143/302610/Risoluzione+n+120+del+28+settembre+2017_Risoluzione+n+120+del+28+settembre+2017.pdf/a18cbbc7-517c-9e07-f024-09ca1a037a0c
- **Come KDP applica l'IVA**: per gli ebook nei marketplace UE il prezzo di listino si inserisce IVA
  inclusa; su amazon.it, per acquirenti in Italia, 4% con ISBN e 22% senza. Per i libri stampati Amazon
  aggiunge l'IVA al prezzo di listino inserito. Verificato:
  https://kdp.amazon.com/en_US/help/topic/A30464Q6OVH578 ; https://kdp.amazon.com/en_US/help/topic/G201834350
  Il calcolatore della skill (`prezzi`) applica queste due regole distinte.

## 7. Imposte sui redditi dell'autore

- **Qualificazione**: i redditi derivanti dall'utilizzazione economica di opere dell'ingegno da parte
  dell'autore, se non conseguiti nell'esercizio di imprese commerciali, sono redditi di lavoro autonomo
  (TUIR, art. 53, c. 2, lett. b). Verificato:
  https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1986-12-22;917~art53
- **Deduzione forfetaria**: 25%, oppure 40% per gli autori di età inferiore a 35 anni, oggi all'art.
  54-octies, c. 1, TUIR, introdotto dal D.Lgs. 13 dicembre 2024, n. 192. Verificato:
  https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1986-12-22;917~art54octies
- **Partita IVA**: le cessioni di diritti d'autore effettuate dagli autori non sono prestazioni di servizi
  ai fini IVA (D.P.R. 633/1972, art. 3, c. 4, lett. a). Ne segue che le sole royalty KDP **probabilmente**
  non richiedono partita IVA; manca una presa di posizione ufficiale reperita e la conclusione cambia se
  l'attività è svolta in forma d'impresa. Verificato quanto alla norma:
  https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1972-10-26;633~art3
- **Credito per imposte estere e modelli dichiarativi**: non trattati dalla skill.
- La skill non fornisce consulenza fiscale personalizzata: espone le regole e rinvia al commercialista.

## 8. Sicurezza dei prodotti e accessibilità

- **GPSR, Reg. (UE) 2023/988**: i libri stampati non figurano tra le esclusioni dell'art. 2(2), quindi
  rientrano nel regolamento (verificato:
  https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R0988). Per KDP non risulta una
  pagina d'aiuto dedicata; fonti di settore riferiscono che l'autore non deve compiere azioni e che Amazon
  indica la stampa «per conto dell'autore» con i propri recapiti UE (fonte secondaria:
  https://selfpublishingadvice.org/gpsr/). Chi sia il «fabbricante» fra autore e Amazon è **controverso**.
  La skill segnala il punto nella scheda e non inserisce dati di fabbricante non confermati.
- **European Accessibility Act**: Direttiva (UE) 2019/882 (art. 4(5): esenzione delle microimprese che
  forniscono servizi; applicazione dal 28 giugno 2025) e D.Lgs. 27 maggio 2022, n. 82 (art. 1, c. 3,
  lett. e: libri elettronici; art. 2, lett. uu: l'ebook è un servizio; art. 2, lett. bb: microimpresa;
  art. 3, c. 3: esenzione). Verificato:
  https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2022-05-27;82~art1
  L'autore persona fisica è con ogni probabilità esente; Amazon non lo è e chiede in fase di creazione
  del titolo le «Accessibility Features» (risposta predefinita ammessa).
  https://kdp.amazon.com/en_US/help/topic/GBPE3QVZ2J3HLQ4B
  La skill aggiunge comunque all'EPUB i metadati schema.org di accessibilità, senza dichiarare conformità WCAG.

## 9. Scadenze da sorvegliare

- **1° gennaio 2027**: nuovi testi unici delle imposte sui redditi (D.Lgs. 19 giugno 2026, n. 117) e
  dell'IVA (D.Lgs. 19 gennaio 2026, n. 10); Normattiva indica come «vigente fino al 31/12/2026» gli
  articoli del TUIR e del D.P.R. 633/1972 citati sopra: la numerazione cambierà con ogni probabilità.
  Aggiornare §6 e §7 dopo quella data.
- **30 dicembre 2026**: applicazione del Regolamento UE sulla deforestazione; KDP indica che i libri
  stampati venduti nell'UE ne sono esclusi. https://kdp.amazon.com/en_US/help/topic/GRWEDYN53XPNMFPN
- **Condizioni KDP**: versione del 27 settembre 2024; ricontrollare a ogni aggiornamento della skill.
