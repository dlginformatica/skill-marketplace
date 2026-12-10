# -*- coding: utf-8 -*-
"""
export_skill.py — Esportazione di skill e plugin della skill project-capsule — v. file VERSION.

Data la cartella di una skill o di un plugin, la valida formalmente e la
impacchetta in un file .zip installabile dalla GUI di Cowork (Impostazioni →
Capabilities), con radice unica e cache escluse; a richiesta produce anche
il gemello .skill bit-identico per l'installazione dalla card in chat.

Validazione (sola stdlib, regole del formato skill):
    - SKILL.md unico in <cartella>/SKILL.md;
    - frontmatter YAML con sole proprieta' ammesse (name, description,
      license, allowed-tools, metadata, compatibility);
    - name e description devono essere scalari stringa: una lista o una
      mappa annidata su queste chiavi e' errore di validazione (exit 2),
      mai eccezione;
    - name kebab-case (minuscole, cifre, trattini; niente trattini iniziali,
      finali o doppi) di massimo 64 caratteri;
    - description di massimo 1.024 caratteri (testo piegato del blocco '>')
      e priva di parentesi angolari;
    - SKILL.md in UTF-8 senza BOM.
Per i plugin: struttura riconoscibile (plugin.json, .claude-plugin/,
skills/ o commands/) e validazione di ogni SKILL.md contenuto.

Nota: il parser del frontmatter e' un YAML-lite deliberatamente limitato
al sottoinsieme usato dalle skill — chiavi `chiave: valore`, blocchi
`chiave: >` / `|` (con varianti `-` e `+`), liste `chiave:` + righe
`- item` e mappe annidate `chiave:` + righe `sottochiave: valore` a
qualunque profondita' (formato di `metadata:`). Non interpreta flussi
inline `[a, b]` / `{a: b}`, liste di mappe, ancore, tag o documenti
multipli, e non tipizza gli scalari: frontmatter piu' esotici vanno
verificati col validatore YAML ufficiale. Vedi il docstring di
parse_frontmatter per l'elenco puntuale di cio' che accetta e rifiuta.

Uso:
    python export_skill.py --source <DIR> [--source <DIR> ...] --out <DIR>
                           [--name NOME] [--kind auto|skill|plugin]
                           [--also-skill] [--no-validate]
    python export_skill.py --list [--scan-dir <DIR> ...]

Con piu' --source, ogni sorgente viene validata ed esportata in serie
(--name si applica solo a sorgente singola). Con --list rileva le skill
installate nelle cartelle note (~/.claude/skills e le --scan-dir indicate)
e le stampa, una per riga, anche in forma macchina SKILL=nome|percorso —
e' la sorgente dell'elenco selezionabile della GUI.

Exit code: 0 valido e impacchettato (o elenco prodotto); 1 impacchettato
con avvertenze (plugin con anomalie non bloccanti, o --no-validate);
2 errore (validazione fallita, struttura non riconosciuta, argomenti
invalidi, nessuna sorgente).
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import capsule_common as cc

ALLOWED_PROPERTIES = {"name", "description", "license", "allowed-tools",
                      "metadata", "compatibility"}
EXCLUDED_DIR_PARTS = {"__pycache__", "node_modules", ".git", ".hg", ".svn",
                      ".capsule-backup", ".claude-envsync"}
ROOT_EXCLUDED = {"evals"}


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Esporta una skill o un plugin in zip installabile da GUI Cowork.")
    ap.add_argument("--source", action="append", default=[],
                    help="Cartella della skill o del plugin (ripetibile per "
                         "esportazioni in serie).")
    ap.add_argument("--list", action="store_true",
                    help="Rileva e stampa le skill installate (SKILL=nome|percorso).")
    ap.add_argument("--scan-dir", action="append", default=[],
                    help="Cartella aggiuntiva in cui cercare skill (ripetibile).")
    ap.add_argument("--out", help="Cartella di destinazione dei pacchetti "
                                  "(obbligatoria salvo --list).")
    ap.add_argument("--name", help="Nome del pacchetto (default: dal frontmatter o dalla cartella).")
    ap.add_argument("--kind", choices=["auto", "skill", "plugin"], default="auto",
                    help="Tipo di sorgente (default: rilevamento automatico).")
    ap.add_argument("--also-skill", action="store_true",
                    help="Produce anche il gemello .skill bit-identico.")
    ap.add_argument("--no-validate", action="store_true",
                    help="Impacchetta senza validazione (sconsigliato): exit 1.")
    return ap.parse_args(argv)


# --------------------------------------------------------------------------- #
# Parser del frontmatter (sottoinsieme YAML delle skill, sola stdlib)
# --------------------------------------------------------------------------- #
_KEY_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_.-]*):\s*(.*)$")
_ITEM_RE = re.compile(r"^-(?:\s+(.*))?$")
_BLOCK_MARKERS = (">", "|", ">-", "|-", ">+", "|+")


def _indent_of(line: str) -> int:
    return len(line) - len(line.lstrip(" \t"))


def _unquote(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
        return val[1:-1]
    return val


def _skip_blanks(lines: List[str], i: int) -> int:
    while i < len(lines) and (not lines[i].strip() or lines[i].lstrip().startswith("#")):
        i += 1
    return i


def _read_block_scalar(lines: List[str], i: int, indent: int,
                       joiner: str) -> Tuple[str, int]:
    """Legge un blocco piegato ('>') o letterale ('|') piu' indentato di `indent`."""
    block: List[str] = []
    while i < len(lines) and (not lines[i].strip() or _indent_of(lines[i]) > indent):
        block.append(lines[i].strip())
        i += 1
    return joiner.join(b for b in block if b), i


