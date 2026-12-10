#!/usr/bin/env python3
"""Archivia media autorizzati e genera un indice offline senza aggirare restrizioni."""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import mimetypes
import os
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_public_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False
    if parsed.hostname.lower() in {"localhost", "localhost.localdomain"}:
        return False
    try:
        for result in socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM):
            address = ipaddress.ip_address(result[4][0])
            if address.is_private or address.is_loopback or address.is_link_local or address.is_reserved:
                return False
    except OSError:
        return False
    return True


def target_path(item: dict, base_dir: Path, content_type: str | None = None) -> Path:
    configured = item.get("local_path")
    if configured:
        return (base_dir / configured).resolve()
    suffix = Path(urlparse(item["download_url"]).path).suffix
    if not suffix and content_type:
        suffix = mimetypes.guess_extension(content_type.split(";")[0].strip()) or ""
    suffix = suffix if 1 < len(suffix) <= 10 else ".bin"
    return (base_dir / "media-archive" / item["vehicle_id"] / f"{item['id']}{suffix}").resolve()


def download(item: dict, base_dir: Path, timeout: int) -> None:
    url = item.get("download_url")
    if not url or not safe_public_url(url):
        raise ValueError("download_url non pubblico o non valido")
    provisional = target_path(item, base_dir)
    provisional.parent.mkdir(parents=True, exist_ok=True)
    partial = provisional.with_suffix(provisional.suffix + ".part")
    offset = partial.stat().st_size if partial.exists() else 0
    headers = {"User-Agent": "AutomotiveBuyerAtlas/1.0"}
    if offset:
        headers["Range"] = f"bytes={offset}-"
    with requests.get(url, stream=True, timeout=timeout, headers=headers, allow_redirects=True) as response:
        response.raise_for_status()
        if not safe_public_url(response.url):
            raise ValueError("redirect verso host non pubblico")
        destination = target_path(item, base_dir, response.headers.get("content-type"))
        if destination != provisional and not partial.exists():
            provisional = destination
            partial = destination.with_suffix(destination.suffix + ".part")
            partial.parent.mkdir(parents=True, exist_ok=True)
        mode = "ab" if offset and response.status_code == 206 else "wb"
        with partial.open(mode) as handle:
            for chunk in response.iter_content(1024 * 256):
                if chunk:
                    handle.write(chunk)
        os.replace(partial, destination)
    item.update({
        "archive_status": "downloaded",
        "local_path": str(destination.relative_to(base_dir)),
        "bytes": destination.stat().st_size,
        "mime": response.headers.get("content-type", "application/octet-stream").split(";")[0],
        "sha256": sha256(destination),
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
        "failure_reason": None,
    })


def main() -> int:
    parser = argparse.ArgumentParser(description="Archivia media scaricabili autorizzati")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--base-dir", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--json", dest="json_report", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=45)
    args = parser.parse_args()

    payload = json.loads(args.manifest.read_text(encoding="utf-8"))
    base_dir = args.base_dir.resolve()
    errors: list[str] = []
    for item in payload.get("items", []):
        policy = item.get("download_policy")
        if policy == "authorized":
            try:
                download(item, base_dir, args.timeout)
            except Exception as exc:  # noqa: BLE001 - report controlled per record
                item.update({"archive_status": "failed", "failure_reason": str(exc)})
                errors.append(f"{item.get('id')}: {exc}")
        elif policy == "link_only":
            item.update({"archive_status": "link_only", "local_path": None, "bytes": None, "sha256": None})
        else:
            item.update({"archive_status": "blocked", "local_path": None, "bytes": None, "sha256": None})
            if not item.get("failure_reason"):
                item["failure_reason"] = "Download non autorizzato o policy sconosciuta"
    atomic_json(args.manifest, payload)

    rows = []
    for item in payload.get("items", []):
        target = f"`{item['local_path']}`" if item.get("local_path") else f"[fonte]({item.get('source_url')})"
        rows.append(f"| {item.get('vehicle_id')} | {item.get('kind')} | {item.get('title')} | {item.get('archive_status')} | {target} |")
    args.index.parent.mkdir(parents=True, exist_ok=True)
    args.index.write_text(
        "# Archivio media\n\n| Veicolo | Tipo | Titolo | Stato | Accesso |\n|---|---|---|---:|---|\n" + "\n".join(rows) + "\n",
        encoding="utf-8",
    )
    report = {"overall": "VERDE" if not errors else "ROSSO", "items": len(payload.get("items", [])), "errors": errors}
    atomic_json(args.json_report, report)
    print(f"{report['overall']} — {len(payload.get('items', []))} risorse")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
