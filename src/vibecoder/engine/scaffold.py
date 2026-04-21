from __future__ import annotations

from pathlib import Path

from .config_loader import load_config, load_scaffold_config, write_yaml_file
from .manifest import append_manifest_entry
from .utils import copy_template_tree, ensure_directory, to_package_path, to_pascal_case


def initialize_project(
    repo_root: Path,
    project_name: str,
    package_name: str,
    architecture_mode: str,
    output_dir: Path | None,
    team_name: str | None,
) -> Path:
    project_root = (output_dir or repo_root / "out") / project_name
    if project_root.exists():
        raise FileExistsError(f"Project already exists: {project_root}")

    scaffold_root = repo_root / "scaffolds" / "java" / architecture_mode / "files"
    if not scaffold_root.exists():
        raise FileNotFoundError(f"Scaffold not found for architecture mode: {architecture_mode}")

    config = load_config(repo_root, team_name=team_name)
    scaffold_meta = load_scaffold_config(repo_root, architecture_mode)
    scaffold_version = scaffold_meta.get("version", "0.0.0")

    # Use scaffold.yaml baseDependencies if available, fall back to config
    base_deps = scaffold_meta.get("baseDependencies") or config.merged.get("dependencyBundles", {}).get("base", [])
    package_path = to_package_path(package_name)
    replacements = {
        "PROJECT_NAME": project_name,
        "PROJECT_NAME_PASCAL": to_pascal_case(project_name),
        "PACKAGE_NAME": package_name,
        "PACKAGE_PATH": package_path,
        "ARCHITECTURE_MODE": architecture_mode,
        "JAVA_VERSION": str(config.merged.get("javaVersion", 21)),
        "SPRING_BOOT_VERSION": str(config.merged.get("springBootVersion", "4.0.3")),
        "BASE_DEPENDENCIES": render_dependencies(base_deps),
        "SCAFFOLD_VERSION": scaffold_version,
    }

    ensure_directory(project_root)
    created_files = copy_template_tree(scaffold_root, project_root, replacements, project_root)

    project_config = {
        "projectName": project_name,
        "packageName": package_name,
        "architectureMode": architecture_mode,
        "scaffoldVersion": scaffold_version,
        "team": team_name or config.merged.get("defaultTeam"),
        "qualityGates": config.merged.get("qualityGates", {}),
        "openapiPolicy": config.merged.get("openapiPolicy", {}),
        "managedZones": config.merged.get("managedZones", []),
    }
    write_yaml_file(project_root / ".gaia" / "vibecoding.yaml", project_config)
    append_manifest_entry(
        project_root,
        action="project-init",
        source=f"scaffolds/java/{architecture_mode}",
        files=created_files + [".gaia/vibecoding.yaml"],
        metadata={
            "projectName": project_name,
            "packageName": package_name,
            "architectureMode": architecture_mode,
            "scaffoldVersion": scaffold_version,
        },
    )
    # Initialize git repo and install hooks
    from .router import install_hooks
    import subprocess
    subprocess.run(["git", "init"], cwd=project_root, check=True,
                   capture_output=True)
    install_hooks(repo_root, project_root)
    return project_root


def render_dependencies(dependencies: list[dict]) -> str:
    blocks: list[str] = []
    for dependency in dependencies:
        blocks.append(
            "\n".join(
                [
                    "        <dependency>",
                    f"            <groupId>{dependency['groupId']}</groupId>",
                    f"            <artifactId>{dependency['artifactId']}</artifactId>",
                    "        </dependency>",
                ]
            )
        )
    return "\n".join(blocks)
