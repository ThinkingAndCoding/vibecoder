from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config_loader import load_yaml_file
from .rule_engine import run_rule_check
from .scaffold import initialize_project
from .template import generate_template


@dataclass
class ResourceSpec:
    name: str
    templates: list[str]


@dataclass
class ProjectSpec:
    name: str
    package: str
    architecture: str
    team: str | None
    resources: list[ResourceSpec]
    output_dir: str


def parse_requirements(requirements_path: Path) -> ProjectSpec:
    data = load_yaml_file(requirements_path)
    project = data.get("project", {})
    if not project.get("name") or not project.get("package"):
        raise ValueError("Requirements file must specify project.name and project.package")

    resources: list[ResourceSpec] = []
    for res in data.get("resources", []):
        if not res.get("name"):
            raise ValueError("Each resource must have a name")
        resources.append(
            ResourceSpec(
                name=res["name"],
                templates=res.get("templates", ["rest-endpoint"]),
            )
        )

    return ProjectSpec(
        name=project["name"],
        package=project["package"],
        architecture=project.get("architecture", "lightweight-layered"),
        team=project.get("team"),
        resources=resources,
        output_dir=data.get("outputDir", "./out"),
    )


@dataclass
class RunResult:
    project_path: Path
    init_success: bool
    generated_resources: list[dict[str, Any]]
    check_passed: bool
    check_report: dict[str, Any] | None
    errors: list[str]


def run_from_requirements(repo_root: Path, requirements_path: Path) -> RunResult:
    spec = parse_requirements(requirements_path)
    output_dir = Path(spec.output_dir).resolve()
    errors: list[str] = []
    generated_resources: list[dict[str, Any]] = []

    # Step 1: Init project
    try:
        project_path = initialize_project(
            repo_root=repo_root,
            project_name=spec.name,
            package_name=spec.package,
            architecture_mode=spec.architecture,
            output_dir=output_dir,
            team_name=spec.team,
        )
        init_success = True
    except Exception as exc:
        errors.append(f"Init failed: {exc}")
        return RunResult(
            project_path=Path(str(output_dir / spec.name)),
            init_success=False,
            generated_resources=[],
            check_passed=False,
            check_report=None,
            errors=errors,
        )

    # Step 2: Generate templates for each resource
    for resource in spec.resources:
        for template_name in resource.templates:
            try:
                created_files = generate_template(
                    repo_root=repo_root,
                    project_path=project_path,
                    template_name=template_name,
                    resource_name=resource.name,
                )
                generated_resources.append(
                    {
                        "resource": resource.name,
                        "template": template_name,
                        "files": created_files,
                        "status": "success",
                    }
                )
            except Exception as exc:
                generated_resources.append(
                    {
                        "resource": resource.name,
                        "template": template_name,
                        "files": [],
                        "status": "failed",
                        "error": str(exc),
                    }
                )
                errors.append(f"Generate {resource.name}/{template_name} failed: {exc}")

    # Step 3: Run rule check
    check_report: dict[str, Any] | None = None
    check_passed = False
    try:
        check_report = run_rule_check(repo_root, project_path, team_name=spec.team)
        check_passed = check_report["status"] == "passed"
    except Exception as exc:
        errors.append(f"Check failed: {exc}")

    return RunResult(
        project_path=project_path,
        init_success=init_success,
        generated_resources=generated_resources,
        check_passed=check_passed,
        check_report=check_report,
        errors=errors,
    )
