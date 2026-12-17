# CHANGELOG

| Campo | Valore |
|---|---|
| Titolo | Registro delle variazioni della skill `claude-bridge-skill` |
| Versione | 1.0.0 |
| Data | 2026-12-17 |
| Autori | Redatto con Claude per Gaetano Giarrusso |
| Classificazione | USO INTERNO |

## 1.0.0 — 2026-12-17

Prima versione.

- Motore `cbridge` di Claude Bridge 4.0.0 incluso senza modifiche, con le impronte in
  `scripts/motore/PROVENIENZA.json`. Le interfacce grafiche `gui.py`, `gui4.py` e `tray.py`
  sono escluse.
- `scripts/cbs.py`: ingresso unico.
  - Passa i comandi al motore.
  - Blocca, con codice 4, le funzioni che richiedono l'app: `gui`, `tray`,
    `service install`, `comandi install`, `mcp install`, `update`.
  - Aggiunge `cartella`, `ambiente --file`, `funzioni` e `versione`.
- `scripts/cbs_cartella.py`: punto di scambio su cartella condivisa (formato
  `cbridge-hub/1`).
  - Registri per PC firmati con HMAC-SHA256.
  - Piega deterministica con compare-and-swap e copie di conflitto.
  - Contenuti deduplicati per impronta.
  - Pubblicazione di ambiente e catalogo.
  - Pulizia verso un cestino.
- Sei riferimenti, tra cui la mappa RF-01…RF-75 con lo stato skill, cartella o app.
- 13 test con due PC simulati.

IDENTITÀ: claude-bridge-skill v1.0.0 — codice 7B5405 — gate 2026-12-17
