# Conformità 1–10 di una pubblicazione esistente

Usare questa funzione in modalità `review-existing`. Inizializzare l’assessment da `templates/compliance_requirements.example.json`, raccogliere evidenze e assegnare i punteggi delle sole dimensioni previste. Lo script calcola il livello requisito per requisito, per area e complessivo.

| Livello | Interpretazione ancorata |
|---:|---|
| 1–2 | Requisito assente, inutilizzabile o senza prova |
| 3–4 | Presenza minima con lacune critiche o dato non affidabile |
| 5–6 | Conformità parziale; utilizzabile con revisione materiale |
| 7–8 | Conformità alta; restano lacune limitate o aggiornamenti |
| 9 | Conformità eccellente, verificata e sostanzialmente completa |
| 10 | Conformità piena: completezza, prova, freschezza, qualità e funzione tutte verificate |

Le dimensioni sono `coverage`, `evidence`, `freshness`, `quality` e `functionality`. Ogni requisito specifica quali usare. Un requisito non applicabile è escluso soltanto con motivazione. Un hard gate rosso limita il requisito a 3/10 e può imporre un tetto al livello complessivo; una media alta non può nascondere fotografia, fonti, software o PDF non conformi.

Eseguire `scripts/init_compliance_assessment.py`, compilare assessment e gate status, quindi `scripts/score_publication_compliance.py`. Dopo la revisione eseguire di nuovo e confrontare con `scripts/compare_compliance_reports.py`. Conservare evidenze, report JSON/Markdown e delta nell’handoff.
