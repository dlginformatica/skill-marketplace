# File 3MF (`threemf`)

**A che cosa serve.** Descrive, confronta e ripara modelli 3MF per la stampa 3D.

| Voce | Valore |
|---|---|
| Comando | `cli-anything-3mf` |
| Serve | Nessun programma esterno |
| Piattaforme | tutte |
| Uscita JSON | `cli-anything-3mf --json <sottocomando>` (l'opzione va prima del sottocomando) |
| Collaudo del 28 dicembre 2026 | installazione riuscita e comando avviato su Linux; 126 prove unitarie d'origine, nessuna fallita, saltate: 1. Prove eseguite senza il programma reale e senza rete. Uscita reale controllata: piastra 3MF con un foro da 4 mm: foro riconosciuto con `--axis 2` e portato a 6 mm. |

**Avvio.** `python scripts/cli_pronte.py installa threemf`, poi `python scripts/cli_pronte.py esegui threemf -- <argomenti>`. Le istruzioni d'installazione del testo d'origine (`pip install …`, `git clone`, `npx skills add`) non vanno seguite: puntano a pacchetti assenti da PyPI, vecchi o non bloccati.

**Attenzione**

- Il programma d'origine usa la libreria `networkx` senza dichiararla: lo script la aggiunge; installato in altro modo, `inspect` e `resize` non funzionano.

**Correzioni al testo d'origine**

- `inspect` e `resize` cercano i fori lungo l'asse X se non si indica altro: per una piastra appoggiata sul piano aggiungi `--axis 2` (0 = X, 1 = Y, 2 = Z), uguale nei due comandi; zero fori trovati non prova che non ce ne siano.

**Comandi realmente presenti** (rilevati dal programma installato; fanno fede rispetto al testo d'origine)

- `compare`, `info`, `inspect`, `repair`, `resize`

---

## Testo d'origine (inglese, non modificato)

Da `skills/cli-anything-threemf/SKILL.md` di HKUDS/CLI-Anything, commit `34f5195`, licenza Apache-2.0. In caso di contrasto prevale la parte italiana.

````markdown
---
name: "cli-anything-threemf"
description: "3MF mesh geometry editor — detect and resize cylindrical holes, repair meshes, compare 3D printing files. Works with BambuStudio and PrusaSlicer 3MF files."
---

# cli-anything-3mf

3MF mesh geometry editor for 3D printing files.

## Installation

```bash
pip install git+https://github.com/HKUDS/CLI-Anything.git#subdirectory=3MF/agent-harness
```

## Commands

```bash
# Show mesh info (vertices, faces, bounding box, watertight status, volume)
cli-anything-3mf info <file.3mf>

# Detect cylindrical holes (center, diameter, confidence)
cli-anything-3mf inspect <file.3mf>

# Resize holes to target diameter
cli-anything-3mf resize <file.3mf> --hole 0 --hole 1 --diameter 4.2 -o output.3mf

# Fix mesh issues (degenerate faces, duplicate vertices, normals)
cli-anything-3mf repair <file.3mf> -o repaired.3mf

# Compare two 3MF files
cli-anything-3mf compare <file1.3mf> <file2.3mf>
```

## JSON Output

All commands support `--json` for machine-readable output:

```bash
cli-anything-3mf --json inspect model.3mf
```

## Key Features

- Detects cylindrical holes via multi-plane cross-section analysis
- Resizes holes by radial vertex scaling (preserves mesh topology)
- Preserves slicer metadata (BambuStudio, PrusaSlicer) during file repack
- Repairs degenerate faces and duplicate vertices after modification
- Works with any 3MF file conforming to the 3MF Core Specification
````
