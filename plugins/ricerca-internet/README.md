---
titolo: Skill ricerca-internet — README
versione: 1.0.0
data: 2026-08-06
classificazione: USO INTERNO
---

# Skill ricerca-internet — README

## Sintesi

Skill autosufficiente per la ricerca su internet strutturata, versionata e tracciabile, in due modalità dichiarate: `fonti` (informazioni, registro fonti con affidabilità 1-5, bibliografia versionata, trascrizioni, fact-checking) e `materiale` (prodotti acquistabili, whitelist geografica IT → EU → mondo, verifica di acquistabilità in quattro passaggi, liste materiali e BoM versionate).

Nasce dalla fusione delle due skill gemelle `ricerca-informazioni-internet` 1.0.1 e `ricerca-materiale-acquistabile` 1.0.1, che condividevano piano, versionamento a grafo, quality gate e schema di registro. Vedi `CHANGELOG.md` per la provenienza puntuale.

## Layout

```
ricerca-internet/
├── SKILL.md                 Router di modalità + nucleo comune
├── PROMPTPACK.md            Profilo d'agente comune + per modalità
├── README.md                Questo file
├── CHANGELOG.md             Storico e provenienza
├── MANIFEST.md              Inventario con byte e SHA-256
├── LICENSE.txt              Licenza d'uso
├── commands/
│   ├── ricerca-fonti.md         Comando sessione modalità fonti
│   └── ricerca-materiale.md     Comando sessione modalità materiale
├── docs/
│   ├── comune/
│   │   ├── versionamento.md     Grafo r.x.y / l.x.y e SHA-256
│   │   └── schema-database.md   Schema SQLite delle due modalità
│   ├── fonti/
│   │   ├── protocollo-ricerca.md      Manuale operativo modalità fonti
│   │   ├── tassonomia-piattaforme.md  12 classi chiuse
│   │   └── schema-affidabilita.md     Scheda decisionale 1-5
│   └── materiale/
│       ├── protocollo-verifica-acquistabilita.md  Manuale operativo
│       ├── whitelist-piattaforme-it.md     Tier 1 — 17 piattaforme
│       ├── whitelist-piattaforme-eu.md     Tier 2 — 18 piattaforme
│       ├── whitelist-piattaforme-mondo.md  Tier 3 — 12 piattaforme
│       ├── priorita-fattura-elettronica.md Regime IVA e fattura
│       └── categorie-merceologiche.md      Vocabolario chiuso
├── scripts/
│   ├── init_db.py              Schema SQLite, --modalita fonti|materiale|entrambe
│   ├── build_registro.py       Bibliografia o lista versionata, --modalita
│   ├── quality_gate.py         Quality gate, --modalita
│   ├── search_web_targeted.py  Query site-restricted (fonti)
│   ├── fetch_youtube_transcript.py  Trascrizione via yt-dlp (fonti)
│   ├── classifica_piattaforma.py    Tier e fattura attesa (materiale)
│   ├── verifica_link.py             Protocollo 4 passaggi (materiale)
│   └── README.md               Documentazione script
├── templates/
│   ├── fonti/{registro-fonti.yaml.tpl, piano-ricerca.md.tpl}
│   └── materiale/{lista-materiale.yaml.tpl, piano-approvvigionamento.md.tpl}
└── examples/
    ├── example-registro-fonti.yaml
    └── example-lista-materiale.yaml
```

## Installazione

Copiare la cartella `ricerca-internet/` come pattern di skill nel progetto chiamante o in `~/.claude/skills/`. Creare nel progetto la cartella di lavoro della modalità usata (`fonti/` o `lista_materiale/`) e istanziarvi il template di registro corrispondente. Inizializzare il database con `python scripts/init_db.py --db 03_DATABASE/editorial.sqlite`. Dichiarare la dipendenza dalla skill nel `PLAN.md` del progetto chiamante.

## Dipendenze esterne

Python 3.10 o superiore con `pyyaml` (obbligatorio per builder e quality gate); `requests` e `beautifulsoup4` solo per usi avanzati. `yt-dlp` 2026.3.17 o superiore nel PATH per le trascrizioni video. SQLite 3.40 o superiore. `verifica_link.py` usa la sola libreria standard (`urllib.request`).

## Verifiche rapide

Tutti gli script unificati hanno un self-test offline, senza rete e senza scrivere fuori da `/tmp`:

```bash
python scripts/init_db.py --selftest
python scripts/build_registro.py --selftest
python scripts/quality_gate.py --selftest
python scripts/verifica_link.py --selftest
```

## Comportamento universale

La skill è agnostica rispetto al dominio (dichiarato nel piano di sessione), al progetto chiamante (tutti gli script accettano path e nome progetto) e alla lingua dei contenuti. In modalità `materiale` non esegue acquisti: cerca, verifica, registra; la decisione di acquisto resta all'operatore.

## Riferimenti

Origine storica del sistema: `STATUS.md` del progetto origine (repository interno del titolare), milestone M3.J, M3.K, M3.L, M3.M. Whitelist aggiornate: `docs/materiale/whitelist-piattaforme-{it,eu,mondo}.md`. Modifiche: `CHANGELOG.md`.

Fine README skill ricerca-internet versione 1.0.0.
