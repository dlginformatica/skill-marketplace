# Modello del costo d'impiego

## Scenario di impiego standard

| Elemento | Default |
|---|---:|
| Casa | Rocca Priora (RM) |
| FV | 7,8 kWp |
| Accumulo | 20 kWh nominali |
| Rocca Priora–Roma A/R | 61,7 km × 32/mese: 22 giorni quotidiani + 10 viaggi extra |
| Rocca Priora–Basciano A/R | 329,2 km × 2/mese |
| Gite autostrada/extraurbano | 400 km/mese |
| Distanza totale | 3.032,8 km/mese; 36.393,6 km/anno |

Le distanze sono parametri. Roma deve indicare la destinazione usata; il default è Piazza Venezia. Il significato di “2 volte” è due andate/ritorno al mese.

## Prezzi default al 26 agosto 2026

| Voce | Default |
|---|---:|
| Elettricità domestica all-inclusive | 0,3163 €/kWh, ARERA Q3 2026 cliente tipo |
| Benzina self rete stradale | 2,002 €/l, MIMIT Lazio |
| Benzina self autostrada | 2,092 €/l, MIMIT |
| Gasolio self rete stradale | 2,123 €/l, MIMIT Lazio |
| Gasolio self autostrada | 2,208 €/l, MIMIT |
| Ricarica pubblica AC | 0,63 €/kWh, media Adiconsum/TariffEV luglio 2026 |
| Ricarica pubblica DC | 0,74 €/kWh, media Adiconsum/TariffEV luglio 2026 |
| Ricarica HPC | 0,74 €/kWh, media Adiconsum/TariffEV luglio 2026 |

I valori statici sono esclusivamente il fallback iniziale datato. In ogni nuova applicazione, il simulatore deve tentare un refresh a ogni mount e preferire:

| Categoria | Fonte canonica | Frequenza attesa | TTL cache |
|---|---|---:|---:|
| Benzina/gasolio rete stradale | MIMIT, regione dello scenario, self | quotidiana | 36 ore |
| Benzina/gasolio autostrada | MIMIT, media nazionale autostradale, self | quotidiana | 36 ore |
| Elettricità domestica | ARERA, ultimo prezzo all-inclusive applicabile al cliente tipo dichiarato | trimestrale | 100 giorni |
| Ricarica AC/DC/HPC | Osservatorio trasparente o tariffe operatori con metodologia esplicita | mensile/al cambio tariffa | 45 giorni |

Ogni osservazione deve conservare `value`, `unit`, `asOf`, `fetchedAt`, `sourceName`, `sourceUrl`, eventuale `transportUrl`, `status` e `note`. Stati minimi: `live`, `cached`, `stale`, `default`; lo snapshot aggregato usa `live`, `partial`, `cached`, `stale` o `failed`.

Se il browser non può leggere la fonte per CORS, si può usare un trasporto pubblico in sola lettura solo se dichiarato e testato dal dominio finale. La fonte canonica resta l’ente originario. Se refresh e cache falliscono, mantenere l’ultimo default verificato, mostrarlo come `default datato` e non chiamarlo “tempo reale”.

I benchmark AC/DC/HPC non sono un prezzo nazionale regolato: indicare metodologia, mese, campione e possibilità che la singola presa o il piano in roaming costino diversamente. Gli slider restano modificabili; dopo un override manuale il refresh non deve sovrascrivere il campo senza comando esplicito.

## FV, accumulo e perdite

Usare PVGIS mensile per la località e potenza. Prima sottrarre i carichi domestici diurni, poi l'accumulo per i carichi domestici notturni, quindi la ricarica diretta dell'auto e infine l'accumulo residuo per l'auto. Non assegnare tutta la produzione FV all'auto.

Default: wallbox 92%, DC/HPC 94%, accumulo 86% round-trip, capacità utilizzabile 90%, 0,75 cicli/giorno. Rendere separati costo opportunità FV e costo throughput accumulo.

## Alimentazioni

- **BEV:** kWh/100 km per urbano, extraurbano e autostrada; fattore clima mensile; perdite di ricarica; quota pubblica per itinerario.
- **Full hybrid:** l/100 km per segmento; fattore clima/traffico; prezzo benzina ponderato.
- **PHEV:** autonomia elettrica reale divisa per fattore clima e applicata a ogni viaggio. Il chilometraggio oltre autonomia usa il consumo fuel charge-sustaining. Ricarica a destinazione è un parametro.
- **Diesel:** l/100 km per segmento e prezzo gasolio ponderato.

## Copertura multi-auto

Il motore importa `vehicle_catalog.json` e usa lo stesso `vehicle.id` della monografia, dei preset finanziari, delle prove e delle offerte. Ogni vettura/versione pubblicata deve avere un profilo d'impiego con consumi urbano/extraurbano/autostrada, fonte, data e metodo. Una media combinata WLTP non può essere copiata sui tre segmenti: se mancano misure, dichiarare la calibrazione prudenziale e l'incertezza oppure mantenere il profilo bloccato.

Mostrare insieme le vetture della pubblicazione e, in un gruppo separato, gli archetipi BEV/HEV/PHEV/diesel usati come benchmark. L'export deve riportare `vehicle_id`, model year, mercato, assunzioni e timestamp dei prezzi energetici.

## Costi

Mostrare separatamente energia/carburante, manutenzione variabile, pneumatici, assicurazione, bollo, altri fissi e svalutazione. Il costo di cassa esclude svalutazione; il TCO la include. Ogni costo di default non ufficiale deve essere etichettato “assunzione modificabile”.

## Collegamento al simulatore finanziario

Esportare verso il simulatore finanziario risultati annuali per `vehicle_id` e alimentazione, distanza annua dello scenario e timestamp dello snapshot prezzi. Se l'utente modifica i km/anno nel simulatore finanziario, mantenere il mix percentuale urbano/extraurbano/autostrada e scalare soltanto energia/carburante, manutenzione variabile e pneumatici. Assicurazione, bollo, altri fissi e svalutazione annua restano invariati salvo un modello esplicito separato.

Il confronto usa lo stesso orizzonte e chilometraggio per auto selezionata, full hybrid, PHEV e diesel. Il motore d'impiego fornisce costi di cassa e svalutazione; il motore finanziario aggiunge il solo costo del credito al TCO. Non aggiungere l'intero capitale finanziato alla svalutazione nello stesso totale.
