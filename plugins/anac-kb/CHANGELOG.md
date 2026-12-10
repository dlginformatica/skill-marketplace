# CHANGELOG — anac-kb

## 1.1.0 — 2026-12-07 (piano di upgrade del catalogo, ondata 1)

Prima versione numerata: la copia installata il 21 ottobre 2026 non dichiarava versione (rilievo B5) e si considera 1.0.

- **Pubblicazione come artifact** (rilievo critico B1): la pagina di consultazione si pubblica intera, a partire da `<!DOCTYPE html>`; l'istruzione precedente chiedeva di togliere `html`, `head` e `body`, l'opposto di quanto richiede lo strumento attuale.
- **App Studio** (B2): oltre all'uso locale con chiave API, possibile pagina pubblicata che interroga Claude dove la piattaforma lo consente, da verificare prima di proporla.
- **Filtri** (B4, B7, proposta 4.3): tabella spostata in `reference/filtri.md`, con la tipologia «Comunicati del Presidente della Camera Arbitrale» e l'intervallo degli anni senza anno finale scritto; fonte di verità `tassonomia --aggiorna`.
- **Versione e identità** (B5): `metadata.version` e riga di identità in `reference/filtri.md`; dichiarazione di caricamento.
- **Modello** (B6): non più scritto nel comando; si usa il Sonnet più recente disponibile all'utente.
- **Confini** (B8) con vigilanza-anac, trasparenza-anac e autovalutazione-stazione-appaltante, anche nella description.
- **Vigenza** (proposta 4.5): ogni risposta operativa riporta la data di verifica della vigenza.
- **Sicurezza**: impronta SHA-256 del toolkit controllata prima dell'esecuzione (SEC1); chiave API solo da variabile d'ambiente, mai nel comando (SEC2); versioni delle dipendenze con intervalli (SEC3); pseudonimizzazione predefinita nei deliverable che circolano (SEC4).
- Da fare: includere `anac_kb.py` nella cartella `scripts/` della skill e la suite nel backup (B3): il toolkit non è presente nei file del progetto e va recuperato dal pacchetto `anac-kb-suite-v1.0.zip` dell'utente.
