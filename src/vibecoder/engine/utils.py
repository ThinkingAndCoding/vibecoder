from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


PLACEHOLDER_PATTERN = re.compile(r"__([A-Z0-9_]+)__")


def to_pascal_case(value: str) -> str:
    parts = re.split(r"[^a-zA-Z0-9]+", value)
    return "".join(part[:1].upper() + part[1:] for part in parts if part)


def to_camel_case(value: str) -> str:
    pascal = to_pascal_case(value)
    return pascal[:1].lower() + pascal[1:] if pascal else ""


def to_package_path(package_name: str) -> str:
    return package_name.replace(".", "/")


def slugify(value: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return normalized or "resource"


def render_text(template: str, replacements: dict[str, str]) -> str:
    rendered = template
    for key, value in replacements.items():
        rendered = rendered.replace(f"__{key}__", value)
    return rendered


def copy_template_tree(
    source_root: Path,
    destination_root: Path,
    replacements: dict[str, str],
    project_root: Path,
) -> list[str]:
    created_files: list[str] = []
    for source in sorted(source_root.rglob("*")):
        relative_parts = [render_text(part, replacements) for part in source.relative_to(source_root).parts]
        target = destination_root.joinpath(*relative_parts)
        if source.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue

        if target.exists():
            raise FileExistsError(f"Target file already exists: {target}")

        target.parent.mkdir(parents=True, exist_ok=True)
        content = source.read_text(encoding="utf-8")
        target.write_text(render_text(content, replacements), encoding="utf-8")
        created_files.append(str(target.relative_to(project_root)))
    return created_files


def ensure_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
