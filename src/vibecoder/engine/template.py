from __future__ import annotations

from pathlib import Path

from .config_loader import load_project_config, load_template_config
from .manifest import append_manifest_entry
from .utils import copy_template_tree, slugify, to_camel_case, to_package_path, to_pascal_case


def generate_template(
    repo_root: Path,
    project_path: Path,
    template_name: str,
    resource_name: str,
) -> list[str]:
    project_config = load_project_config(project_path)
    architecture_mode = project_config.get("architectureMode")
    package_name = project_config.get("packageName")
    if not architecture_mode or not package_name:
        raise ValueError("Project config is missing architectureMode or packageName")

    template_meta = load_template_config(repo_root, architecture_mode, template_name)
    _validate_scaffold_compatibility(template_meta, architecture_mode, template_name)

    template_version = template_meta.get("version", "0.0.0")
    template_root = repo_root / "templates" / "java" / architecture_mode / template_name / "files"
    if not template_root.exists():
        raise FileNotFoundError(f"Template not found: {template_name}")

    replacements = {
        "PACKAGE_NAME": package_name,
        "PACKAGE_PATH": to_package_path(package_name),
        "RESOURCE_NAME": slugify(resource_name),
        "RESOURCE_NAME_PASCAL": to_pascal_case(resource_name),
        "RESOURCE_NAME_CAMEL": to_camel_case(resource_name),
    }
    created_files = copy_template_tree(template_root, project_path, replacements, project_path)
    append_manifest_entry(
        project_path,
        action="template-generate",
        source=f"templates/java/{architecture_mode}/{template_name}",
        files=created_files,
        metadata={
            "resourceName": resource_name,
            "templateName": template_name,
            "architectureMode": architecture_mode,
        },
        template_version=template_version,
    )
    return created_files


def _validate_scaffold_compatibility(
    template_meta: dict, architecture_mode: str, template_name: str
) -> None:
    compatible = template_meta.get("compatibleScaffolds", [])
    if compatible and architecture_mode not in compatible:
        raise ValueError(
            f"Template '{template_name}' is not compatible with "
            f"architecture mode '{architecture_mode}'. "
            f"Compatible scaffolds: {compatible}"
        )
