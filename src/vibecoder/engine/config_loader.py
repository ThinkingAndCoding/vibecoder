from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class LoadedConfig:
    platform: dict[str, Any]
    team: dict[str, Any]
    project: dict[str, Any]
    merged: dict[str, Any]


def load_yaml_file(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle) or {}
    if not isinstance(payload, dict):
        raise ValueError(f"YAML file must contain a mapping: {path}")
    return payload


def write_yaml_file(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(payload, handle, sort_keys=False, allow_unicode=True)


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = dict(base)
    for key, value in override.items():
        current = result.get(key)
        if isinstance(current, dict) and isinstance(value, dict):
            result[key] = deep_merge(current, value)
        else:
            result[key] = value
    return result


def _get_nested(data: dict[str, Any], dotted_key: str) -> Any:
    keys = dotted_key.split(".")
    current = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def _validate_red_line_rules(platform: dict[str, Any], merged: dict[str, Any]) -> None:
    red_line_rules = platform.get("redLineRules", [])
    for rule_key in red_line_rules:
        platform_value = _get_nested(platform, rule_key)
        merged_value = _get_nested(merged, rule_key)
        if platform_value is True and merged_value is not True:
            raise ValueError(
                f"Red-line rule '{rule_key}' cannot be disabled. "
                f"Platform requires it to be true."
            )


def load_project_config(project_path: Path) -> dict[str, Any]:
    return load_yaml_file(project_path / ".gaia" / "vibecoding.yaml")


def load_scaffold_config(repo_root: Path, architecture_mode: str) -> dict[str, Any]:
    return load_yaml_file(repo_root / "scaffolds" / "java" / architecture_mode / "scaffold.yaml")


def load_template_config(
    repo_root: Path, architecture_mode: str, template_name: str
) -> dict[str, Any]:
    return load_yaml_file(
        repo_root / "templates" / "java" / architecture_mode / template_name / "template.yaml"
    )


def load_config(
    repo_root: Path,
    project_path: Path | None = None,
    team_name: str | None = None,
) -> LoadedConfig:
    platform = load_yaml_file(repo_root / "configs" / "platform" / "default.yaml")
    project = load_project_config(project_path) if project_path else {}
    resolved_team_name = team_name or project.get("team")
    team = (
        load_yaml_file(repo_root / "configs" / "teams" / f"{resolved_team_name}.yaml")
        if resolved_team_name
        else {}
    )
    merged = deep_merge(platform, team)
    merged = deep_merge(merged, project)
    _validate_red_line_rules(platform, merged)
    return LoadedConfig(platform=platform, team=team, project=project, merged=merged)
