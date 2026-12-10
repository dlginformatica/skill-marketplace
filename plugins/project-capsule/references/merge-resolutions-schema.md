# Schema delle risoluzioni di merge

Riferimento dei due file scambiati fra `merge.py` e la sessione: l'elenco
macchina dei conflitti prodotto dalla prova a secco e il file di risoluzioni
costruito dopo la mediazione con l'utente.

## merge-conflicts.json (prodotto dallo script)

Schema `project-capsule-merge-conflicts/1.0`. Salvato con `--plan-out FILE`
in prova a secco e sempre, a consuntivo, nella destinazione dopo `--apply`.

```
{
  "schema": "project-capsule-merge-conflicts/1.0",
  "generated_utc": "2026-06-10T09:00:00Z",
  "sources": ["s1-alfa", "s2-beta", "s3-gamma"],
  "conflict_count": 2,
  "conflicts": [
    {
      "path": "docs/relazione.md",
      "governance": false,
      "variants": [
        {"source": "s1-alfa", "sha256": "…", "bytes": 1024, "mtime": 1760000000},
        {"source": "s2-beta", "sha256": "…", "bytes": 2048, "mtime": 1760100000}
      ]
    }
  ],
  "ambiguities": {
    "case_collisions": [["Note.md", "note.md"]],
    "not_mergeable": ["capsula X: 3 file inventariati ma non incorporati …"],
    "duplicate_content": [
      {"sha256": "…", "occurrences": [{"path": "a/f.pdf", "source": "s1-alfa"},
                                       {"path": "b/f.pdf", "source": "s2-beta"}]}
    ]
  }
}
```

I conflitti con `"governance": true` riguardano file di governo (CLAUDE.md,
BRIEF.md, …): la mediazione li tratta sempre esplicitamente e la sintesi del
governo unificato spetta alla sessione, non allo script.

## merge-resolutions.json (costruito dopo la mediazione)

Schema `project-capsule-merge-resolutions/1.0`. Passato con `--resolve` in
`--apply` con strategia `manual`. Ogni conflitto deve essere coperto: voci
mancanti → exit 1 senza alcuna scrittura.

```
{
  "schema": "project-capsule-merge-resolutions/1.0",
  "resolutions": [
    {"path": "docs/relazione.md", "action": "take", "source": "s2-beta"},
    {"path": "CLAUDE.md",         "action": "keep-all"},
    {"path": "tmp/appunti.txt",   "action": "skip"}
  ]
}
```

| Azione | Effetto |
| --- | --- |
| `take` | Vince la variante della sorgente indicata in `source` (etichetta esatta, es. `s2-beta`). |
| `keep-all` | Tutte le varianti vengono scritte, rinominate con l'etichetta prima dell'estensione: `relazione.__s1-alfa.md`, `relazione.__s2-beta.md`, … |
| `skip` | Nessuna variante viene scritta; il conflitto resta documentato nel rapporto. |

## Strategie automatiche

In alternativa alla mediazione: `--strategy newest` (vince il `mtime` più
recente) o `--strategy priority` (vince la sorgente che compare prima
nell'ordine dei `--source`). Gli esiti sono comunque tabellati in
MERGE_REPORT.md e tracciati in `merge-provenance.json`
(`project-capsule-merge-provenance/1.0`: per ogni file scritto, hash,
sorgenti d'origine e risoluzione applicata).
