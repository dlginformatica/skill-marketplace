---
titolo: Piano della sessione di ricerca {{VERSIONE}}
skill: ricerca-internet (modalità fonti)
versione_skill: 1.0.0
regime_conferma: {{puntuale|batch}}
versione_sessione: {{VERSIONE}}
data_apertura: {{AAAA-MM-GG}}
operatore: {{NOME_OPERATORE}}
classificazione: USO INTERNO
parent_versione: {{VERSIONE_PADRE_O_NULL}}
---

# Piano della sessione di ricerca {{VERSIONE}}

## 1. Dominio applicativo

{{Descrizione estesa del dominio. Deve nominare il sistema, il prodotto, la materia
di interesse, il deliverable finale che ospiterà le fonti raccolte in questa
sessione. Formulazione corretta: «installazione aftermarket di amplificatori DSP
su veicoli MG3 Hybrid+ 2025, capitolo del manuale tecnico Alfa MG3-Extreme-Install».
Formulazione errata: «automotive».}}

## 2. Periodo temporale di interesse

{{Intervallo esplicito di date di pubblicazione delle fonti ammesse in sessione.
Esempi: «pubblicazioni dal 1 gennaio 2024 al 21 maggio 2026»; «forum thread aperti
negli ultimi 18 mesi»; «delibere ANAC del biennio 2024-2025».}}

## 3. Lingue ammesse

{{Elenco chiuso di codici ISO 639-1: it, en, de, fr, es. Una lingua non dichiarata
fa scartare automaticamente i risultati relativi.}}

## 4. Piattaforme prioritarie

{{Elenco ordinato delle classi piattaforma da affrontare in questa sessione, fra
le dodici definite in `docs/fonti/tassonomia-piattaforme.md`. L'ordine determina la
priorità delle query.}}

1. {{prima_piattaforma}}
2. {{seconda_piattaforma}}
3. {{terza_piattaforma}}
4. {{altre}}

## 5. Affidabilità minima accettabile

{{Numero intero da 1 a 5. Fonti con affidabilità sotto la soglia non vengono
registrate. Soglia tipica manualistica tecnica del committente: 3. Soglia tipica ricerca
giuridica: 4. Soglia tipica fact-checking giornalistico: 3 con tripla conferma
per affermazioni controverse.}}

Soglia scelta: {{N}}

## 6. Cap di fonti da raccogliere in questa sessione

{{Numero massimo di voci di registro da aggiungere in questa sessione. Cap tipici:
15-25 per copertura iniziale, 5-10 per approfondimento, 3-5 per verifica mirata.}}

Cap scelto: {{N}}

## 7. Query previste (lista non esaustiva, può espandersi durante la sessione)

{{Elenco di query Google site-restricted o libere che si prevede di lanciare,
una per riga, con sintassi corretta. Le query si lanciano comunque una alla
volta tramite `search_web_targeted.py`.}}

- `site:reddit.com {{dominio}} "{{query specifica}}"`
- `site:youtube.com "{{titolo cercato}}"`
- `site:{{forum_dominio}} "{{query letterale}}"`

## 8. Criteri di esclusione (cosa NON registrare)

{{Esempi: contenuti palesemente promozionali non dichiarati, post social senza
qualifica autori, video senza trascrizione disponibile salvo decisione esplicita
di trascriverli manualmente.}}

## 9. Note di sessione

{{Eventuali considerazioni operative: motivazione della sessione, deroghe rispetto
alla sessione predecessore, scoperte attese che potrebbero richiedere una
biforcazione del grafo.}}

## 10. Chiusura prevista

{{Data prevista di chiusura sessione. La chiusura formale richiede:
build_registro.py --modalita fonti + quality_gate.py --modalita fonti + aggiornamento
STATUS.md + commit Git.}}

## 11. Regime di conferma delle voci

{{`puntuale` = ogni voce è sottoposta all'operatore prima della scrittura nel
registro (consigliato sotto le dieci voci, con dati sensibili o valutazioni
contestabili). `batch` = l'agente registra senza fermarsi le voci conformi ai
criteri di questo piano, marca `da_rivedere: true` solo i casi dubbi e sottopone
un'unica revisione finale prima del build. Il regime scelto è riportato nel
rapporto di quality gate (`--regime-conferma`).}}

Regime scelto: {{puntuale|batch}}

Fine piano della sessione di ricerca {{VERSIONE}}.
