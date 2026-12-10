# GUI, manuale e interfacce HTML

- **GUI** (`python scripts/capsule_gui.py`): cabina di comando tkinter con
  una scheda per attivita' (cattura, ripristino, migrazione, merge,
  preflight, esporta skill/plugin, ambiente backup con anteprima inventario,
  ambiente restore, sync), selettori di file, Prova a secco / Applica e log
  live. La GUI e' PARTE della skill — vive in scripts/, e' versionata,
  validata e distribuita nel pacchetto — mai un'applicazione separata: ogni
  nuova attivita' diventa una scheda della stessa finestra. Aiuti alla
  compilazione: menu' dei modelli noti nella scheda Migrazione (editabile)
  e auto-compilazione dei campi vuoti alla scelta di cartelle e capsule
  (mai sovrascrittura di valori gia' inseriti). Pulsante «Aggiorna…»:
  rileva l'ultima release nella cartella del progetto (upgrade.py), riavvia
  la GUI dalla versione nuova e apre lo zip per Impostazioni → Capabilities
  (il caricamento in Cowork resta all'utente). Proponila quando l'utente vuole
  operare da solo o ripetutamente; richiede tkinter (su Linux minimale:
  python3-tk), altrimenti messaggio d'installazione ed exit 2.
- **Manuale** (`MANUALE.md` nella radice della skill): riferimento completo
  di tutti i modi, opzioni, exit code, FAQ e troubleshooting. Quando una
  domanda dell'utente riguarda l'uso della skill, attingi da li' e offrine
  l'apertura.

## Interfacce HTML

- `CAPSULE_VIEWER.html` (nel bundle, generato da `assets/viewer-template.html`):
  dashboard offline della capsula. Sei schede: Inventario (filtri per testo,
  ruolo, payload; ordinamento per colonna; totali), Governo (file, deroghe,
  configurazione di cattura usata), Ambiente (OS, runtime, compilatori, librerie
  ricercabili, stato della sessione d'origine), Sintesi, Componenti (skill,
  allegati, documenti e strumenti incorporati, con file e hash), Ripristino
  (istruzioni e checklist interattiva). Proponilo ogni volta che l'utente vuole
  "vedere cosa c'e'" in una capsula.
- `assets/configurator.html`: form per costruire o modificare il
  `capsule.config.json`, compreso l'elenco dei componenti da incorporare
  (import di config esistenti incluso). Proponilo quando l'utente vuole
  controllare in dettaglio cosa entra nella capsula.

Entrambe le pagine funzionano da `file://`, senza rete e senza dipendenze.
