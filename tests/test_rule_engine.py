from __future__ import annotations

from pathlib import Path

from vibecoder.engine.rule_engine import (
    RULE_HANDLERS,
    load_rule_definitions,
    run_rule_check,
)


def test_rule_engine_required_path_passes(lightweight_project: Path, repo_root: Path) -> None:
    report = run_rule_check(repo_root, lightweight_project)
    required_path_violations = [v for v in report["violations"] if v["rule"] == "required-path"]
    assert len(required_path_violations) == 0


def test_rule_engine_required_path_fails_missing_pom(tmp_path: Path, repo_root: Path) -> None:
    project = tmp_path / "empty-project"
    project.mkdir()
    (project / ".gaia").mkdir()
    (project / ".gaia" / "vibecoding.yaml").write_text("architectureMode: lightweight-layered\npackageName: com.test\n")
    (project / ".gaia" / "generated-manifest.json").write_text('{"entries":[]}')
    report = run_rule_check(repo_root, project)
    required_violations = [v for v in report["violations"] if v["rule"] == "required-path"]
    assert len(required_violations) > 0


def test_rule_engine_tests_required_passes(lightweight_project: Path, repo_root: Path) -> None:
    report = run_rule_check(repo_root, lightweight_project)
    test_violations = [v for v in report["violations"] if v["rule"] == "tests-required"]
    assert len(test_violations) == 0


def test_rule_engine_forbidden_markers_detects_todo(tmp_path: Path, repo_root: Path) -> None:
    project = tmp_path / "marker-project"
    src = project / "src" / "main" / "java" / "com" / "test"
    src.mkdir(parents=True)
    (src / "Bad.java").write_text("// TODO fix this\npackage com.test;\n")
    (project / "pom.xml").write_text("<project></project>")
    (project / ".gaia").mkdir()
    (project / ".gaia" / "vibecoding.yaml").write_text("architectureMode: lightweight-layered\npackageName: com.test\n")
    (project / ".gaia" / "generated-manifest.json").write_text('{"entries":[]}')
    test_src = project / "src" / "test" / "java"
    test_src.mkdir(parents=True)
    (test_src / "DummyTest.java").write_text("class DummyTest {}")

    report = run_rule_check(repo_root, project)
    marker_violations = [v for v in report["violations"] if v["rule"] == "forbidden-text-marker"]
    assert len(marker_violations) > 0


def test_rule_engine_all_handlers_registered() -> None:
    expected_handlers = [
        "required_path", "managed_zones", "forbidden_markers", "tests_required",
        "layer_dependency", "naming_convention", "large_file", "long_method",
        "helper_sprawl", "process_check",
    ]
    for handler in expected_handlers:
        assert handler in RULE_HANDLERS, f"Handler '{handler}' not registered"


def test_rule_engine_loads_from_yaml(repo_root: Path) -> None:
    rules_root = repo_root / "rules"
    definitions = load_rule_definitions(rules_root)
    assert len(definitions) > 0
    handler_names = {d.get("handler") for d in definitions}
    assert "required_path" in handler_names
    assert "forbidden_markers" in handler_names


def test_rule_engine_layer_dependency_violation(tmp_path: Path, repo_root: Path) -> None:
    project = tmp_path / "layer-violation"
    src = project / "src" / "main" / "java" / "com" / "test" / "interfaces" / "rest"
    src.mkdir(parents=True)
    (src / "BadController.java").write_text(
        "package com.test.interfaces.rest;\n"
        "import com.test.infrastructure.repository.SomeRepository;\n"
        "public class BadController {}\n"
    )
    (project / "pom.xml").write_text("<project></project>")
    (project / ".gaia").mkdir()
    (project / ".gaia" / "vibecoding.yaml").write_text("architectureMode: full-ddd\npackageName: com.test\n")
    (project / ".gaia" / "generated-manifest.json").write_text('{"entries":[]}')
    test_src = project / "src" / "test" / "java"
    test_src.mkdir(parents=True)
    (test_src / "DummyTest.java").write_text("class DummyTest {}")

    report = run_rule_check(repo_root, project)
    layer_violations = [v for v in report["violations"] if v["rule"] == "layer-dependency"]
    assert len(layer_violations) > 0
