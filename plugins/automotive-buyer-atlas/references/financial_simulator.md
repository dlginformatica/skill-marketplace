# Simulatore finanziario multi-auto

## Catalogo unico

Il simulatore importa `vehicle_catalog.json`. Ogni vettura/versione con `publication_status=published` deve comparire nel selettore e condividere lo stesso `vehicle_id` con monografia, dataset prove, offerte e simulatore d'impiego. Un riferimento estero non è un listino italiano: mantenere mercato e stato visibili.

## Campi finanziari

| Campo | Regola |
|---|---|
| Listino/prezzo offerta | Valore, valuta, mercato, fonte, `as_of`, validità |
| Anticipo/rate/maxi-rata | Importi separati; numero rate e data finale |
| TAN/TAEG | Non derivare l'uno dall'altro; il TAEG stimato è etichettato |
| Spese/polizze | Separate fra iniziali, finanziate, ricorrenti e obbligatorie |
| Incentivi | Importo, platea, rottamazione, cumulabilità, fondi e scadenza |
| Chilometraggio/valore futuro | Obbligatori quando presenti nel contratto |
| Dato mancante | `null`, mai `0` e mai “incluso” senza prova |

## Pulsante di aggiornamento

Il comando **Aggiorna prezzi e offerte** interroga le fonti configurate e, come fallback, lo snapshot commerciale versionato della pubblicazione. L'interfaccia mostra ora del tentativo, fonte canonica, eventuale trasporto CORS, data del dato e stato `live/partial/cached/stale/default/failed`.

Un provider parziale aggiorna soltanto i campi validati. La cache non proroga la validità di un'offerta. Se l'utente ha modificato prezzo, anticipo, TAN, durata, maxi-rata o spese, il refresh non sovrascrive quei campi; offrire un comando separato “Applica feed ai campi modificati”.

## Chilometraggio e confronto del costo complessivo

Acquisire `km/anno` e `anni di possesso`; mostrare `km totali`. Usare il medesimo mix urbano/extraurbano/autostrada dello scenario scelto per auto selezionata, full hybrid, PHEV e diesel. I prezzi di acquisto dei benchmark restano modificabili e conservano fonte/data quando provengono da un modello reale.

| Risultato | Formula |
|---|---|
| TCO | costo del credito + costi d'impiego di cassa + svalutazione |
| Fabbisogno di cassa | esborso acquisto/finanza + costi d'impiego di cassa |
| Delta | TCO benchmark − TCO auto selezionata |
| Risparmio | delta positivo |
| Maggior costo | valore assoluto del delta negativo |

Mostrare delta totale, mensile e per km. Il capitale rimborsato genera un bene/residuo e non può essere sommato alla svalutazione nello stesso TCO. Se si usa il prezzo intero nel totale economico, sottrarre un valore residuo documentato invece della svalutazione; non usare entrambe le metodologie insieme.

## Scenari persistenti

Usare `templates/saved_scenario.example.json`. Conservare almeno sei scenari in storage locale, con versione schema, `vehicle_id`, input finanziari, chilometri, orizzonte, prezzi benchmark, snapshot energetico, TCO e delta. Implementare salva, ricarica, duplica, elimina ed esporta. Al ricaricamento, indicare se prezzi/offerte/energia vengono ricalcolati con dati correnti invece di riprodurre il vecchio snapshot.

## Gate

Eseguire `scripts/validate_vehicle_catalog.py` e `scripts/audit_simulator_coverage.py`. Test minimi: catalogo completo, live, partial, dati malformati, cache fresca/scaduta/assente, offerta scaduta, override, confronto multi-auto, scaling km/anni, segno delta, nessun doppio conteggio e round-trip scenario. Il report simulatori è un hard gate del primo ciclo contenuti.
