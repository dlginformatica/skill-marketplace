# Stampa ed export PDF dei simulatori

Entrambi i simulatori devono produrre lo stesso `ReportDocument`: titolo, tipo, timestamp, vettura, model year, mercato, stato dati, sezioni metriche, tabelle, fonti e avvertenze. Il report è costruito dai risultati del motore, non dal DOM e non da screenshot.

## Funzioni obbligatorie

| Azione | Requisito |
|---|---|
| Stampa | Finestra/area A4 accessibile con tabella semantica e fonti |
| PDF | jsPDF locale, A4 vettoriale, multipagina, metadati e nome file deterministico |
| Finanziario | Piano, rate, maxi-rata, TCO, cassa, km e delta HEV/PHEV/diesel |
| Impiego | Scenario, prezzi/stato cache, risultati multi-auto, energia/carburante e fonti |

Usare i moduli in `templates/web/`. Il PDF deve mostrare data del calcolo e del dato, stato `live/cached/stale/default`, override manuali e URL canonici. Un valore mancante resta `null/non disponibile`.

## Gate

Eseguire i test strutturali e binari: firma `%PDF`, formato A4, metadati, più pagine, caratteri italiani, fonti e assenza di doppio conteggio TCO. Verificare nel browser entrambi i pulsanti e ispezionare visivamente almeno un PDF per simulatore.