def _parse_list(lines: List[str], i: int,
                indent: int) -> Tuple[Optional[List[str]], int, Optional[str]]:
    """Legge una sequenza di voci '- item' tutte alla colonna `indent`."""
    items: List[str] = []
    while i < len(lines):
        raw = lines[i]
        if not raw.strip() or raw.lstrip().startswith("#"):
            i += 1
            continue
        cur = _indent_of(raw)
        if cur < indent:
            break
        if cur > indent:
            return None, i, f"indentazione inattesa nella lista: {raw!r}"
        im = _ITEM_RE.match(raw.strip())
        if not im:
            break
        items.append(_unquote(im.group(1) or ""))
        i += 1
    return items, i, None


def _parse_map(lines: List[str], i: int,
               indent: int) -> Tuple[Optional[Dict[str, object]], int, Optional[str]]:
    """Legge una mappa le cui chiavi stanno tutte alla colonna `indent`.

    Ricorsiva: il valore di una chiave puo' essere una mappa annidata piu'
    indentata (nessun limite di profondita'), una lista di scalari, un
    blocco '>' / '|' o uno scalare semplice.
    """
    out: Dict[str, object] = {}
    while i < len(lines):
        raw = lines[i]
        if not raw.strip() or raw.lstrip().startswith("#"):
            i += 1
            continue
        cur = _indent_of(raw)
        if cur < indent:
            break
        if cur > indent:
            return None, i, f"indentazione inattesa nel frontmatter: {raw!r}"
        km = _KEY_RE.match(raw.strip())
        if not km:
            return None, i, f"riga di frontmatter non riconosciuta: {raw!r}"
        key, val = km.group(1), km.group(2).strip()
        if val in _BLOCK_MARKERS:
            joiner = " " if val.startswith(">") else "\n"
            out[key], i = _read_block_scalar(lines, i + 1, cur, joiner)
            continue
        if not val:
            # 'chiave:' nuda: puo' introdurre una lista o una mappa annidata.
            j = _skip_blanks(lines, i + 1)
            if j < len(lines) and _indent_of(lines[j]) > cur:
                child_indent = _indent_of(lines[j])
                if _ITEM_RE.match(lines[j].strip()):
                    value, i, err = _parse_list(lines, j, child_indent)
                else:
                    value, i, err = _parse_map(lines, j, child_indent)
                if err:
                    return None, i, err
                out[key] = value
                continue
            out[key] = ""
            i += 1
            continue
        out[key] = _unquote(val)
        i += 1
    return out, i, None


