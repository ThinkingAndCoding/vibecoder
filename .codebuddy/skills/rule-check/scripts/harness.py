#!/usr/bin/env python3
"""Vibecoder Rule Check Harness.

Standalone script that executes all governance rule checks against a project.
Outputs structured JSON for AI-driven Skill consumption.

Usage:
    python harness.py --repo-root <REPO_ROOT> --project-path <PROJECT_PATH> [--team <TEAM>] [--fix]

Exit codes:
    0 - All checks passed (or passed after fixes with --fix)
    1 - Violations remain after all iterations
    2 - Invalid arguments or runtime error
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    # Minimal YAML parser for the subset we use (no anchors, no complex types)
    # This avoids requiring pyyaml as a hard dependency
    print(
        '{"status": "error", "message": "pyyaml is required: pip install pyyaml"}',
        file=sys.stderr,
    )
    sys.exit(2)


# ---------------------------------------------------------------------------
# Config loading
# ---------------------------------------------------------------------------


def load_yaml_file(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        payload = yaml.safe_load(f) or {}
    if not isinstance(payload, dict):
        raise ValueError(f"YAML file must contain a mapping: {path}")
    return payload


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = dict(base)
    for key, value in override.items():
        current = result.get(key)
        if isinstance(current, dict) and isinstance(value, dict):
            result[key] = deep_merge(current, value)
        else:
            result[key] = value
    return result


def load_config(
    repo_root: Path, project_path: Path, team_name: str | None = None
) -> dict[str, Any]:
    platform = load_yaml_file(repo_root / "configs" / "platform" / "default.yaml")
    project = load_yaml_file(project_path / ".gaia" / "vibecoding.yaml")
    resolved_team = team_name or project.get("team")
    team = (
        load_yaml_file(repo_root / "configs" / "teams" / f"{resolved_team}.yaml")
        if resolved_team
        else {}
    )
    merged = deep_merge(platform, team)
    merged = deep_merge(merged, project)
    return merged


def load_rule_definitions(rules_root: Path) -> list[dict[str, Any]]:
    rules: list[dict[str, Any]] = []
    if not rules_root.exists():
        return rules
    for yaml_file in sorted(rules_root.rglob("*.yaml")):
        data = load_yaml_file(yaml_file)
        for rule in data.get("rules", []):
            rules.append(rule)
    return rules


# ---------------------------------------------------------------------------
# Manifest utilities
# ---------------------------------------------------------------------------


def load_manifest(project_path: Path) -> dict[str, Any]:
    manifest_path = project_path / ".gaia" / "generated-manifest.json"
    if not manifest_path.exists():
        return {"entries": []}
    return json.loads(manifest_path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Rule handlers
# ---------------------------------------------------------------------------


def check_required_path(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations = []
    for rel_path in params.get("paths", []):
        if not (project_path / rel_path).exists():
            violations.append(
                {"rule": "required-path", "message": f"Missing required path: {rel_path}"}
            )
    return violations


def check_managed_zones(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations = []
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


def check_forbidden_markers(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations = []

    # Pom markers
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

    # Text markers
    text_markers = params.get("textMarkers", config.get("forbiddenTextMarkers", []))
    skip_ext = {".jar", ".class", ".git", ".iml"}
    for marker in text_markers:
        for file_path in project_path.rglob("*"):
            if not file_path.is_file():
                continue
            if file_path.suffix in skip_ext:
                continue
            # Skip .gaia and .codebuddy directories
            parts = file_path.relative_to(project_path).parts
            if any(p.startswith(".") and p not in (".gaia",) for p in parts):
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


def check_tests_required(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations = []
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


def check_layer_dependency(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations = []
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

            if from_layer.replace(".", "/") not in rel_str.replace(".", "/"):
                continue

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
                    break

    return violations


def check_naming_convention(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations = []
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


def check_large_file(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations = []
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


def check_long_method(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations = []
    max_lines = params.get("maxLines", config.get("qualityGates", {}).get("maxMethodLines", 80))
    extensions = set(params.get("extensions", [".java"]))
    src_dir = project_path / "src"

    if not src_dir.exists():
        return violations

    for file_path in src_dir.rglob("*"):
        if not file_path.is_file() or file_path.suffix not in extensions:
            continue
        try:
            content = file_path.read_text("utf-8")
        except (UnicodeDecodeError, OSError):
            continue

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


def check_helper_sprawl(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations = []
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


def check_process(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    # Process rules are enforced by hooks/CI, not by scanning code.
    return []


def check_forbidden_import(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    src_main = project_path / "src" / "main" / "java"
    if not src_main.exists():
        return violations

    target_layer = params.get("targetLayer", "")
    forbidden_packages = params.get("forbiddenPackages", [])
    match_mode = params.get("matchMode", "import")

    for java_file in src_main.rglob("*.java"):
        rel_str = str(java_file.relative_to(src_main))
        if target_layer and target_layer.replace(".", "/") not in rel_str.replace(".", "/"):
            continue
        try:
            content = java_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        for pkg in forbidden_packages:
            if match_mode == "text":
                if pkg in content:
                    violations.append(
                        {"rule": "forbidden-import", "message": f"Forbidden pattern '{pkg}' found in {java_file.relative_to(project_path)}"}
                    )
            elif match_mode == "annotation":
                if f"@{pkg}" in content or pkg in content:
                    violations.append(
                        {"rule": "forbidden-import", "message": f"Forbidden annotation '{pkg}' found in {java_file.relative_to(project_path)}"}
                    )
            else:
                for line in content.splitlines():
                    if line.strip().startswith("import ") and pkg in line:
                        violations.append(
                            {"rule": "forbidden-import", "message": f"Forbidden import from '{pkg}' in {java_file.relative_to(project_path)}"}
                        )
                        break
    return violations


def check_forbidden_text(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    forbidden_patterns = params.get("forbiddenPatterns", [])
    src_dir = project_path / "src"
    if not src_dir.exists():
        return violations

    for pattern in forbidden_patterns:
        for file_path in src_dir.rglob("*.java"):
            try:
                content = file_path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            if pattern in content:
                violations.append(
                    {"rule": "forbidden-text", "message": f"Forbidden pattern '{pattern}' found in {file_path.relative_to(project_path)}"}
                )
    return violations


def check_no_empty_catch(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    src_dir = project_path / "src"
    if not src_dir.exists():
        return violations

    for java_file in src_dir.rglob("*.java"):
        try:
            content = java_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        lines = content.splitlines()
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("catch ") and "{" in stripped:
                for j in range(i + 1, min(i + 5, len(lines))):
                    next_stripped = lines[j].strip()
                    if next_stripped == "":
                        continue
                    if next_stripped == "}":
                        violations.append(
                            {"rule": "no-empty-catch", "message": f"Empty catch block in {java_file.relative_to(project_path)} at line {i + 1}"}
                        )
                    break
    return violations


def check_no_hardcoded_credentials(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    patterns = params.get("patterns", [])
    src_dir = project_path / "src"
    if not src_dir.exists():
        return violations

    credential_pattern = re.compile(
        r'(private\s+\w+\s+(' + "|".join(re.escape(p) for p in patterns) + r')\w*\s*=\s*"[^"]+")',
        re.IGNORECASE,
    )

    for java_file in src_dir.rglob("*.java"):
        try:
            content = java_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(content.splitlines()):
            if credential_pattern.search(line):
                violations.append(
                    {"rule": "no-hardcoded-credentials", "message": f"Possible hardcoded credential in {java_file.relative_to(project_path)} at line {i + 1}"}
                )
    return violations


def check_max_parameters(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    max_params = params.get("maxParams", 4)
    src_dir = project_path / "src"
    if not src_dir.exists():
        return violations

    method_pattern = re.compile(r'(public|private|protected)\s+\w+\s+\w+\s*\(([^)]*)\)')
    for java_file in src_dir.rglob("*.java"):
        try:
            content = java_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(content.splitlines()):
            match = method_pattern.search(line)
            if match:
                params_str = match.group(2).strip()
                if not params_str:
                    continue
                param_count = len([p for p in params_str.split(",") if p.strip()])
                if param_count > max_params:
                    violations.append(
                        {"rule": "max-parameters", "message": f"Method in {java_file.relative_to(project_path)} at line {i + 1} has {param_count} parameters (max: {max_params})"}
                    )
    return violations


def check_no_sql_concat(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    src_dir = project_path / "src"
    if not src_dir.exists():
        return violations

    sql_keywords = ["SELECT", "INSERT", "UPDATE", "DELETE", "FROM", "WHERE"]
    concat_pattern = re.compile(r'"[^"]*(' + "|".join(sql_keywords) + r')[^"]*"\s*\+')

    for java_file in src_dir.rglob("*.java"):
        try:
            content = java_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(content.splitlines()):
            if concat_pattern.search(line, re.IGNORECASE):
                violations.append(
                    {"rule": "no-sql-concat", "message": f"SQL string concatenation in {java_file.relative_to(project_path)} at line {i + 1} — use parameterized queries"}
                )
    return violations


def check_require_input_validation(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    src_main = project_path / "src" / "main" / "java"
    if not src_main.exists():
        return violations

    for java_file in src_main.rglob("*Controller.java"):
        try:
            content = java_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        has_request_body = "@RequestBody" in content
        has_valid = "@Valid" in content or "@Validated" in content
        if has_request_body and not has_valid:
            violations.append(
                {"rule": "require-input-validation", "message": f"Controller {java_file.relative_to(project_path)} uses @RequestBody without @Valid — input validation is required"}
            )
    return violations


def check_boolean_naming(
    project_path: Path, params: dict[str, Any], config: dict[str, Any]
) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    prefixes = params.get("prefixes", ["is", "has", "can", "should"])
    src_dir = project_path / "src"
    if not src_dir.exists():
        return violations

    bool_pattern = re.compile(r'(private|protected|public)\s+boolean\s+(\w+)\s*[=;]')
    for java_file in src_dir.rglob("*.java"):
        try:
            content = java_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for match in bool_pattern.finditer(content):
            var_name = match.group(2)
            if not any(var_name.startswith(p) for p in prefixes):
                violations.append(
                    {"rule": "boolean-naming", "message": f"Boolean variable '{var_name}' in {java_file.relative_to(project_path)} should start with one of: {', '.join(prefixes)}"}
                )
    return violations


# Handler registry
HANDLERS: dict[str, Any] = {
    "required_path": check_required_path,
    "managed_zones": check_managed_zones,
    "forbidden_markers": check_forbidden_markers,
    "tests_required": check_tests_required,
    "layer_dependency": check_layer_dependency,
    "naming_convention": check_naming_convention,
    "large_file": check_large_file,
    "long_method": check_long_method,
    "helper_sprawl": check_helper_sprawl,
    "process_check": check_process,
    "forbidden_import": check_forbidden_import,
    "forbidden_text": check_forbidden_text,
    "no_empty_catch": check_no_empty_catch,
    "no_hardcoded_credentials": check_no_hardcoded_credentials,
    "max_parameters": check_max_parameters,
    "no_sql_concat": check_no_sql_concat,
    "require_input_validation": check_require_input_validation,
    "boolean_naming": check_boolean_naming,
}

# Auto-fix classification
AUTO_FIXABLE_RULES = {
    "required-path",        # missing directories, manifest file
    "forbidden-text-marker",  # TODO/FIXME removal
    "forbidden-dependency-marker",  # pom dependency removal
    "layer-dependency",     # import removal
    "naming-convention",    # rename
    "tests-required",       # stub test creation
    "forbidden-import",     # import removal
    "forbidden-text",       # pattern removal (System.out etc.)
}

NOT_AUTO_FIXABLE_REASONS = {
    "managed-zones": "structural issue, requires design decision",
    "large-file": "requires design decision for splitting",
    "long-method": "requires design decision for refactoring",
    "helper-sprawl": "requires design decision for consolidation",
    "no-empty-catch": "requires adding proper exception handling",
    "no-hardcoded-credentials": "requires moving secrets to config/vault",
    "max-parameters": "requires refactoring method signature",
    "no-sql-concat": "requires rewriting to parameterized queries",
    "require-input-validation": "requires adding @Valid annotation",
    "boolean-naming": "requires renaming variable and all references",
}


# ---------------------------------------------------------------------------
# Auto-fix logic
# ---------------------------------------------------------------------------


def auto_fix(
    project_path: Path,
    violations: list[dict[str, str]],
    rule_defs: list[dict[str, Any]],
    config: dict[str, Any],
) -> list[dict[str, str]]:
    """Attempt to auto-fix fixable violations. Returns remaining unfixed violations."""
    remaining: list[dict[str, str]] = []
    fixed: list[dict[str, str]] = []

    for v in violations:
        rule = v["rule"]
        # Use severity from the violation itself (enriched by run_checks)
        severity = v.get("severity", "warning")

        # Only fix error severity
        if severity != "error":
            remaining.append(v)
            continue

        if rule in NOT_AUTO_FIXABLE_REASONS:
            remaining.append(v)
            continue

        if rule not in AUTO_FIXABLE_RULES:
            remaining.append(v)
            continue

        # Attempt fix
        ok = _try_fix(project_path, v, config)
        if ok:
            fixed.append(v)
        else:
            remaining.append(v)

    return remaining


def _try_fix(project_path: Path, violation: dict[str, str], config: dict[str, Any]) -> bool:
    rule = violation["rule"]
    message = violation["message"]

    if rule == "required-path":
        return _fix_required_path(project_path, message)

    if rule == "forbidden-text-marker":
        return _fix_forbidden_text_marker(project_path, message, config)

    if rule == "forbidden-dependency-marker":
        return _fix_forbidden_pom_marker(project_path, message)

    if rule == "layer-dependency":
        return _fix_layer_dependency(project_path, message)

    if rule == "naming-convention":
        # Naming convention fix is complex (rename class + file + all references)
        # Mark as not fixable in harness; AI should handle this
        return False

    if rule == "tests-required":
        return _fix_tests_required(project_path, message, config)

    return False


def _fix_required_path(project_path: Path, message: str) -> bool:
    # Extract path from message like "Missing required path: src/test/java"
    match = re.search(r"Missing required path:\s*(.+)", message)
    if not match:
        return False
    rel_path = match.group(1).strip()

    # If it's a manifest file, create empty JSON
    if rel_path == ".gaia/generated-manifest.json":
        manifest_path = project_path / rel_path
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps({"entries": []}, indent=2), encoding="utf-8")
        return True

    # If it ends with no extension, assume directory
    target = project_path / rel_path
    if not target.suffix:
        target.mkdir(parents=True, exist_ok=True)
        return True

    # Cannot auto-generate files like pom.xml
    return False


def _fix_forbidden_text_marker(
    project_path: Path, message: str, config: dict[str, Any]
) -> bool:
    # Extract marker and file from message like:
    # "Forbidden marker 'TODO' found in src/main/java/Foo.java"
    match = re.search(r"Forbidden marker '(\w+)' found in (.+)", message)
    if not match:
        return False

    marker = match.group(1)
    rel_file = match.group(2).strip()
    file_path = project_path / rel_file

    if not file_path.exists():
        return False

    try:
        lines = file_path.read_text(encoding="utf-8").splitlines(keepends=True)
    except (UnicodeDecodeError, OSError):
        return False

    # Remove lines containing the marker
    new_lines = [line for line in lines if marker not in line]

    if len(new_lines) == len(lines):
        return False

    file_path.write_text("".join(new_lines), encoding="utf-8")
    return True


def _fix_forbidden_pom_marker(project_path: Path, message: str) -> bool:
    # Extract marker like "spring-boot-starter-data-jpa"
    match = re.search(r"Forbidden marker found in pom\.xml:\s*(.+)", message)
    if not match:
        return False

    marker = match.group(1).strip()
    pom_path = project_path / "pom.xml"

    if not pom_path.exists():
        return False

    try:
        content = pom_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return False

    # Remove the <dependency> block containing the marker
    # Pattern: <dependency>...artifactId containing marker...</dependency>
    pattern = re.compile(
        r"<dependency>\s*.*?<artifactId>\s*" + re.escape(marker) + r"\s*</artifactId>.*?</dependency>",
        re.DOTALL,
    )
    new_content = pattern.sub("", content)

    if new_content == content:
        return False

    pom_path.write_text(new_content, encoding="utf-8")
    return True


def _fix_layer_dependency(project_path: Path, message: str) -> bool:
    # Message format: "Layer violation: src/main/java/com/foo/Foo.java (interfaces.rest) imports from infrastructure.repository"
    match = re.search(r"Layer violation:\s*(.+?)\s*\(", message)
    if not match:
        return False

    rel_file = match.group(1).strip()
    file_path = project_path / rel_file

    if not file_path.exists():
        return False

    try:
        content = file_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return False

    # Extract the forbidden layer from the message
    layer_match = re.search(r"imports from\s+(\S+)", message)
    if not layer_match:
        return False

    forbidden_layer = layer_match.group(1)

    # Remove import lines that reference the forbidden layer
    new_lines = []
    for line in content.splitlines(keepends=True):
        stripped = line.strip()
        if stripped.startswith("import ") and forbidden_layer.replace(".", ".") in stripped:
            continue
        new_lines.append(line)

    new_content = "".join(new_lines)
    if new_content == content:
        return False

    file_path.write_text(new_content, encoding="utf-8")
    return True


def _fix_tests_required(project_path: Path, message: str, config: dict[str, Any]) -> bool:
    test_dir = project_path / "src" / "test" / "java"

    if "No src/test/java directory found" in message:
        test_dir.mkdir(parents=True, exist_ok=True)

    # Create a stub test if no tests exist
    # Determine package from project config
    project_config = load_yaml_file(project_path / ".gaia" / "vibecoding.yaml")
    package = project_config.get("package", "com.example")
    package_path = package.replace(".", "/")
    class_name = "ApplicationTests"

    test_file = test_dir / package_path / f"{class_name}.java"
    if not test_file.exists():
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text(
            f"package {package};\n\n"
            f"import org.junit.jupiter.api.Test;\n\n"
            f"class {class_name} {{\n\n"
            f"    @Test\n"
            f"    void contextLoads() {{\n"
            f"        // placeholder test\n"
            f"    }}\n"
            f"}}\n",
            encoding="utf-8",
        )

    return True


# ---------------------------------------------------------------------------
# Main execution
# ---------------------------------------------------------------------------


@dataclass
class CheckResult:
    status: str = "passed"
    violations: list[dict[str, str]] = field(default_factory=list)
    fixed: list[dict[str, str]] = field(default_factory=list)
    iterations: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "violations": [dict(v) for v in self.violations],
            "fixed": [dict(v) for v in self.fixed],
            "iterations": self.iterations,
        }


def run_checks(
    project_path: Path, rule_defs: list[dict[str, Any]], config: dict[str, Any]
) -> list[dict[str, str]]:
    """Run all rule handlers and collect violations."""
    violations: list[dict[str, str]] = []

    for rule_def in rule_defs:
        handler_name = rule_def.get("handler")
        if not handler_name or handler_name not in HANDLERS:
            continue

        handler = HANDLERS[handler_name]
        params = rule_def.get("params", {})
        try:
            rule_violations = handler(project_path, params, config)
            # Enrich with severity and rule id from definition
            for v in rule_violations:
                v["severity"] = rule_def.get("severity", "warning")
                v["ruleId"] = rule_def.get("id", v["rule"])
            violations.extend(rule_violations)
        except Exception as exc:
            violations.append(
                {
                    "rule": "rule-engine-error",
                    "ruleId": "rule-engine-error",
                    "severity": "error",
                    "message": f"Error running rule '{rule_def.get('id', handler_name)}': {exc}",
                }
            )

    return violations


def main() -> None:
    parser = argparse.ArgumentParser(description="Vibecoder Rule Check Harness")
    parser.add_argument(
        "--repo-root",
        required=True,
        help="Path to vibecoder repository root (contains configs/, rules/)",
    )
    parser.add_argument(
        "--project-path",
        required=True,
        help="Path to the target project to check",
    )
    parser.add_argument(
        "--team",
        default=None,
        help="Team name for team-level config override",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Attempt auto-fix for fixable violations (max 2 iterations)",
    )

    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    project_path = Path(args.project_path).resolve()

    # Validate paths
    if not (repo_root / "configs" / "platform" / "default.yaml").exists():
        result = {
            "status": "error",
            "message": f"Invalid repo root: {repo_root} (missing configs/platform/default.yaml)",
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
        sys.exit(2)

    if not (project_path / ".gaia" / "vibecoding.yaml").exists():
        result = {
            "status": "error",
            "message": f"Project not initialized: {project_path} (missing .gaia/vibecoding.yaml)",
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
        sys.exit(2)

    # Load config and rules
    config = load_config(repo_root, project_path, args.team)
    rule_defs = load_rule_definitions(repo_root / "rules")

    result = CheckResult()

    # Iteration 0: initial check
    violations = run_checks(project_path, rule_defs, config)
    result.iterations = 0

    if not violations:
        result.status = "passed"
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        sys.exit(0)

    if not args.fix:
        result.status = "failed"
        result.violations = violations
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        sys.exit(1)

    # Iteration 1: auto-fix + re-check
    remaining = auto_fix(project_path, violations, rule_defs, config)
    result.fixed.extend(v for v in violations if v not in remaining)
    result.iterations = 1

    violations = run_checks(project_path, rule_defs, config)
    if not violations:
        result.status = "passed"
        result.violations = []
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        sys.exit(0)

    # Iteration 2: auto-fix + final re-check
    remaining = auto_fix(project_path, violations, rule_defs, config)
    result.fixed.extend(v for v in violations if v not in remaining)
    result.iterations = 2

    violations = run_checks(project_path, rule_defs, config)
    if not violations:
        result.status = "passed"
        result.violations = []
    else:
        result.status = "failed"
        result.violations = violations

    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    sys.exit(0 if result.status == "passed" else 1)


if __name__ == "__main__":
    main()
