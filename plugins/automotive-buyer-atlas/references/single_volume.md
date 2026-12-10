# Modalità volume unico

Impostare `publication.output_mode` su `single-volume` per produrre un’opera unica che comprenda parti comuni, tutte le vetture attive, appendici consolidate e confronti incrociati. `also_emit_separate_volumes=true` conserva anche i volumi separati.

Usare `single_volume_config.json` e `scripts/assemble_single_volume.py`. L’assemblatore non modifica i sorgenti: concatena in ordine dichiarato, demota le intestazioni, deduplica definizioni citazionali identiche, rifiuta label con destinazioni conflittuali e registra SHA-256 di ogni input. Ogni sezione deve avere un ID unico.

Il gate `scripts/audit_single_volume.py` verifica tutti i veicoli attivi, appendici e confronti obbligatori, ordine, marker, hash input e conflitti. Il volume risultante attraversa primo ciclo contenuti, gate fotografie/media/catalogo/simulatori, secondo ciclo PDF e conformità 1–10. Non usare il volume unico per nascondere dati mancanti di un veicolo dietro contenuti comuni.
