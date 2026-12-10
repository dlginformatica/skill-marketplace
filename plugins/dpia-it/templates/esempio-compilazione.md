# Esempio guidato di compilazione — caso pseudonimizzato

**Caso:** "Società Alfa S.r.l." (PMI italiana, 60 dipendenti, settore logistica)
introduce un sistema di **geolocalizzazione dei veicoli aziendali** con app a bordo,
per ottimizzare i percorsi e documentare le consegne. Fornitore SaaS ("Fornitore
Beta") con server in UE.

L'esempio mostra come la skill ragiona in ciascuna fase. I contenuti sono
volutamente sintetici: in un caso reale ogni cella va motivata.

## Fase 1 — Triage
- Art. 35, par. 3: nessun caso ricorre direttamente (no scoring con effetti
  giuridici; no art. 9/10 su larga scala; la sorveglianza riguarda dipendenti, non
  zona accessibile al pubblico).
- Elenco Garante: **tipologia 5** ricorre (trattamenti nell'ambito del rapporto di
  lavoro mediante sistemi tecnologici, inclusa la geolocalizzazione, da cui derivi la
  possibilità di controllo a distanza). → **DPIA OBBLIGATORIA**.
- Criteri WP 248 ricorrenti: n. 3 (monitoraggio sistematico) e n. 7 (interessati
  vulnerabili: dipendenti) → conferma (≥ 2 criteri).
- Avvertenza di coordinamento: la DPIA **non sostituisce** le garanzie ex art. 4
  l. 300/1970 (accordo sindacale o autorizzazione dell'Ispettorato territoriale del
  lavoro), richiamate dall'art. 114 del Codice privacy. Registrata come adempimento
  parallelo nel piano d'azione.

## Fase 2 — Contesto (estratto)
- Finalità: ottimizzazione dei percorsi; prova documentale delle consegne; sicurezza
  del conducente e del carico.
- Poste in gioco: riduzione costi carburante stimata; minori contestazioni clienti.
- Titolare: Società Alfa. Responsabile ex art. 28: Fornitore Beta (contratto con
  clausole art. 28 firmato; sub-responsabile hosting "Gamma Cloud", UE).
- Dati: posizione GPS del veicolo (ogni 30 s in servizio), targa, identificativo del
  turno; **non** dati fuori orario (spegnimento automatico). Interessati: 25 autisti.
  Destinatari: ufficio logistica (2 persone). Conservazione: 90 giorni posizioni
  puntuali, 12 mesi report aggregati. Giustificazione: contestazioni clienti entro
  60-90 giorni; report aggregati privi di tracciati puntuali.
- Asset: app su tablet di bordo; piattaforma SaaS; rete 4G; ufficio logistica;
  nessun supporto cartaceo.

## Fase 3 — Principi (estratto delle scelte qualificanti)
- Base giuridica: legittimo interesse (art. 6, par. 1, lett. f) per ottimizzazione e
  prova consegne, con test di bilanciamento allegato; **non** consenso (squilibrio del
  rapporto di lavoro). Valutazione: accettabile.
- Minimizzazione: localizzazione solo in orario di servizio; pausa pranzo esclusa;
  granularità 30 s ritenuta proporzionata rispetto a tracking continuo. Accettabile.
- Informativa: informativa specifica ai sensi degli artt. 13 GDPR consegnata e
  affissa in bacheca; policy d'uso dei veicoli aggiornata. Da migliorare: aggiungere
  segnaletica sul veicolo per eventuali passeggeri autorizzati.
- Diritti: procedura interna per accesso ai propri tracciati entro 1 mese
  (art. 12, par. 3); opposizione gestita dal DPO. Accettabile.

## Fase 4 — Misure esistenti (estratto)
Cifratura TLS in transito; AES-256 at rest dichiarato dal fornitore; accessi con MFA
per l'ufficio logistica; log degli accessi conservati 12 mesi; backup giornalieri;
nessuna postazione condivisa; formazione autisti effettuata.

## Fase 5 — Rischi (sintesi)
| Rischio | Impatti principali | Fonte/minaccia tipica | G | P | Misure aggiuntive | G res. | P res. |
|---|---|---|---|---|---|---|---|
| Accesso illegittimo | ricostruzione di abitudini e spostamenti; uso disciplinare improprio; stalking da parte di collega | abuso di privilegi dell'ufficio logistica; compromissione account SaaS | 3 | 2 | accesso ai tracciati puntuali solo a 4 occhi con motivazione registrata; alert su query massive | 2 | 1 |
| Modifica indesiderata | contestazione ingiusta di una consegna; alterazione di prova | errore operatore; bug di sincronizzazione | 2 | 2 | hash dei report di consegna; versioning | 2 | 1 |
| Scomparsa | impossibilità di provare consegne; perdita ottimizzazione | guasto SaaS; cessazione fornitore | 2 | 2 | clausola di reversibilità ed export mensile locale | 1 | 1 |

Motivazione esemplificativa della gravità 3 (accesso illegittimo): i dati di
ubicazione incidono su un diritto fondamentale (libertà di circolazione — cfr.
tipologia 4 dell'elenco Garante) e riguardano lavoratori (soggetti vulnerabili per
squilibrio di potere); impatti potenziali di livello "significativo" (problemi
professionali, sensazione di sorveglianza con effetti psicologici concreti).

Verifica art. 36: nessun rischio residuo elevato → consultazione preventiva non
necessaria.

## Fase 6 — Validazione (estratto)
Piano d'azione: 4 misure, responsabili IT manager e DPO, termini entro il trimestre,
costo nullo/moderato. Parere DPO: favorevole con raccomandazione di audit a 6 mesi.
Opinione interessati: consultate le RSA in data ...; osservazioni recepite
(esclusione pausa pranzo). Decisione: **validata a condizione** del completamento
delle misure entro il trimestre. Riesame: 12 mesi o modifica del perimetro.

## Lezione metodologica dell'esempio
1. Il triage italiano (elenco Garante) intercetta il caso prima ancora dei criteri
   WP 248: è il valore aggiunto del livello nazionale.
2. La DPIA convive con adempimenti paralleli (art. 4 Statuto dei lavoratori) che
   vanno tracciati nel piano d'azione, non ignorati.
3. Gravità e probabilità si motivano con i cataloghi (impatti, fonti, minacce), mai
   assegnate "a sensazione".
4. Le misure aggiuntive devono ridurre in modo argomentato G o P: la mappa
   iniziale→residua rende visibile il miglioramento.
