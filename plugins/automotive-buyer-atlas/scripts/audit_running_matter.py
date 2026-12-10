#!/usr/bin/env python3
import argparse, json, re, sqlite3, subprocess
from pathlib import Path


def normalized(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip().casefold()


parser = argparse.ArgumentParser(description="Verifica testatine, piè pagina, revisione e numerazione PDF")
parser.add_argument("--pdf", type=Path, required=True)
parser.add_argument("--db", type=Path, required=True)
parser.add_argument("--publication-id", required=True)
parser.add_argument("--report", type=Path, required=True)
parser.add_argument("--json", dest="json_report", type=Path, required=True)
args = parser.parse_args()
conn = sqlite3.connect(args.db); conn.row_factory = sqlite3.Row
publication = conn.execute("SELECT * FROM publications WHERE id=?", (args.publication_id,)).fetchone()
if not publication: raise SystemExit("Pubblicazione inesistente")
info = subprocess.run(["pdfinfo", str(args.pdf)], check=True, capture_output=True, text=True).stdout
match = re.search(r"^Pages:\s+(\d+)", info, re.M)
if not match: raise SystemExit("Numero pagine PDF non disponibile")
total = int(match.group(1)); revision = int(publication["revision"]); revision_label = publication["revision_label"]
header_parts = [publication["title"]]
if publication["output_mode"] != "single_volume":
    header_parts.append(publication["publication_type"])
    if publication["volume_title"]: header_parts.append(publication["volume_title"])
expected_header = normalized(" · ".join(header_parts)); failures=[]
for page in range(1, total + 1):
    text = subprocess.run(["pdftotext","-f",str(page),"-l",str(page),"-layout",str(args.pdf),"-"],check=True,capture_output=True,text=True).stdout
    flat = normalized(text)
    if expected_header not in flat: failures.append({"page":page,"field":"header","expected":" · ".join(header_parts)})
    if normalized(f"{revision_label} {revision}") not in flat: failures.append({"page":page,"field":"revision","expected":f"{revision_label} {revision}"})
    if not re.search(rf"\b{page}\s*/\s*{total}\b", flat): failures.append({"page":page,"field":"pagination","expected":f"{page} / {total}"})
build = conn.execute("SELECT publication_revision,status FROM builds WHERE publication_id=? ORDER BY created_at DESC LIMIT 1",(args.publication_id,)).fetchone(); conn.close()
if not build or int(build["publication_revision"]) != revision or build["status"] != "stable": failures.append({"page":None,"field":"page_map","expected":f"stable revision {revision}"})
status = "VERDE" if not failures else "ROSSO"; payload={"overall":status,"publication_id":args.publication_id,"output_mode":publication["output_mode"],"revision":revision,"pages":total,"checked_pages":total,"failures":failures}
args.json_report.parent.mkdir(parents=True,exist_ok=True); args.json_report.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
args.report.parent.mkdir(parents=True,exist_ok=True); args.report.write_text(f"# Gate testatine e piè pagina\n\n**Esito: {status}**\n\n| Metrica | Valore |\n|---|---:|\n| Pagine verificate | {total} |\n| Revisione | {revision_label} {revision} |\n| Rilievi | {len(failures)} |\n\n" + ("Nessun rilievo.\n" if not failures else "\n".join(f"- Pagina {item['page']}: {item['field']} — atteso {item['expected']}" for item in failures)+"\n"),encoding="utf-8")
print(f"{status} — {total} pagine — revisione {revision}")
raise SystemExit(0 if not failures else 1)
