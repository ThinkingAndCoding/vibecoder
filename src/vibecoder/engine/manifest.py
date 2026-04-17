from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .utils import read_json, write_json


MANIFEST_RELATIVE_PATH = Path(".gaia") / "generated-manifest.json"


def manifest_path(project_path: Path) -> Path:
    return project_path / MANIFEST_RELATIVE_PATH


def load_manifest(project_path: Path) -> dict[str, Any]:
    return read_json(manifest_path(project_path), {"entries": []})


def append_manifest_entry(
    project_path: Path,
    action: str,
    source: str,
    files: list[str],
    metadata: dict[str, Any],
    template_version: str | None = None,
) -> None:
    manifest = load_manifest(project_path)
    entry: dict[str, Any] = {
        "action": action,
        "source": source,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "files": files,
        "metadata": metadata,
    }
    if template_version:
        entry["templateVersion"] = template_version
    manifest.setdefault("entries", []).append(entry)
    write_json(manifest_path(project_path), manifest)
