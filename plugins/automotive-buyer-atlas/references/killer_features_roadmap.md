# Roadmap — dieci funzioni killer

Queste funzioni sono **opzionali e non ancora implementate**. Attivarle solo su richiesta, senza presentarle come disponibili. La priorità considera utilità per il buyer, differenziazione, riuso multi-auto e costo tecnico.

| Priorità | Funzione | Valore per il buyer | Impatto | Complessità | Dipendenze principali |
|---:|---|---|---|---|---|
| 1 | **Price & Offer Watch** | Monitora listini, promozioni, incentivi e stock; avvisa quando cambia il costo effettivo o scade un’offerta | Molto alto | Media | Scheduler, feed commerciali, storico prezzi, notifiche, provenance |
| 2 | **TCO probabilistico e Regret Analysis** | Mostra intervalli, probabilità di break-even e rischio di rimpianto invece di un singolo numero deterministico | Molto alto | Media | Distribuzioni documentate, Monte Carlo, sensitività, scenari salvati |
| 3 | **VIN & Used-Car Forensics** | Decodifica versione/model year e crea una checklist probatoria per usato: SOH, richiami, riparazioni, vernice, pneumatici e documenti | Molto alto | Alta | VIN decoder legittimo, registri richiami, OCR, misure batteria, consenso |
| 4 | **Route & Charging Digital Twin** | Simula viaggi reali con meteo, dislivello, velocità, SOC, soste, affidabilità colonnine e costo per itinerario | Molto alto | Alta | Routing, meteo, CPO, curve di ricarica, telemetria e fallback cache |
| 5 | **Reliability & Software Early-Warning Radar** | Rileva nuovi richiami, bug software e pattern di guasto prima che diventino diffusi, separando segnale e rumore | Alto | Alta | Monitor fonti, deduplica casi, severità/probabilità, moderazione, scheduler |
| 6 | **Dealer RFP & Counter-Offer Copilot** | Genera richieste confrontabili, normalizza risposte e prepara una controproposta fondata sul costo totale | Alto | Media | Dealer registry, preventivi/OCR, consenso prima dell’invio, audit trail |
| 7 | **Adaptive Ownership Calibration** | Importa consumi, ricariche e manutenzione reali dell’utente e ricalibra il simulatore senza perdere lo scenario originale | Alto | Media | CSV/API veicolo, privacy locale, controllo anomalie, versionamento scenari |
| 8 | **Home-Energy & Smart-Charging Optimizer** | Ottimizza auto, FV, accumulo, tariffa oraria e potenza impegnata; confronta ricarica immediata e programmata | Alto | Alta | Curve orarie, previsioni FV, tariffazione, vincoli batteria e wallbox |
| 9 | **Warranty & Claim Evidence Builder** | Trasforma foto, log, fatture, versioni software e cronologia officina in un dossier cronologico verificabile | Alto | Media | OCR, checksum, timeline, privacy, template reclamo e documenti locali |
| 10 | **Multi-Person Decision Room** | Riconcilia priorità diverse di guidatore, partner e famiglia; evidenzia conflitti e compromessi Pareto | Medio-alto | Media | Profili buyer multipli, pesi separati, consenso, explainability |

## Ordine raccomandato

Implementare prima **Price & Offer Watch**, **TCO probabilistico** e **VIN & Used-Car Forensics**: coprono rispettivamente il momento d’acquisto, l’incertezza economica e il rischio del veicolo specifico. Route Twin e Reliability Radar sono altamente differenzianti ma richiedono più fonti esterne e manutenzione operativa.

## Regole comuni

Ogni funzione deve usare dati datati e fontati, mostrare freschezza/fallback, distinguere misura da stima, preservare gli override e produrre un audit trail. Notifiche, invii a dealer o acquisizione di dati personali richiedono consenso esplicito. Un risultato probabilistico deve mostrare ipotesi, intervalli e sensibilità; non deve trasformarsi in una falsa promessa finanziaria o di affidabilità.

