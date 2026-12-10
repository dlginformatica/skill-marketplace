# Handoff e archivio

Creare `MASTER_HANDOFF.md`, `README_INIZIA_QUI.md` e un handoff per ogni fase. Ogni handoff include stato, file da aprire, decisioni vincolanti, fonti, limiti, test, errori noti e prossima azione eseguibile.

Struttura minima:

```text
00_INDICE_E_HANDOFF/
01_VERSIONI_PROGETTO/
02_DELIVERABLE_FINALI/
03_RICERCA_E_FONTI/
04_SIMULATORI_E_TEST/
05_ASSET_VISIVI/
06_QA_E_INVENTARI/
```

Ogni checkpoint e pacchetto immutabile usa data e identificatore. Creare SHA-256 locale; dopo upload confrontare dimensione e checksum remoto. Non cancellare definitivamente versioni precedenti. Aggiornare in-place master e indice, conservando lo storico.

In modalità `review-existing`, mantenere la pubblicazione originale come versione immutabile. Creare una cartella distinta per `revision_id` con inventario pre-revisione, registro rilievi, sorgenti corretti, report dei due cicli, inventario finale, diff aggiunti/modificati/rimossi e collegamento alla versione precedente.
