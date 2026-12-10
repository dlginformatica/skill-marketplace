# -*- coding: utf-8 -*-
"""
capsule_config.py — Configurazione della skill project-capsule — v. file VERSION.

Gestisce il file `capsule.config.json`: profili predefiniti, override
dell'utente, validazione, selezione dei file via glob e policy di embed
per ruolo, template di naming del bundle.

Risoluzione (dal piu' debole al piu' forte):
    1. profilo predefinito (PROFILES)
    2. override del file di configurazione (--config)
    3. flag CLI espliciti (gestiti in capture.py)

Solo libreria standard Python (>=3.8).
"""

from __future__ import annotations

import copy
import fnmatch
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

CONFIG_SCHEMA_ID = "project-capsule-config/2.1"

# Schemi di configurazione accettati in lettura (il 2.0 resta valido: il
# blocco components e' semplicemente assente).
ACCEPTED_CONFIG_SCHEMAS = {"project-capsule-config/2.0", CONFIG_SCHEMA_ID}

# Classificazioni ammesse (coerenti con le regole di governo R7.1).
CLASSIFICATIONS = ("PUBBLICO", "USO INTERNO", "RISERVATO", "RISERVATISSIMO")

# Segnaposto ammessi nel template di naming.
NAMING_PLACEHOLDERS = ("{name}", "{timestamp}", "{profile}")

# ---------------------------------------------------------------------------
# Profili predefiniti.
# Ogni profilo e' una configurazione completa; il file utente puo'
# sovrascrivere qualunque campo. La policy di embed e' per ruolo di file.
# ---------------------------------------------------------------------------
_BASE: Dict[str, Any] = {
    "schema": CONFIG_SCHEMA_ID,
    "profile": "backup-completo",
    "project_name": None,            # null = nome della cartella radice
    "classification": "USO INTERNO",
    "naming_template": "PROJECT_CAPSULE_{name}_{timestamp}",
    "include": [],                   # glob su path relativi POSIX; vuoto = tutto
    "exclude": [],                   # glob aggiuntivi da escludere
    "exclude_dirs": [],              # nomi cartella aggiuntivi da saltare
    "components": [],                # voci {type, name, path, note?} da incorporare
    "embed": {
        "governance": {"embed": True, "max_mb": 25},
        "code":       {"embed": True, "max_mb": 25},
        "document":   {"embed": True, "max_mb": 25},
        "data":       {"embed": True, "max_mb": 25},
        "binary":     {"embed": True, "max_mb": 25},
        "other":      {"embed": True, "max_mb": 25},
    },
    "viewer": True,                  # incorpora CAPSULE_VIEWER.html nel bundle
    "probe": {"python_libs": True, "node_globals": True},
    "restore": {
        "backup": True,              # backup dei file sovrascritti
        "backup_dir": ".capsule-backup",
    },
}

PROFILES: Dict[str, Dict[str, Any]] = {
    # Trasporto/backup completo e autosufficiente: tutto incorporato.
    "backup-completo": {},
    # Capsula leggera per trasportare governo, documenti e codice;
    # dati e binari restano inventariati (hash) ma non incorporati.
    "trasporto-leggero": {
        "embed": {
            "governance": {"embed": True,  "max_mb": 25},
            "code":       {"embed": True,  "max_mb": 5},
            "document":   {"embed": True,  "max_mb": 5},
            "data":       {"embed": False, "max_mb": 5},
            "binary":     {"embed": False, "max_mb": 5},
            "other":      {"embed": False, "max_mb": 5},
        },
    },
    # Solo i file di governo riconosciuti (CLAUDE.md, BRIEF.md, ...).
    "solo-governo": {
        "embed": {
            "governance": {"embed": True,  "max_mb": 25},
            "code":       {"embed": False, "max_mb": 0},
            "document":   {"embed": False, "max_mb": 0},
            "data":       {"embed": False, "max_mb": 0},
            "binary":     {"embed": False, "max_mb": 0},
            "other":      {"embed": False, "max_mb": 0},
        },
    },
    # Nessun contenuto: solo manifest, inventario con hash e viewer.
    "inventario": {
        "embed": {
            "governance": {"embed": False, "max_mb": 0},
            "code":       {"embed": False, "max_mb": 0},
            "document":   {"embed": False, "max_mb": 0},
            "data":       {"embed": False, "max_mb": 0},
            "binary":     {"embed": False, "max_mb": 0},
            "other":      {"embed": False, "max_mb": 0},
        },
    },
}