def parse_frontmatter(text: str) -> Tuple[Optional[Dict[str, object]], Optional[str]]:
    """Parser YAML-lite del frontmatter delle skill. Ritorna (dizionario, errore).

    ACCETTA (sottoinsieme deliberatamente limitato):
      - 'chiave: valore' scalare, con o senza apici singoli/doppi di contorno;
      - blocchi 'chiave: >' , '>-', '|', '|-', '|+', '>+' seguiti da righe
        piu' indentate (piegato -> unito con spazi, letterale -> con a capo);
      - liste 'chiave:' seguita da righe '- item' (scalari);
      - mappe annidate 'chiave:' seguita da righe 'sottochiave: valore' piu'
        indentate, a qualunque profondita' (e' il formato usato da 'metadata:');
      - righe vuote e righe di commento '#' ovunque;
      - terminatori di riga LF e CRLF.

    NON ACCETTA (va usato il validatore YAML ufficiale):
      - flussi inline '[a, b]' e '{a: b}' (restano stringhe non interpretate);
      - liste di mappe ('- chiave: valore'), ancore/alias, tag, documenti
        multipli, indicatori di chomping numerici;
      - tipizzazione: ogni scalare resta una stringa (niente int/bool/null).

    Errori restituiti come messaggio (mai eccezione): frontmatter assente o
    non delimitato, riga non riconosciuta, indentazione incoerente.
    """
    m = re.match(r"^---\r?\n(.*?)\r?\n---(\r?\n|$)", text, re.S)
    if not m:
        return None, "frontmatter YAML assente o non delimitato da ---"
    lines = m.group(1).splitlines()
    fm, _i, err = _parse_map(lines, 0, 0)
    if err:
        return None, err
    return fm, None


# --------------------------------------------------------------------------- #
# Validazione
# --------------------------------------------------------------------------- #
def find_skill_mds(root: Path) -> List[Path]:
    out = []
    for p in root.rglob("SKILL.md"):
        parts = p.relative_to(root).parts[:-1]
        if any(x in EXCLUDED_DIR_PARTS for x in parts):
            continue
        if parts and parts[0] in ROOT_EXCLUDED:
            continue
        out.append(p)
    return out


def validate_skill_dir(root: Path) -> Tuple[List[str], Optional[str]]:
    """Valida una cartella-skill. Ritorna (errori, nome dal frontmatter)."""
    errors: List[str] = []
    skill_md = root / "SKILL.md"
    if not skill_md.is_file():
        return [f"SKILL.md assente in {root}"], None
    mds = find_skill_mds(root)
    if len(mds) > 1:
        errors.append(f"{len(mds)} SKILL.md trovati: una skill ne ammette uno solo "
                      f"(extra: {', '.join(str(p.relative_to(root)) for p in mds if p != skill_md)})")
    raw = skill_md.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append("SKILL.md ha il BOM: richiesto UTF-8 senza BOM")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return errors + ["SKILL.md non e' UTF-8"], None
    fm, err = parse_frontmatter(text)
    if err:
        return errors + [err], None
    unexpected = set(fm) - ALLOWED_PROPERTIES
    if unexpected:
        errors.append(f"proprieta' non ammesse nel frontmatter: {', '.join(sorted(unexpected))}")

    bad_types: set = set()

    def scalar(key: str) -> str:
        """Legge una chiave che DEVE essere uno scalare stringa.

        Con liste o mappe annidate registra un errore di validazione
        (nessuna eccezione: il chiamante esce con lo stesso codice degli
        altri rifiuti, exit 2) e ritorna stringa vuota.
        """
        v = fm.get(key)
        if v is None:
            return ""
        if isinstance(v, str):
            return v.strip()
        tipo = {list: "lista", dict: "mappa"}.get(type(v), type(v).__name__)
        bad_types.add(key)
        errors.append(f"{skill_md.name} ({root.name}): la chiave '{key}' deve essere "
                      f"uno scalare stringa, trovata una {tipo}")
        return ""

    name = scalar("name")
    desc = scalar("description")
    if not name:
        if "name" not in bad_types:
            errors.append("name mancante nel frontmatter")
    else:
        if not re.match(r"^[a-z0-9-]+$", name) or name.startswith("-") or \
           name.endswith("-") or "--" in name:
            errors.append(f"name '{name}' non kebab-case valido")
        if len(name) > 64:
            errors.append(f"name troppo lungo ({len(name)} > 64)")
    if not desc:
        if "description" not in bad_types:
            errors.append("description mancante nel frontmatter")
    else:
        if len(desc) > 1024:
            errors.append(f"description troppo lunga ({len(desc)} > 1024)")
        if "<" in desc or ">" in desc:
            errors.append("description contiene parentesi angolari")
    comp = scalar("compatibility")
    if comp and len(comp) > 500:
        errors.append(f"compatibility troppo lunga ({len(comp)} > 500)")
    return errors, (name or None)


