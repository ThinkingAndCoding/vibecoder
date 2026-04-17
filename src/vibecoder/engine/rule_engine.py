from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Callable

from .config_loader import load_config, load_yaml_file
from .manifest import load_manifest


RULE_HANDLERS: dict[str, Callable[..., list[dict[str, str]]]] = {}


def register_rule_handler(name: str) -> Callable:
    """Decorator to register a rule handler function."""

    def decorator(fn: Callable[..., list[dict[str, str]]]) -> Callable[..., list[dict[str, str]]]:
        RULE_HANDLERS[name] = fn
        return fn

    return decorator


# ---------------------------------------------------------------------------
# Built-in rule handlers
# ---------------------------------------------------------------------------


@register_rule_handler("required_path")
def check_required_path(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    for rel_path in params.get("paths", []):
        if not (project_path / rel_path).exists():
            violations.append(
                {"rule": "required-path", "message": f"Missing required path: {rel_path}"}
            )
    return violations


@register_rule_handler("managed_zones")
def check_managed_zones(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    manifest_path = project_path / ".gaia" / "generated-manifest.json"
    if not manifest_path.exists():
        return violations

    manifest = load_manifest(project_path)
    managed_zones = config.get("managedZones", [])
    for entry in manifest.get("entries", []):
        for generated_file in entry.get("files", []):
            if generated_file.startswith("src/") and not any(
                generated_file.startswith(zone + "/") or generated_file == zone
                for zone in managed_zones
            ):
                violations.append(
                    {
                        "rule": "managed-zones",
                        "message": f"Generated file outside managed zones: {generated_file}",
                    }
                )
    return violations


@register_rule_handler("forbidden_markers")
def check_forbidden_markers(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []

    pom_path = project_path / "pom.xml"
    if pom_path.exists():
        pom_text = pom_path.read_text(encoding="utf-8")
        for keyword in params.get("pomMarkers", config.get("forbiddenPomMarkers", [])):
            if keyword in pom_text:
                violations.append(
                    {
                        "rule": "forbidden-dependency-marker",
                        "message": f"Forbidden marker found in pom.xml: {keyword}",
                    }
                )

    text_markers = params.get("textMarkers", config.get("forbiddenTextMarkers", []))
    for marker in text_markers:
        for file_path in project_path.rglob("*"):
            if not file_path.is_file() or file_path.suffix in {".jar", ".class"}:
                continue
            try:
                content = file_path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            if marker in content:
                violations.append(
                    {
                        "rule": "forbidden-text-marker",
                        "message": f"Forbidden marker '{marker}' found in {file_path.relative_to(project_path)}",
                    }
                )

    return violations


@register_rule_handler("tests_required")
def check_tests_required(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    test_dir = project_path / "src" / "test" / "java"
    if not test_dir.exists():
        violations.append(
            {"rule": "tests-required", "message": "No src/test/java directory found"}
        )
        return violations

    test_files = list(test_dir.rglob("*.java"))
    if not test_files:
        violations.append(
            {"rule": "tests-required", "message": "No Java tests found under src/test/java"}
        )
    return violations


@register_rule_handler("layer_dependency")
def check_layer_dependency(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    src_main = project_path / "src" / "main" / "java"
    if not src_main.exists():
        return violations

    forbidden_imports = params.get("forbiddenImports", config.get("layerDependencyRules", []))
    if not forbidden_imports:
        return violations

    for java_file in src_main.rglob("*.java"):
        try:
            content = java_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        rel_str = str(java_file.relative_to(src_main))
        for rule in forbidden_imports:
            from_layer = rule.get("fromLayer", rule.get("from_layer", ""))
            to_layer = rule.get("toLayer", rule.get("to_layer", ""))
            if not from_layer or not to_layer:
                continue

            # Check if this file belongs to the "from" layer
            if from_layer.replace(".", "/") not in rel_str.replace(".", "/"):
                continue

            # Check if it imports from the "to" layer
            import_pattern = to_layer.replace(".", ".")
            for line in content.splitlines():
                if line.strip().startswith("import ") and import_pattern in line:
                    violations.append(
                        {
                            "rule": "layer-dependency",
                            "message": f"Layer violation: {java_file.relative_to(project_path)} "
                            f"({from_layer}) imports from {to_layer}",
                        }
                    )
                    break  # One violation per file per rule is enough

    return violations


@register_rule_handler("naming_convention")
def check_naming_convention(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    src_main = project_path / "src" / "main" / "java"
    if not src_main.exists():
        return violations

    conventions = params.get("conventions", config.get("namingConventions", []))
    for convention in conventions:
        layer = convention.get("layer", "")
        suffix = convention.get("suffix", "")
        if not layer:
            continue

        layer_path = src_main
        for part in layer.split("."):
            layer_path = layer_path / part
        if not layer_path.exists():
            continue

        for java_file in layer_path.rglob("*.java"):
            class_name = java_file.stem
            if suffix and not class_name.endswith(suffix):
                # Skip Application main class
                if class_name.endswith("Application"):
                    continue
                violations.append(
                    {
                        "rule": "naming-convention",
                        "message": f"Class '{class_name}' in layer '{layer}' should end with '{suffix}' "
                        f"({java_file.relative_to(project_path)})",
                    }
                )

    return violations


@register_rule_handler("large_file")
def check_large_file(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    max_lines = params.get("maxLines", config.get("qualityGates", {}).get("maxFileLines", 500))
    extensions = set(params.get("extensions", [".java"]))
    src_dir = project_path / "src"

    if not src_dir.exists():
        return violations

    for file_path in src_dir.rglob("*"):
        if not file_path.is_file() or file_path.suffix not in extensions:
            continue
        try:
            line_count = sum(1 for _ in file_path.open("r", encoding="utf-8"))
        except (UnicodeDecodeError, OSError):
            continue
        if line_count > max_lines:
            violations.append(
                {
                    "rule": "large-file",
                    "message": f"File {file_path.relative_to(project_path)} has {line_count} lines "
                    f"(max: {max_lines})",
                }
            )
    return violations


@register_rule_handler("long_method")
def check_long_method(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    max_lines = params.get("maxLines", config.get("qualityGates", {}).get("maxMethodLines", 80))
    extensions = set(params.get("extensions", [".java"]))
    src_dir = project_path / "src"

    if not src_dir.exists():
        return violations

    for file_path in src_dir.rglob("*"):
        if not file_path.is_file() or file_path.suffix not in extensions:
            continue
        try:
            content = file_path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        # Heuristic: track brace depth to identify method bodies
        current_depth = 0
        method_start = None
        in_method = False
        line_number = 0

        for line in content.splitlines():
            line_number += 1
            for char in line:
                if char == "{":
                    current_depth += 1
                    if current_depth >= 2 and not in_method:
                        method_start = line_number
                        in_method = True
                elif char == "}":
                    if in_method and current_depth == 2:
                        method_length = line_number - method_start
                        if method_length > max_lines:
                            violations.append(
                                {
                                    "rule": "long-method",
                                    "message": f"Method in {file_path.relative_to(project_path)} "
                                    f"starting at line {method_start} is {method_length} lines "
                                    f"(max: {max_lines})",
                                }
                            )
                        in_method = False
                    current_depth = max(0, current_depth - 1)

    return violations


@register_rule_handler("helper_sprawl")
def check_helper_sprawl(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    max_count = params.get("maxCount", config.get("qualityGates", {}).get("maxHelperCount", 3))
    patterns = params.get("patterns", ["*Util.java", "*Helper.java", "*Utils.java", "*Manager.java"])
    src_main = project_path / "src" / "main" / "java"

    if not src_main.exists():
        return violations

    matched_files: list[str] = []
    for pattern in patterns:
        for java_file in src_main.rglob(pattern):
            matched_files.append(str(java_file.relative_to(project_path)))

    if len(matched_files) > max_count:
        violations.append(
            {
                "rule": "helper-sprawl",
                "message": f"Found {len(matched_files)} Util/Helper/Manager classes (max: {max_count}): "
                + ", ".join(matched_files[:5]),
            }
        )
    return violations


@register_rule_handler("process_check")
def check_process(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    # Process rules are enforced by hooks/CI, not by scanning code.
    # This handler is a no-op placeholder for documentation purposes.
    return []


# ---------------------------------------------------------------------------
# Rule engine core
# ---------------------------------------------------------------------------


def load_rule_definitions(rules_root: Path) -> list[dict[str, Any]]:
    """Load all rule definitions from YAML files under the rules directory."""
    rules: list[dict[str, Any]] = []
    if not rules_root.exists():
        return rules
    for yaml_file in sorted(rules_root.rglob("*.yaml")):
        data = load_yaml_file(yaml_file)
        for rule in data.get("rules", []):
            rules.append(rule)
    return rules


def run_rule_check(
    repo_root: Path,
    project_path: Path,
    team_name: str | None = None,
) -> dict[str, Any]:
    loaded = load_config(repo_root, project_path=project_path, team_name=team_name)
    violations: list[dict[str, str]] = []

    rules_root = repo_root / "rules"
    rule_definitions = load_rule_definitions(rules_root)

    for rule_def in rule_definitions:
        handler_name = rule_def.get("handler")
        if not handler_name or handler_name not in RULE_HANDLERS:
            continue

        handler = RULE_HANDLERS[handler_name]
        params = rule_def.get("params", {})
        try:
            rule_violations = handler(project_path, params, loaded.merged)
            violations.extend(rule_violations)
        except Exception as exc:
            violations.append(
                {
                    "rule": "rule-engine-error",
                    "message": f"Error running rule '{rule_def.get('id', handler_name)}': {exc}",
                }
            )

    return {
        "status": "passed" if not violations else "failed",
        "project": str(project_path),
        "violations": violations,
    }
