from __future__ import annotations

from pathlib import Path

from vibecoder.engine.rule_engine import run_rule_check
from vibecoder.engine.scaffold import initialize_project
from vibecoder.engine.template import generate_template


def test_integration_full_workflow_lightweight(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root,
        project_name="integ-svc",
        package_name="com.gaia.integ",
        architecture_mode="lightweight-layered",
        output_dir=tmp_path,
        team_name="platform",
    )
    generate_template(repo_root, project_root, "rest-endpoint", "order")
    generate_template(repo_root, project_root, "dto-assembler", "order")

    report = run_rule_check(repo_root, project_root)
    assert report["status"] == "passed", f"Violations: {report['violations']}"


def test_integration_full_workflow_full_ddd(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root,
        project_name="integ-ddd",
        package_name="com.gaia.integddd",
        architecture_mode="full-ddd",
        output_dir=tmp_path,
        team_name="platform",
    )
    generate_template(repo_root, project_root, "rest-endpoint", "product")
    generate_template(repo_root, project_root, "dto-assembler", "product")

    report = run_rule_check(repo_root, project_root)
    assert report["status"] == "passed", f"Violations: {report['violations']}"


def test_integration_check_fails_after_removing_required_file(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root,
        project_name="fail-svc",
        package_name="com.gaia.fail",
        architecture_mode="lightweight-layered",
        output_dir=tmp_path,
        team_name="platform",
    )
    (project_root / "pom.xml").unlink()
    report = run_rule_check(repo_root, project_root)
    assert report["status"] == "failed"


def test_integration_check_fails_after_adding_forbidden_text(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root,
        project_name="forbid-svc",
        package_name="com.gaia.forbid",
        architecture_mode="lightweight-layered",
        output_dir=tmp_path,
        team_name="platform",
    )
    src_dir = project_root / "src" / "main" / "java" / "com" / "gaia" / "forbid"
    (src_dir / "BadFile.java").write_text("// TODO fix this\npackage com.gaia.forbid;\npublic class BadFile {}\n")
    report = run_rule_check(repo_root, project_root)
    marker_violations = [v for v in report["violations"] if v["rule"] == "forbidden-text-marker"]
    assert len(marker_violations) > 0