def detect_kind(root: Path) -> str:
    if (root / "SKILL.md").is_file():
        return "skill"
    if (root / "plugin.json").is_file() or (root / ".claude-plugin").is_dir() or \
       (root / "skills").is_dir() or (root / "commands").is_dir():
        return "plugin"
    return "unknown"


def validate_plugin_dir(root: Path) -> Tuple[List[str], List[str]]:
    """Valida un plugin: struttura + ogni SKILL.md interno. Ritorna (errori, avvertenze)."""
    errors: List[str] = []
    warnings: List[str] = []
    has_manifest = (root / "plugin.json").is_file() or \
                   (root / ".claude-plugin" / "plugin.json").is_file()
    skills_dir = root / "skills"
    commands_dir = root / "commands"
    if not (has_manifest or skills_dir.is_dir() or commands_dir.is_dir()):
        return ["struttura plugin non riconosciuta (attesi plugin.json, "
                ".claude-plugin/, skills/ o commands/)"], warnings
    if not has_manifest:
        warnings.append("plugin.json assente: alcuni client lo richiedono")
    inner = 0
    if skills_dir.is_dir():
        for sub in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
            if not (sub / "SKILL.md").is_file():
                warnings.append(f"skills/{sub.name}: SKILL.md assente")
                continue
            inner += 1
            errs, _ = validate_skill_dir(sub)
            errors.extend(f"skills/{sub.name}: {e}" for e in errs)
    if commands_dir.is_dir():
        cmds = list(commands_dir.glob("*.md"))
        if not cmds:
            warnings.append("commands/ presente ma vuota")
    if inner == 0 and not commands_dir.is_dir():
        warnings.append("nessuna skill interna trovata in skills/")
    return errors, warnings


# --------------------------------------------------------------------------- #
# Impacchettamento
# --------------------------------------------------------------------------- #
def should_skip(rel: Path) -> bool:
    parts = rel.parts
    if any(x in EXCLUDED_DIR_PARTS for x in parts[:-1]):
        return True
    if parts and parts[0] in ROOT_EXCLUDED:
        return True
    if parts[-1].endswith((".pyc", ".tmp", ".log")):
        return True
    return False


def pack(root: Path, out_dir: Path, pkg_name: str, also_skill: bool) -> List[Path]:
    safe = "".join(ch if ch.isalnum() or ch in "-_." else "-" for ch in pkg_name)
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"{safe}.zip"
    count = 0
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(root)
            if should_skip(rel):
                continue
            zf.write(p, arcname=str(Path(safe) / rel))
            count += 1
    sha = cc.sha256_file(zip_path)
    zip_path.with_name(zip_path.name + ".sha256").write_text(
        f"{sha}  {zip_path.name}\n", encoding="utf-8")
    made = [zip_path]
    if also_skill:
        twin = out_dir / f"{safe}.skill"
        twin.write_bytes(zip_path.read_bytes())
        made.append(twin)
    print(f"[ok] impacchettati {count} file | SHA-256 {sha}", file=sys.stderr)
    return made


def discover_skills(extra_dirs: List[str]) -> List[Dict[str, str]]:
    """
    Rileva le skill installate: ~/.claude/skills piu' le cartelle indicate.
    Una skill e' una cartella con SKILL.md in radice (profondita' max 3).
    Ritorna voci {name, path}; il nome viene dal frontmatter se leggibile.
    """
    # Sedi predefinite: skills di Claude Code, skills della CLI npx-skills,
    # e lo "specchio" skill-installate/ nella cartella del progetto (le skill
    # interne a Cowork non esistono come file sul disco dell'utente: Claude
    # le specchia li' su richiesta — vedi SKILL.md e manuale).
    script_dir = Path(__file__).resolve().parent
    roots = [
        Path.home() / ".claude" / "skills",
        Path.home() / ".agents" / "skills",
        script_dir.parent.parent.parent / "skill-installate",
        script_dir.parent.parent / "skill-installate",
    ]
    roots += [Path(d).expanduser() for d in extra_dirs]
    seen: Dict[str, Dict[str, str]] = {}
    for base in roots:
        if not base.is_dir():
            continue
        for md in sorted(base.glob("*/SKILL.md")) + \
                  sorted(base.glob("*/*/SKILL.md")) + \
                  sorted(base.glob("*/*/*/SKILL.md")):
            sdir = md.parent
            if any(x in sdir.parts for x in EXCLUDED_DIR_PARTS):
                continue
            try:
                fm, err = parse_frontmatter(md.read_text(encoding="utf-8",
                                                         errors="replace"))
                raw_name = (fm or {}).get("name")
                # 'name' non scalare (lista/mappa) e' un frontmatter invalido:
                # qui non si valida, si ripiega sul nome di cartella.
                name = (raw_name.strip() if isinstance(raw_name, str) else "") \
                    or sdir.name
            except OSError:
                name = sdir.name
            key = str(sdir.resolve())
            if key not in seen:
                seen[key] = {"name": name, "path": key}
    return sorted(seen.values(), key=lambda d: d["name"].lower())


