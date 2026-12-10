#!/usr/bin/env python3
"""build_config_editor.py — genera assets/config-editor.html inlineando schema e template.

Lo schema YAML resta la fonte di verità: la pagina si rigenera da qui ogni volta che lo schema
cambia. Uso:
    python scripts/build_config_editor.py [--out assets/config-editor.html]
"""
import argparse
import json
import sys

# Console Windows (cp1252) e caratteri non ASCII nei report: forza UTF-8 su stdout/stderr (equivale a PYTHONUTF8=1)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_HTML = ROOT / "assets" / "config-editor.template.html"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "assets" / "config-editor.html")
    args = ap.parse_args()
    schema = yaml.safe_load((ROOT / "assets" / "pipeline.config.schema.yaml").read_text(encoding="utf-8"))
    template_yaml = (ROOT / "assets" / "pipeline.config.template.yaml").read_text(encoding="utf-8")
    html = TEMPLATE_HTML.read_text(encoding="utf-8")
    jsyaml = (ROOT / "assets" / "vendor-js-yaml-4.1.0.min.js").read_text(encoding="utf-8")
    html = html.replace("__JSYAML__", jsyaml.replace("</script>", "<\\/script>"))
    html = html.replace("__SCHEMA_JSON__", json.dumps(schema, ensure_ascii=False))
    html = html.replace("__TEMPLATE_YAML__", json.dumps(template_yaml, ensure_ascii=False))
    args.out.write_text(html, encoding="utf-8", newline="\n")
    print(f"Scritto {args.out} ({args.out.stat().st_size} byte)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
