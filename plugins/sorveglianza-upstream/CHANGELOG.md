# CHANGELOG — sorveglianza-upstream

## 1.1.0 — 2026-12-07

- **Registro esteso a tutto il catalogo (B1).** Nuovo `esempi/registro-catalogo.json` con 14 voci: 11 sorvegliate (beccaria, MHC-C, CLI-Anything, Craft Anything, handoff, prompt-master, camera-di-consiglio, REA come repository e come pacchetto npm, graphifyy e hyperresearch su PyPI) e 3 candidate senza versione di derivazione accertata (Agentic-SEO, panucci-ricerca-sentenze, italia-corpus).
- **Metodi che funzionano dalla sessione (B3).** `scripts/controlla_upstream.py` accetta `metodo`: `pypi`, `npm` (ultima versione pubblicata) e `git-head` (commit del ramo con `git ls-remote`, argomenti in lista, solo indirizzi https). Il metodo con manifesto JSON resta invariato.
- **Bollettini (B2).** Lo script non usa i bollettini come fonte (nessuna occorrenza nel codice); nota in `references/ricetta-conversione.md` sulla dismissione del servizio indicata dalla revisione [DA VERIFICARE].
- **Testo a monte come dato (SEC1)** e licenza dichiarata (B4): proprietaria, Gaetano Giarrusso. Manutentore negli esempi: Gaetano Giarrusso (mandato dell'11 giugno 2026).
- **Prove (7 dicembre 2026).** `--selftest`: 19/19 superati (14 precedenti più 5 nuovi sui metodi). Controllo reale sul registro del catalogo: 8 voci ALLINEATO (beccaria 4.3.1, CLI-Anything, Craft Anything, handoff, prompt-master, camera-di-consiglio, rea-agents 7.0.0, hyperresearch 0.13.3) e 3 AGGIORNAMENTO DISPONIBILE: MHC-C 0.2.0 contro 0.1.0 (candidato già in `mhc-c/rilasci/`), repository REA `079ae27` contro `d0e94a1` (pacchetto npm invariato), graphifyy 0.9.127 contro 0.9.125. Codice d'uscita 10.
- Riga di identità della copia in questo file (sotto).

---

IDENTITÀ: sorveglianza-upstream v1.1.0 — codice 5ECBDC — gate 2026-12-07