def export_one(root: Path, args: argparse.Namespace,
               single: bool) -> int:
    kind = args.kind if args.kind != "auto" else detect_kind(root)
    if kind == "unknown":
        print(f"[errore] {root}: non sembra ne' una skill (SKILL.md in radice) "
              "ne' un plugin (plugin.json / skills/ / commands/).", file=sys.stderr)
        return 2
    print(f"[1/3] Tipo rilevato: {kind} — {root.name}", file=sys.stderr)

    warnings: List[str] = []
    fm_name: Optional[str] = None
    if not args.no_validate:
        print("[2/3] Validazione formale", file=sys.stderr)
        if kind == "skill":
            errors, fm_name = validate_skill_dir(root)
        else:
            errors, warnings = validate_plugin_dir(root)
        if errors:
            print("[errore] validazione fallita:", file=sys.stderr)
            for e in errors:
                print(f"  - {e}", file=sys.stderr)
            print("  Correggere e riesportare (o forzare con --no-validate, "
                  "sconsigliato).", file=sys.stderr)
            return 2
        for w in warnings:
            print(f"  [avvertenza] {w}", file=sys.stderr)
        print("  validazione superata", file=sys.stderr)
    else:
        warnings.append("validazione saltata su richiesta (--no-validate)")
        print("[2/3] Validazione SALTATA (--no-validate)", file=sys.stderr)

    pkg_name = (args.name if single else None) or fm_name or root.name
    print(f"[3/3] Impacchettamento come '{pkg_name}'", file=sys.stderr)
    made = pack(root, Path(args.out).resolve(), pkg_name, args.also_skill)
    for p in made:
        print(str(p))
    if warnings:
        return 1
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    if args.list:
        skills = discover_skills(args.scan_dir)
        if not skills:
            print("Nessuna skill rilevata nelle cartelle esaminate.")
            return 0

        def origin(path: str) -> str:
            low = path.replace("\\", "/").lower()
            if "skill-installate" in low:
                return "Specchio del progetto (skill-installate)"
            if "/.claude/skills" in low:
                return "Claude Code (~/.claude/skills)"
            if "/.agents/" in low:
                return "CLI skills (~/.agents/skills)"
            return "Cartella indicata"

        print(f"# Skill installate rilevate: {len(skills)}")
        groups: Dict[str, List[Dict[str, str]]] = {}
        for s in skills:
            groups.setdefault(origin(s["path"]), []).append(s)
        for g in sorted(groups):
            print(f"\n## {g} — {len(groups[g])}")
            for s in sorted(groups[g], key=lambda d: d["name"].lower()):
                print(f"  - {s['name']}")
        print()
        for s in skills:
            print(f"SKILL={s['name']}|{s['path']}")
        return 0
    if not args.source:
        print("[errore] indicare almeno una --source (o usare --list).",
              file=sys.stderr)
        return 2
    if not args.out:
        print("[errore] --out obbligatoria per l'esportazione.", file=sys.stderr)
        return 2
    worst = 0
    single = len(args.source) == 1
    for i, src in enumerate(args.source, 1):
        if len(args.source) > 1:
            print(f"=== [{i}/{len(args.source)}] {src}", file=sys.stderr)
        root = Path(src).resolve()
        if not root.is_dir():
            print(f"[errore] cartella sorgente inesistente: {root}",
                  file=sys.stderr)
            worst = max(worst, 2)
            continue
        rc = export_one(root, args, single)
        worst = max(worst, rc)
    return worst


if __name__ == "__main__":
    raise SystemExit(main())