# --------------------------------------------------------------------------- #
# Merge profondo
# --------------------------------------------------------------------------- #
def _deep_merge(base: Dict[str, Any], over: Dict[str, Any]) -> Dict[str, Any]:
    """Merge ricorsivo: i dizionari si fondono, ogni altro tipo sostituisce."""
    out = copy.deepcopy(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def resolve_profile(profile: str) -> Dict[str, Any]:
    """Configurazione completa per un profilo predefinito."""
    if profile not in PROFILES:
        raise KeyError(f"profilo sconosciuto: {profile!r} "
                       f"(disponibili: {', '.join(sorted(PROFILES))})")
    cfg = _deep_merge(_BASE, PROFILES[profile])
    cfg["profile"] = profile
    return cfg


def load_config(path: Optional[str] = None,
                profile: Optional[str] = None) -> Dict[str, Any]:
    """
    Carica e risolve la configurazione.

    - Senza file ne' profilo: profilo 'backup-completo'.
    - Con solo profilo: il profilo predefinito.
    - Con file: il profilo indicato nel file (o passato a parte) fa da base,
      poi i campi del file sovrascrivono. Il parametro `profile` esplicito
      prevale sul campo `profile` del file.

    Solleva ValueError con messaggi puntuali se la config e' invalida.
    """
    user: Dict[str, Any] = {}
    if path:
        p = Path(path)
        if not p.is_file():
            raise ValueError(f"file di configurazione inesistente: {p}")
        try:
            user = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise ValueError(f"configurazione non e' JSON valido: {e}") from e
        if not isinstance(user, dict):
            raise ValueError("la configurazione deve essere un oggetto JSON")

    # Ignora i campi di documentazione (chiavi che iniziano con '_').
    user = {k: v for k, v in user.items() if not k.startswith("_")}

    base_profile = profile or user.get("profile") or "backup-completo"
    try:
        cfg = resolve_profile(base_profile)
    except KeyError as e:
        raise ValueError(str(e)) from e

    cfg = _deep_merge(cfg, user)
    cfg["profile"] = base_profile

    errors = validate_config(cfg)
    if errors:
        raise ValueError("configurazione invalida:\n  - " + "\n  - ".join(errors))
    return cfg


# --------------------------------------------------------------------------- #
# Validazione
# --------------------------------------------------------------------------- #
def validate_config(cfg: Any) -> List[str]:
    """Valida la configurazione risolta. Ritorna l'elenco degli errori."""
    errors: List[str] = []
    if not isinstance(cfg, dict):
        return ["la configurazione non e' un oggetto"]

    schema = cfg.get("schema")
    if schema not in ACCEPTED_CONFIG_SCHEMAS:
        errors.append(f"schema: atteso uno fra {sorted(ACCEPTED_CONFIG_SCHEMAS)}, "
                      f"trovato {schema!r}")

    cl = cfg.get("classification")
    if cl not in CLASSIFICATIONS:
        errors.append(f"classification: valore {cl!r} non ammesso "
                      f"(ammessi: {', '.join(CLASSIFICATIONS)})")

    tmpl = cfg.get("naming_template")
    if not isinstance(tmpl, str) or "{name}" not in tmpl or "{timestamp}" not in tmpl:
        errors.append("naming_template: deve essere una stringa contenente "
                      "{name} e {timestamp}")
    elif isinstance(tmpl, str):
        residue = tmpl
        for ph in NAMING_PLACEHOLDERS:
            residue = residue.replace(ph, "")
        if "{" in residue or "}" in residue:
            errors.append(f"naming_template: segnaposto non riconosciuto in {tmpl!r} "
                          f"(ammessi: {', '.join(NAMING_PLACEHOLDERS)})")

    for key in ("include", "exclude", "exclude_dirs"):
        val = cfg.get(key)
        if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
            errors.append(f"{key}: deve essere una lista di stringhe")

    from capsule_common import COMPONENT_TYPES
    comps = cfg.get("components")
    if not isinstance(comps, list):
        errors.append("components: deve essere una lista")
    else:
        for i, comp in enumerate(comps):
            if not isinstance(comp, dict):
                errors.append(f"components[{i}]: deve essere un oggetto")
                continue
            if comp.get("type") not in COMPONENT_TYPES:
                errors.append(f"components[{i}].type: valore {comp.get('type')!r} "
                              f"non ammesso (ammessi: {', '.join(COMPONENT_TYPES)})")
            name = comp.get("name")
            if not name or not isinstance(name, str) or \
               not all(ch.isalnum() or ch in "-_. " for ch in name):
                errors.append(f"components[{i}].name: nome mancante o con caratteri "
                              "non ammessi (alfanumerici, trattini, punti, spazi)")
            if not comp.get("path") or not isinstance(comp.get("path"), str):
                errors.append(f"components[{i}].path: percorso obbligatorio")
            if "note" in comp and comp["note"] is not None and \
               not isinstance(comp["note"], str):
                errors.append(f"components[{i}].note: deve essere una stringa")

    embed = cfg.get("embed")
    if not isinstance(embed, dict):
        errors.append("embed: blocco mancante o non oggetto")
    else:
        from capsule_common import FILE_ROLES
        for role in FILE_ROLES:
            pol = embed.get(role)
            if not isinstance(pol, dict):
                errors.append(f"embed.{role}: policy mancante")
                continue
            if not isinstance(pol.get("embed"), bool):
                errors.append(f"embed.{role}.embed: deve essere true/false")
            mx = pol.get("max_mb")
            if not isinstance(mx, (int, float)) or mx < 0:
                errors.append(f"embed.{role}.max_mb: deve essere un numero >= 0")
        for role in embed:
            if role not in FILE_ROLES:
                errors.append(f"embed.{role}: ruolo sconosciuto")

    if not isinstance(cfg.get("viewer"), bool):
        errors.append("viewer: deve essere true/false")

    probe = cfg.get("probe")
    if not isinstance(probe, dict) or \
       not isinstance(probe.get("python_libs"), bool) or \
       not isinstance(probe.get("node_globals"), bool):
        errors.append("probe: richiede python_libs e node_globals booleani")

    rst = cfg.get("restore")
    if not isinstance(rst, dict):
        errors.append("restore: blocco mancante")
    else:
        if not isinstance(rst.get("backup"), bool):
            errors.append("restore.backup: deve essere true/false")
        bd = rst.get("backup_dir")
        if not isinstance(bd, str) or not bd or "/" in bd or "\\" in bd or ".." in bd:
            errors.append("restore.backup_dir: nome di cartella semplice richiesto "
                          "(niente separatori o '..')")

    return errors


# --------------------------------------------------------------------------- #
# Selezione file
# --------------------------------------------------------------------------- #
def match_any(rel_posix: str, name: str, patterns: List[str]) -> bool:
    """
    True se il path relativo POSIX (o il solo nome file) combacia con almeno
    un pattern fnmatch. Nota: in fnmatch '*' attraversa anche '/', quindi
    'docs/*.md' e '*.md' si comportano come ci si aspetta sui path completi.
    """
    for pat in patterns:
        if fnmatch.fnmatch(rel_posix, pat) or fnmatch.fnmatch(name, pat):
            return True
    return False


def file_selected(rel_posix: str, name: str, cfg: Dict[str, Any]) -> bool:
    """Applica include (se non vuoto) ed exclude all'inventario."""
    inc = cfg.get("include") or []
    exc = cfg.get("exclude") or []
    if inc and not match_any(rel_posix, name, inc):
        return False
    if exc and match_any(rel_posix, name, exc):
        return False
    return True


def embed_decision(role: str, size_bytes: int, cfg: Dict[str, Any]) -> bool:
    """Decide se incorporare un file secondo la policy del suo ruolo."""
    pol = (cfg.get("embed") or {}).get(role) or {}
    if not pol.get("embed", False):
        return False
    max_bytes = int(float(pol.get("max_mb", 0)) * 1024 * 1024)
    return size_bytes <= max_bytes


# --------------------------------------------------------------------------- #
# Naming
# --------------------------------------------------------------------------- #
def render_bundle_name(cfg: Dict[str, Any], name: str, stamp: str) -> str:
    """Applica il template di naming e sanifica il risultato per il filesystem."""
    safe_name = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in name)
    rendered = (cfg.get("naming_template") or "PROJECT_CAPSULE_{name}_{timestamp}") \
        .replace("{name}", safe_name) \
        .replace("{timestamp}", stamp) \
        .replace("{profile}", cfg.get("profile", ""))
    rendered = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in rendered)
    return rendered + ".zip"


# --------------------------------------------------------------------------- #
# Uso da riga di comando: validazione di una config
# --------------------------------------------------------------------------- #
def main(argv: Optional[List[str]] = None) -> int:  # pragma: no cover
    import argparse
    import sys
    ap = argparse.ArgumentParser(
        description="Valida un capsule.config.json e mostra la config risolta.")
    ap.add_argument("--config", help="Percorso del file di configurazione.")
    ap.add_argument("--profile", help="Profilo base (default: dal file o backup-completo).")
    args = ap.parse_args(argv)
    try:
        cfg = load_config(args.config, args.profile)
    except ValueError as e:
        print(f"[errore] {e}", file=sys.stderr)
        return 2
    print(json.dumps(cfg, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
