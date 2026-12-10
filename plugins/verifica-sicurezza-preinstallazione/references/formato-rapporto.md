# Formato del rapporto finale (F5)

Nome: `SICUREZZA_<nome>_<versione>_<AAAA-MM-GG>.md`, UTF-8. Accanto: il JSON
di `scansiona.py` e gli eventuali output degli scanner esterni.

```markdown
---
titolo: Verifica di sicurezza pre-installazione — <nome> <versione>
data: AAAA-MM-GG
autori: Claude (<modello>) per <titolare>
classificazione: USO INTERNO
validita: verifica alla data; vale per l'impronta indicata, non per versioni successive
---

# Verifica di sicurezza — <nome> <versione>

## 1. Esito

**Verdetto: VERDE | GIALLO | ROSSO.** Una frase di motivazione.
Condizioni d'uso (solo GIALLO): elenco numerato, verificabile.

## 2. Oggetto

| Voce | Valore |
|---|---|
| Fonte | URL o percorso, ramo o commit |
| Tipo | skill, plugin, raccolta, server MCP, repository |
| Impronta SHA-256 | del file in quarantena |
| Autore e licenza dichiarati | … |
| Componenti attivi | script, hook, server MCP, comandi, agenti |

## 3. Reperti confermati

| # | Gravità | Regola | File:riga | Che cosa fa | Rischio | Rimedio |

## 4. Da verificare

Reperti di confidenza media: per ciascuno, che cosa serve per scioglierlo.

## 5. Falsi positivi

Reperti dello scanner declassati: regola, file, motivo in una riga.

## 6. Secondi pareri

Strumento, versione, opzioni, esito; divergenze esposte.

## 7. Copertura e limiti

File non letti o letti in parte, archivi annidati, dipendenze non
analizzate, comportamenti che dipendono da server remoti.

## 8. Obiezione minima

Il motivo più forte per cui il verdetto potrebbe essere sbagliato.
```

## Regole di scrittura

- Ogni reperto confermato ha file e riga, oppure il file e la ragione per
  cui la riga non c'è.
- Segreti oscurati (prime sei cifre e `…`); nessun dato personale copiato.
- Nessuna formula assoluta («è sicura», «è malware»): si scrive che cosa è
  stato visto, con lo stato epistemico (verificato, probabile, da verificare).
- Il verdetto vale per l'impronta indicata: ogni nuova versione richiede una
  nuova verifica, al limite ridotta ai file cambiati.
