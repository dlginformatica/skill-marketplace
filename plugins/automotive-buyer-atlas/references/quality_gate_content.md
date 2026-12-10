# Gate contenuti: loop obbligatorio

## Hard gate

Tutti devono essere verdi:

| Controllo | Soglia |
|---|---:|
| Requisiti dell'utente coperti | 100% o blocco documentato |
| Claim critici con fonte A/B | 100% |
| Citazioni definite/usate | 100% / 100% |
| Segnaposto o percorsi locali | 0 |
| Paragrafi o frasi lunghe duplicate | 0 |
| Conflitti model year irrisolti | 0 |
| Dataset senza URL/data/mercato | 0 righe usate nei risultati |
| Grafici da dati non curati | 0 |
| Recensioni/ratings inventati | 0 |
| Test software falliti | 0 |
| Paragrafi/capitoli sotto soglia di profondità | 0 critici/alti |
| Volume unico incompleto o non sincronizzato | 0 sezioni mancanti |
| ID/rimandi/token editoriali orfani o page-map obsoleta | 0 |

## Loop

1. Eseguire validatori automatici e revisione indipendente per capitolo.
2. Classificare rilievi critici, alti, medi e stilistici.
3. Rivalidare critici/alti contro fonti originali.
4. Applicare solo correzioni con frammento univoco o modifica manuale verificata.
5. Riassemblare e rieseguire l'intero gate.
6. Uscire soltanto quando tutti gli hard gate sono verdi e la matrice requisiti è completa.

## Esecuzione deterministica

Usare `scripts/audit_content.py` con uno o più argomenti `--corpus`. Gli input obbligatori sono configurazione, matrice requisiti, registro dei claim critici e risultati software; il registro dataset è obbligatorio quando esistono dati tabellari usati nei risultati. I template sono `templates/content_requirements.example.json`, `templates/evidence_registry.example.json` e `templates/software_results.example.json`.

Il report Markdown e il JSON devono essere archiviati con l'impronta SHA-256 del corpus. Allegare come gate esterni obbligatori fotografia, simulatori, integrità catalogo, moduli estesi (`media/aftermarket/10+10/buyer/slide`), volume unico quando attivo, profondità paragrafo/capitolo, ciclo ricerca/riscrittura, design editoriale 10/10, running matter e database editoriale. Un exit code diverso da zero mantiene il loop aperto. Correggere corpus, dataset o registri probatori; non ridurre soglie, rimuovere requisiti o classificare un claim come non critico soltanto per ottenere verde.

“Top” significa: fatto verificato, limite esplicito, nessun claim oltre la prova e tutte le richieste rappresentate. Non significa fingere completezza dove il dato non esiste.
