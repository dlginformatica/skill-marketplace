---
titolo: Scala di affidabilità 1-5 — Scheda decisionale rapida
skill: ricerca-internet (modalità fonti)
versione: 1.0.0
data: 2026-08-06
classificazione: USO INTERNO
---

# Scala di affidabilità 1-5 — Scheda decisionale rapida

## Decisione in trenta secondi

Quando l'operatore valuta una fonte candidata all'ingresso nel registro, esegue una valutazione in tre dimensioni e converte il risultato in un valore intero da 1 a 5.

La prima dimensione è la natura della fonte. Le fonti normative cogenti, i manuali ufficiali del produttore con numero edizione, le sentenze su raccolte ufficiali, gli articoli peer-reviewed con DOI verificato, le delibere ANAC pubblicate sul sito istituzionale costituiscono il livello superiore. Le fonti professionali con autore identificabile e ISBN, le riviste tecniche specializzate, i whitepaper aziendali firmati e datati, le schede prodotto complete di codice articolo e specifiche misurate costituiscono il secondo livello. Le recensioni con prove strumentali, i thread di forum con autori certificati, i video di canali specializzati con community attiva costituiscono il terzo livello. I thread di forum senza qualifica autori, i post Reddit con sintesi utile ma senza fonti, i video hobbistici senza riferimenti costituiscono il quarto livello (basso). I commenti isolati, i post social senza qualifica, i contenuti promozionali mascherati costituiscono il quinto livello (più basso).

La seconda dimensione è la coerenza con il corpo di fonti già registrato. Una fonte che concorda con almeno due fonti di affidabilità superiore o pari mantiene il valore della prima dimensione. Una fonte che contraddice fonti di affidabilità superiore richiede declassamento di un punto e annotazione esplicita del conflitto nel campo `note` del registro YAML.

La terza dimensione è la qualità della documentazione interna. Una fonte che cita le proprie fonti (con URL o riferimenti puntuali) mantiene il valore; una fonte che non cita nulla viene declassata di un punto.

## Tabella decisionale

| Categoria fonte | Caratteristiche aggiuntive | Affidabilità default |
|---|---|---|
| Norma cogente UE/IT | Articolo+comma puntuale, URL eur-lex/gazzettaufficiale | 5 |
| Manuale ufficiale produttore | Numero edizione + data verificati | 5 |
| Sentenza raccolta ufficiale | Organo+sezione+numero+data | 5 |
| Articolo peer-reviewed | DOI verificato + ISSN | 5 |
| Delibera autorità indipendente | Numero+anno+oggetto su sito istituzionale | 5 |
| Manuale terza parte professionale | Autore + ISBN | 4 |
| Rivista tecnica specializzata | Firma costante + redazione professionale | 4 |
| Whitepaper aziendale | Firmato + datato + pagina ufficiale | 4 |
| Scheda prodotto produttore | Codice articolo + specifiche misurate | 4 |
| Recensione con prove strumentali | Banco prova documentato + autore identificabile | 3-4 |
| Thread forum certificato | Autori con qualifica admin/moderatore/certificazione | 3 |
| Video canale specializzato | Community ampia + correzioni nei commenti | 3 |
| Articolo generalista ben referenziato | Cita fonti primarie | 3 |
| Thread forum senza qualifica autori | — | 2 |
| Post Reddit con sintesi utile | Senza fonti citate | 2 |
| Video hobbistico | Senza riferimenti | 2 |
| Articolo generalista di seconda mano | Riporta senza verifica | 2 |
| Commento social isolato | — | 1 |
| Post promozionale mascherato | Contenuto pubblicitario non dichiarato | 1 |
| Contenuto in conflitto con fonti affidabili | Conflitto con due o più fonti aff. ≥ 4 | 1 |

## Regola della sotto-stima

In presenza di dubbio fra due livelli adiacenti (per esempio 3 o 4), scegliere sempre il livello inferiore. È preferibile sotto-stimare un'affidabilità che sovra-stimarla: il quality gate del progetto chiamante e l'eventuale audit di committente possono sempre rivedere al rialzo, mai al ribasso senza generare contenzioso editoriale.

## Soglie operative per famiglia di deliverable

- Manualistica tecnica del committente: soglia minima 3.
- Ricerca giuridica: soglia minima 4 per affermazioni in nota; ammessa 3 per contesto narrativo.
- Fact-checking giornalistico: soglia 3 con obbligo di tripla conferma indipendente per affermazioni controverse.
- Dossier intelligence aziendale: soglia 2 per copertura ampia, soglia 4 per asserzioni chiave.
- Literature review accademica: soglia 4 con preferenza esplicita per il livello 5.

Le soglie sono dichiarate nel piano di ricerca della sessione (quinta domanda).

Fine scheda decisionale, versione 1.0.
