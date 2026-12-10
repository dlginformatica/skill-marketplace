# Ciclo di vita seamless del catalogo

Usare `scripts/catalog_transaction.py`. Prima di `add`, `archive` o `restore`, creare snapshot completo dei JSON coinvolti e journal. Scrivere con file temporanei e commit atomico.

`add` crea un nuovo `vehicle_id` e scaffold dipendenti. `archive` è una rimozione logica: imposta `lifecycle_status=archived`, conserva record e impedisce nuovi calcoli per default. `restore` riattiva lo stesso ID. Non riutilizzare un ID per un altro veicolo.

Rieseguire `scripts/audit_catalog_integrity.py` dopo ogni operazione. Qualunque FK orfana, ID duplicato o perdita di record provoca rollback. Scenari, offerte, fonti e risultati storici restano leggibili per veicoli archiviati.
