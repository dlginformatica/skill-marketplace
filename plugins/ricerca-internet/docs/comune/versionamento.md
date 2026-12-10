---
titolo: Versionamento delle sessioni e delle liste
skill: ricerca-internet (nucleo comune)
versione: 1.0.0
data: 2026-08-06
classificazione: USO INTERNO
---

# Versionamento a grafo delle sessioni (`r.x.y`) e delle liste (`l.x.y`)

## Motivazione

Una ricerca che entra in un deliverable formale deve essere riproducibile a posteriori. Riproducibile significa che un terzo, leggendo lo stato del registro nel momento in cui è stata redatta la bibliografia o la lista materiali, deve poter ricostruire il ragionamento delle scelte. Il versionamento cristallizza lo stato del registro al momento della pubblicazione e garantisce che le modifiche successive non distruggano il passato.

Il meccanismo è identico nelle due modalità della skill e cambia solo nei nomi: `r.x.y` per le sessioni di ricerca della modalità `fonti`, `l.x.y` per le versioni di lista materiali della modalità `materiale`.

## Sintassi del codice

Il codice è `<lettera>.<major>.<minor>`, dove `r` indica «ricerca» e `l` indica «lista». Il major si incrementa quando la sessione amplia significativamente la copertura: nuova famiglia di piattaforme, nuova lingua, nuovo dominio applicativo, nuovo capitolo di BoM, nuovo tier geografico. Il minor si incrementa per sessioni di approfondimento o di correzione su una sessione predecessore.

Esempi: `r.1.0` è la prima sessione del progetto; `r.1.1` amplia di pochi elementi `r.1.0`; `r.2.0` aggiunge la copertura di forum tedeschi a un progetto che fino a `r.1.x` aveva coperto solo forum italiani. Allo stesso modo `l.1.0` è la prima lista, `l.2.0` un aggiornamento di prezzi e alternative su tutta la distinta.

I codici `r.x.y` e `l.x.y` non hanno alcun rapporto matematico con il codice `v.x.y` del deliverable: sono numerazioni indipendenti. Un deliverable `v.1.0` può essere stato preparato sulla base della bibliografia `r.3.2` e della lista `l.2.1`.

## Il grafo

Le versioni formano un grafo orientato dove ogni nodo ha al massimo un `parent_versione`. La prima versione ha `parent_versione = NULL`; tutte le successive dichiarano il predecessore. Il grafo non ha cicli: è un DAG a radice unica.

Si naviga via SQL nelle tabelle `sessioni_ricerca` e `versioni_lista_materiale`. In pratica il grafo è quasi sempre una catena lineare; le biforcazioni nascono quando un progetto si sdoppia (un manuale che diventa due fascicoli con bibliografie parzialmente sovrapposte, una BoM che si separa per lotto di fornitura). Le biforcazioni sono supportate nativamente e richiedono che `parent_versione` sia dichiarato esplicitamente in apertura: `build_registro.py --parent r.1.0`.

## Snapshot SHA-256: che cosa prova e che cosa non prova

In chiusura si calcola lo SHA-256 dell'intero **file di registro YAML** come è stato letto da `build_registro.py`, e lo si registra nel campo `sha256_snapshot_yaml` della tabella di versione.

L'hash prova che lo stato del registro al momento `T` non è stato modificato retroattivamente senza produrre una nuova versione. Funziona come timbro di integrità del registro.

L'hash **non** è calcolato sulle pagine web citate e **non** certifica il loro contenuto: se una pagina cambia o sparisce dopo la registrazione, l'hash del registro resta identico. La protezione contro quel rischio è l'archiviazione del testo e l'eventuale URL di archivio pubblico (`archivio_pubblico_url`), non lo SHA-256. Dichiarare diversamente sarebbe una promessa non mantenuta.

## File versionati

A ogni versione corrisponde un file immutabile: `fonti/bibliografia_r.x.y.md` in modalità `fonti`, `lista_materiale/lista_l.x.y.md` in modalità `materiale`. I file di lavoro senza suffisso (`bibliografia.md`, `lista.md`) sono sempre l'ultima generazione e vengono sovrascritti.

I file versionati non si modificano mai a posteriori. Una correzione richiede una nuova versione discendente.

## Riapertura di una versione

«Riaprire» significa creare una versione discendente che modifica voci della precedente, non riscrivere il file YAML fuori dal flusso. È un'operazione legale e supportata: aumenta la profondità del grafo e non distrugge lo storico.

Casi tipici: un autore attribuito in modo errato, un URL registrato con una redirezione invece dell'URL canonico, un'affidabilità sovrastimata, un prezzo o una disponibilità cambiati, un link d'acquisto andato in link rot.

## Strategia di branching per progetti multi-deliverable

Quando un progetto produce più deliverable indipendenti (un volume madre più tre fascicoli estraibili), la strategia consigliata è una base comune fino a una certa versione, seguita da biforcazione. Esempio: `r.1.0` copertura iniziale comune, `r.2.0` arricchimento del volume madre, `r.2.1` fascicolo Alfa derivante da `r.1.0`, `r.2.2` fascicolo Beta derivante da `r.1.0`.

## Politica di conservazione

I file versionati e gli SHA-256 in database hanno conservazione illimitata, conformemente a R3.6 di Cowork (release immutabili). La cancellazione di versioni storiche è proibita salvo deroga utente documentata in `CHANGELOG.md`.

L'archiviazione locale dei contenuti citati segue le politiche del progetto chiamante. La perdita di un archivio locale non invalida la versione, ma produce una nota di link rot nel quality gate della versione successiva che voglia ri-citare la fonte o il link d'acquisto.

Fine documento di versionamento, versione 1.0.0.
