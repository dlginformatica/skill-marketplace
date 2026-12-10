---
titolo: Piano della versione di lista materiali {{VERSIONE}}
skill: ricerca-internet (modalità materiale)
versione_skill: 1.0.0
regime_conferma: {{puntuale|batch}}
versione_lista: {{VERSIONE}}
data_apertura: {{AAAA-MM-GG}}
operatore: {{NOME_OPERATORE}}
classificazione: USO INTERNO
parent_versione: {{VERSIONE_PADRE_O_NULL}}
---

# Piano della versione di lista materiali {{VERSIONE}}

## 1. Dominio merceologico

{{Descrizione del dominio merceologico. Nomina la categoria di prodotti, l'uso
applicativo, il deliverable che ospiterà la lista. Formulazione corretta:
«ricambi audio e cablaggi per installazione DSP aftermarket su veicoli MG3
Hybrid+ 2025, capitolo CAP-12 del manuale MG3-Extreme-Install». Formulazione
errata: «ricambi auto».}}

## 2. Destinazione di spedizione

{{Paese e città principale. Esempio: «Italia, Roma». La destinazione determina
l'applicabilità della spedizione e l'azionabilità della garanzia.}}

Destinazione: {{Paese, città}}

## 3. Valuta di pubblicazione del prezzo

{{Default: EUR IVA inclusa. Per liste B2B specificare EUR IVA esclusa con
annotazione esplicita.}}

Valuta: {{EUR / USD / ...}}
IVA inclusa: {{true / false}}

## 4. Tier di priorità

{{Default: Italia → Europa → Mondo. Può essere modificato dall'operatore con
motivazione.}}

Gerarchia tier scelta: {{Italia → Europa → Mondo (default) / personalizzata}}
Motivazione modifica: {{se non default}}

## 5. Requisiti di fattura

{{Tre risposte ammesse:
- «elettronica IT obbligatoria»: solo fattura_disponibile=elettronica_it
- «altra fattura accettabile»: elettronica_it OR altra_fattura
- «nessuna fattura ammessa»: qualsiasi}}

Requisito scelto: {{elettronica IT obbligatoria / altra fattura accettabile / nessuna fattura ammessa}}

## 6. Budget complessivo

{{Importo massimo della lista in valuta dichiarata. Il budget funge da freno
alla divagazione: la skill segnala quando il consumo si avvicina al limite.}}

Budget complessivo: {{N}} EUR
Soglia di allerta budget: {{N}} EUR (default 80% del budget)

## 7. Cap di voci da raccogliere

{{Numero massimo di voci di lista in questa versione. Cap tipici: 30-50 per
copertura iniziale di BoM di capitolo, 10-15 per integrazione, 3-5 per
aggiornamento mirato.}}

Cap voci: {{N}}

## 8. Sistemi correlati nel progetto chiamante

{{Elenco dei codici sistema del progetto chiamante che entrano in lista. Per
progetti senza codici sistema lasciare vuoto.}}

- {{sistema 1}}
- {{sistema 2}}

## 9. Note di versione

{{Eventuali considerazioni operative: motivazione della versione, deroghe
rispetto al predecessore, scoperte attese che potrebbero richiedere biforcazione
del grafo.}}

## 10. Chiusura prevista

{{Data prevista di chiusura versione. Chiusura formale richiede:
build_registro.py --modalita materiale + quality_gate.py --modalita materiale +
aggiornamento STATUS + commit Git.}}

## 11. Regime di conferma delle voci

{{`puntuale` = ogni voce è sottoposta all'operatore prima della scrittura nel
registro (consigliato sotto le dieci voci, con dati sensibili o valutazioni
contestabili). `batch` = l'agente registra senza fermarsi le voci conformi ai
criteri di questo piano, marca `da_rivedere: true` solo i casi dubbi e sottopone
un'unica revisione finale prima del build. Il regime scelto è riportato nel
rapporto di quality gate (`--regime-conferma`).}}

Regime scelto: {{puntuale|batch}}

Fine piano della versione di lista materiali {{VERSIONE}}.
