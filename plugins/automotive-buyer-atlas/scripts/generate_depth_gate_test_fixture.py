#!/usr/bin/env python3
"""Genera fixture non editoriale per il gate anti-contenuto misero."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def dump(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def review(unit_id: str, role: str, scores: dict, exhaustive: bool, gaps: list[str], queries: list[str]) -> dict:
    return {"unit_id":unit_id,"role":role,"scores":scores,"exhaustive_for_scope":exhaustive,"gaps":gaps,"research_queries":queries,"required_source_classes":["official","instrumented_test"],"reviewer_note":"Fixture software; non usare come contenuto editoriale."}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(); args.output.mkdir(parents=True, exist_ok=True)
    prefix = "chapter-001-pubblicazione-campione"
    second = "chapter-002-software-e-difetti"
    before = """# Pubblicazione campione

La prova strumentale ha misurato 21,8 kWh/100 km a 130 km/h con temperatura di 18 °C, pneumatici di serie e batteria precondizionata. Il test ha ripetuto il percorso tre volte e indica uno scarto del 6% fra passaggi; per il buyer ciò significa verificare consumo, meteo e metodo prima di confrontare l’autonomia dichiarata [TEST-01]. Il valore non va esteso ad altre versioni senza controllare batteria, cerchi e software [MAN-02].

La sezione seguente distingue il dato verificato dalle segnalazioni ancora prive di conferma.

In generale l’auto è molto interessante e offre buona qualità. Ci sono numerosi vantaggi e vari aspetti da considerare; dipende dalle esigenze e vale la pena informarsi meglio.

È importante sottolineare che il comfort è importante. Come già detto il comfort è importante e, come accennato in precedenza, il comfort resta importante. In conclusione possiamo dire che il comfort è importante, senza dubbio, per molti aspetti e per numerosi vantaggi.

## Software e difetti

Il software può avere problemi. Alcuni utenti segnalano anomalie, ma la situazione cambia e conviene verificare.
"""
    after = """# Pubblicazione campione

La prova strumentale ha misurato 21,8 kWh/100 km a 130 km/h con temperatura di 18 °C, pneumatici di serie e batteria precondizionata. Il test ha ripetuto il percorso tre volte e indica uno scarto del 6% fra passaggi; per il buyer ciò significa verificare consumo, meteo e metodo prima di confrontare l’autonomia dichiarata [TEST-01]. Il valore non va esteso ad altre versioni senza controllare batteria, cerchi e software [MAN-02].

La sezione seguente distingue il dato verificato dalle segnalazioni ancora prive di conferma.

Il modello MY26 introduce una curva di ricarica diversa dalla MY25: il picco osservato passa da 215 a 280 kW, ma la potenza media 10–80% dipende dal precondizionamento e dalla temperatura [TEST-03]. Prima dell’acquisto occorre controllare VIN, versione software e data di produzione; una vettura non aggiornata può mostrare tempi superiori di 8–12 minuti sullo stesso HPC [MAN-04]. Questo dettaglio incide sui viaggi frequenti, non sull’uso urbano.

Sul comfort, la prova a 110 km/h rileva 67 dB(A) sul sedile anteriore e 69 dB(A) nella seconda fila con pneumatici da 20 pollici [TEST-05]. Il dato aiuta il buyer a confrontare versioni con cerchi diversi; resta necessario verificare pressione, fondo stradale e configurazione, perché il risultato non è trasferibile automaticamente alle ruote da 18 pollici.

## Software e difetti

La versione 5.4.2 distribuita nel mercato UE il 14 maggio 2026 corregge il riavvio dell’infotainment durante CarPlay, mentre non modifica la calibrazione ADAS [REL-06]. Il difetto è classificato medio: non immobilizza l’auto, ma interrompe navigazione e chiamate. Le segnalazioni italiane verificate sono 7 su un campione pubblico non rappresentativo di 63 post; non costituiscono un tasso di incidenza [COM-07]. Prima della consegna il buyer deve chiedere schermata versione, data update e prova di riavvio a freddo.
"""
    (args.output / "before.md").write_text(before, encoding="utf-8")
    (args.output / "after.md").write_text(after, encoding="utf-8")
    config = {"schema_version":1,"minimum_paragraph_score":7.5,"minimum_dimension_score":6,"minimum_chapter_score":7.5,"maximum_red_paragraph_share":0,"semantic_review_required":True,"minimum_words_standard_paragraph":45,"maximum_words_before_structure_warning":320,"duplicate_similarity_threshold":.82,"vague_phrases":["in generale","molto interessante","buona qualità","vale la pena","dipende dalle esigenze","vari aspetti","numerosi vantaggi"],"filler_phrases":["come già detto","come accennato in precedenza","è importante sottolineare che","in conclusione possiamo dire","senza dubbio"],"decision_terms":["buyer","acquisto","verificare","consumo","ricarica","software","difetto","versione","confrontare"],"chapters":[{"heading_regex":"software|difetti","minimum_words":45,"minimum_citations":2,"required_topics":["versione","gravità|classificat","territorio|italian","rimedio|chiedere"]}]}
    dump(args.output / "config.json", config)
    before_reviews = [
        review(f"{prefix}-p0001","substantive",{"substance":9,"specificity":9,"evidence":9,"buyer_utility":9,"novelty":9},True,[],[]),
        review(f"{prefix}-p0002","transition",{"substance":10,"specificity":8,"evidence":8,"buyer_utility":9,"novelty":9},True,[],[]),
        review(f"{prefix}-p0003","substantive",{"substance":2,"specificity":1,"evidence":1,"buyer_utility":2,"novelty":2},False,["dati","fonti","conseguenza buyer"],["modello model year differenze prova"]),
        review(f"{prefix}-p0004","substantive",{"substance":2,"specificity":1,"evidence":1,"buyer_utility":2,"novelty":1},False,["misura comfort","configurazione","confronto"],["modello comfort dB prova strumentale"]),
        review(f"{second}-p0001","substantive",{"substance":2,"specificity":1,"evidence":1,"buyer_utility":3,"novelty":3},False,["versione","gravità","territorio","rimedio"],["modello software release note difetto UE"]),
    ]
    dump(args.output / "before_semantic.json", {"schema_version":1,"reviews":before_reviews})
    after_reviews = [
        review(f"{prefix}-p0001","substantive",{"substance":9,"specificity":9,"evidence":9,"buyer_utility":9,"novelty":9},True,[],[]),
        review(f"{prefix}-p0002","transition",{"substance":10,"specificity":8,"evidence":8,"buyer_utility":9,"novelty":9},True,[],[]),
        review(f"{prefix}-p0003","substantive",{"substance":9,"specificity":9,"evidence":9,"buyer_utility":9,"novelty":9},True,[],[]),
        review(f"{prefix}-p0004","substantive",{"substance":9,"specificity":9,"evidence":9,"buyer_utility":9,"novelty":9},True,[],[]),
        review(f"{second}-p0001","substantive",{"substance":9,"specificity":9,"evidence":9,"buyer_utility":9,"novelty":9},True,[],[]),
    ]
    dump(args.output / "after_semantic.json", {"schema_version":1,"reviews":after_reviews})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
