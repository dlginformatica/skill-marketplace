#!/usr/bin/env python3
"""Gate paragrafo/capitolo contro contenuti superficiali, vaghi o ripetitivi."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9][A-Za-zÀ-ÖØ-öø-ÿ0-9’'_-]*")
CITATION_RE = re.compile(r"\[[A-Za-z0-9_.:-]+\](?!\()")
NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:km|kwh|kw|v|a|l|%|€|euro|mesi?|anni?|minuti?|ore?)?\b", re.I)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
REFERENCE_RE = re.compile(r"^\s*\[[^\]]+\]:")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def slug(value: str) -> str:
    value = value.lower().replace("à", "a").replace("è", "e").replace("é", "e").replace("ì", "i").replace("ò", "o").replace("ù", "u")
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-") or "section"


def words(text: str) -> list[str]:
    return [item.lower() for item in WORD_RE.findall(text)]


def fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def similarity(left: set[str], right: set[str]) -> float:
    if not left or not right: return 0.0
    return len(left & right) / len(left | right)


def parse_markdown(paths: list[Path]) -> tuple[list[dict], dict[str, dict]]:
    units: list[dict] = []
    chapters: dict[str, dict] = {}
    chapter_id, chapter_title = "front-matter", "Apertura"
    chapter_sequence = paragraph_sequence = 0
    buffer: list[str] = []
    start_line = 1
    current_path = paths[0] if paths else Path("unknown")

    def flush(end_line: int) -> None:
        nonlocal buffer, paragraph_sequence, start_line
        text = "\n".join(buffer).strip()
        buffer = []
        if not text or REFERENCE_RE.match(text) or text.startswith("<!--"):
            return
        cleaned = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text).strip()
        if not cleaned: return
        paragraph_sequence += 1
        unit_id = f"{chapter_id}-p{paragraph_sequence:04d}"
        units.append({"unit_id":unit_id,"chapter_id":chapter_id,"chapter":chapter_title,"path":str(current_path),"start_line":start_line,"end_line":end_line,"text":cleaned,"sha256":fingerprint(cleaned)})

    for path in paths:
        current_path = path
        lines = path.read_text(encoding="utf-8").splitlines()
        fenced = False
        for index, line in enumerate(lines, 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
            if fenced:
                continue
            heading = HEADING_RE.match(line)
            if heading:
                flush(index - 1)
                if len(heading.group(1)) <= 2:
                    chapter_sequence += 1
                    paragraph_sequence = 0
                    chapter_title = re.sub(r"\{#[^}]+\}", "", heading.group(2)).strip()
                    chapter_id = f"chapter-{chapter_sequence:03d}-{slug(chapter_title)[:40]}"
                    chapters[chapter_id] = {"chapter_id":chapter_id,"title":chapter_title,"path":str(path),"heading_line":index}
                start_line = index + 1
                continue
            if not line.strip():
                flush(index - 1)
                start_line = index + 1
            else:
                if not buffer: start_line = index
                buffer.append(line)
        flush(len(lines))
    return units, chapters


def deterministic_scores(unit: dict, all_sets: list[set[str]], index: int, config: dict) -> tuple[dict, dict]:
    token_list = words(unit["text"])
    token_set = set(token_list)
    count = len(token_list)
    citations = len(CITATION_RE.findall(unit["text"]))
    specifics = len(NUMBER_RE.findall(unit["text"]))
    lower = unit["text"].lower()
    vague = sum(lower.count(item.lower()) for item in config.get("vague_phrases", []))
    filler = sum(lower.count(item.lower()) for item in config.get("filler_phrases", []))
    decision = sum(lower.count(item.lower()) for item in config.get("decision_terms", []))
    max_similarity = max((similarity(token_set, other) for position, other in enumerate(all_sets) if position != index), default=0.0)
    min_words = config.get("minimum_words_standard_paragraph", 55)
    substance = min(10.0, 4 + count / max(1, min_words) * 4 + min(2, specifics * .5))
    specificity = min(10.0, 4 + min(4, specifics * .8) + min(2, citations * .7))
    evidence = min(10.0, 3 + min(7, citations * 2.2 + specifics * .3))
    buyer_utility = min(10.0, 4 + min(4, decision * .8) + min(2, specifics * .3))
    novelty = max(0.0, min(10.0, 10 * (1 - max_similarity)))
    penalty = vague * .7 + filler * 1.2
    scores = {"substance":max(0,substance-penalty),"specificity":max(0,specificity-penalty),"evidence":max(0,evidence-penalty/2),"buyer_utility":max(0,buyer_utility-penalty),"novelty":max(0,novelty-penalty)}
    metrics = {"words":count,"citations":citations,"specific_tokens":specifics,"vague_hits":vague,"filler_hits":filler,"decision_hits":decision,"max_similarity":round(max_similarity,3),"lexical_diversity":round(len(token_set)/max(1,count),3)}
    return scores, metrics


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit anti-contenuto misero")
    parser.add_argument("--corpus", type=Path, action="append", required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--semantic-review", type=Path, required=True)
    parser.add_argument("--units", type=Path, required=True)
    parser.add_argument("--research-queue", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    args = parser.parse_args()
    config = load(args.config)
    semantic_data = load(args.semantic_review) if args.semantic_review.is_file() else {"reviews":[]}
    semantic = {item["unit_id"]: item for item in semantic_data.get("reviews", [])}
    units, chapters = parse_markdown(args.corpus)
    token_sets = [set(words(item["text"])) for item in units]
    red_units: list[dict] = []
    chapter_units: dict[str, list[dict]] = defaultdict(list)
    evaluated = []
    for index, unit in enumerate(units):
        deterministic, metrics = deterministic_scores(unit, token_sets, index, config)
        review = semantic.get(unit["unit_id"])
        role = review.get("role", "unreviewed") if review else "unreviewed"
        if role in {"transition", "definition", "callout", "caption"} and review and review.get("exhaustive_for_scope"):
            deterministic["substance"] = max(deterministic["substance"], 8)
            deterministic["specificity"] = max(deterministic["specificity"], 8)
            deterministic["evidence"] = max(deterministic["evidence"], 8)
            deterministic["buyer_utility"] = max(deterministic["buyer_utility"], 8)
        semantic_scores = review.get("scores", {}) if review else {}
        combined = {key: round((value * .55 + float(semantic_scores.get(key, 0)) * .45), 2) for key, value in deterministic.items()}
        overall = round(sum(combined.values()) / len(combined), 2)
        minimum_dimension = min(combined.values())
        exhaustive = bool(review and review.get("exhaustive_for_scope"))
        scoped_role = role in {"transition", "definition", "callout", "caption", "navigation", "reference"}
        paragraph_threshold = min(7.0, config.get("minimum_paragraph_score", 8)) if scoped_role else config.get("minimum_paragraph_score", 8)
        status = "green" if review and exhaustive and overall >= paragraph_threshold and minimum_dimension >= config.get("minimum_dimension_score", 6) else "red"
        item = {**unit,"role":role,"metrics":metrics,"deterministic_scores":{key:round(value,2) for key,value in deterministic.items()},"semantic_scores":semantic_scores,"scores":combined,"overall":overall,"exhaustive_for_scope":exhaustive,"status":status,"gaps":review.get("gaps", []) if review else ["revisione semantica mancante"],"research_queries":review.get("research_queries", []) if review else [f"{unit['chapter']} modello mercato model year fonte"]}
        evaluated.append(item); chapter_units[unit["chapter_id"]].append(item)
        if status == "red": red_units.append(item)
    chapter_results = []
    for chapter_id, info in chapters.items():
        items = chapter_units.get(chapter_id, [])
        chapter_text = " ".join(item["text"] for item in items).lower()
        total_words = sum(item["metrics"]["words"] for item in items)
        citations = sum(item["metrics"]["citations"] for item in items)
        average = round(sum(item["overall"] * max(1,item["metrics"]["words"]) for item in items)/max(1,sum(max(1,item["metrics"]["words"]) for item in items)),2)
        rules = [rule for rule in config.get("chapters", []) if re.search(rule.get("heading_regex", "$^"), info["title"], re.I)]
        missing_topics = [topic for rule in rules for topic in rule.get("required_topics", []) if not re.search(topic, chapter_text, re.I)]
        rule_failures = []
        for rule in rules:
            if total_words < rule.get("minimum_words", 0): rule_failures.append(f"parole {total_words} < {rule['minimum_words']}")
            if citations < rule.get("minimum_citations", 0): rule_failures.append(f"citazioni {citations} < {rule['minimum_citations']}")
        red_share = sum(1 for item in items if item["status"] == "red") / max(1,len(items))
        status = "green" if items and average >= config.get("minimum_chapter_score",8) and red_share <= config.get("maximum_red_paragraph_share",0) and not missing_topics and not rule_failures else "red"
        chapter_results.append({**info,"paragraphs":len(items),"words":total_words,"citations":citations,"score":average,"red_share":round(red_share,3),"missing_topics":sorted(set(missing_topics)),"rule_failures":rule_failures,"status":status})
    semantic_coverage = len(semantic)/max(1,len(units))
    overall_status = "VERDE" if units and not red_units and all(item["status"]=="green" for item in chapter_results) and (not config.get("semantic_review_required") or semantic_coverage >= 1) else "ROSSO"
    queue = {"schema_version":1,"overall":overall_status,"gaps":[]}
    for position, item in enumerate(red_units,1):
        queue["gaps"].append({"gap_id":f"gap-{position:04d}","unit_id":item["unit_id"],"chapter":item["chapter"],"path":item["path"],"lines":[item["start_line"],item["end_line"]],"severity":"critical" if item["overall"]<6 else "major","missing":item["gaps"],"queries":item["research_queries"],"preferred_source_classes":["official","instrumented_test","regulator","technical"],"status":"open","excerpt":item["text"][:500]})
    payload = {"overall":overall_status,"paragraphs":len(units),"red_paragraphs":len(red_units),"chapters":len(chapter_results),"red_chapters":sum(1 for item in chapter_results if item["status"]=="red"),"semantic_coverage":round(semantic_coverage,3),"units":evaluated,"chapter_results":chapter_results}
    for path, data in ((args.units,{"schema_version":1,"units":evaluated}),(args.research_queue,queue),(args.json_report,payload)):
        path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report = ["# Gate anti-contenuto misero",f"\n**Esito: {overall_status}**\n","| Metrica | Valore |","|---|---:|",f"| Paragrafi | {len(units)} |",f"| Paragrafi rossi | {len(red_units)} |",f"| Capitoli | {len(chapter_results)} |",f"| Capitoli rossi | {payload['red_chapters']} |",f"| Copertura semantica | {semantic_coverage:.0%} |","\n## Capitoli\n","| Capitolo | Parole | Citazioni | Punteggio | Rossi | Esito |","|---|---:|---:|---:|---:|---|"]
    report.extend(f"| {item['title']} | {item['words']} | {item['citations']} | {item['score']:.2f} | {item['red_share']:.0%} | {item['status'].upper()} |" for item in chapter_results)
    report.extend(["\n## Paragrafi da revisionare\n"] + ([f"- `{item['unit_id']}` · {item['chapter']} · righe {item['start_line']}–{item['end_line']} · {item['overall']:.2f}/10 · {', '.join(item['gaps'])}" for item in red_units] or ["Nessuno."]))
    args.report.parent.mkdir(parents=True,exist_ok=True); args.report.write_text("\n".join(report)+"\n",encoding="utf-8")
    print(f"{overall_status} — {len(units)} paragrafi — {len(red_units)} rossi — {payload['red_chapters']} capitoli rossi")
    return 0 if overall_status == "VERDE" else 1


if __name__ == "__main__":
    sys.exit(main())
