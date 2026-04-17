from __future__ import annotations

import json
from pathlib import Path

from vibecoder.engine.manifest import append_manifest_entry, load_manifest


def test_manifest_append_entry(tmp_path: Path) -> None:
    project_path = tmp_path / "test-project"
    gaia_dir = project_path / ".gaia"
    gaia_dir.mkdir(parents=True)

    append_manifest_entry(
        project_path,
        action="project-init",
        source="scaffolds/java/lightweight-layered",
        files=["pom.xml", "src/main/java/App.java"],
        metadata={"projectName": "test"},
    )
    manifest = load_manifest(project_path)
    assert len(manifest["entries"]) == 1
    assert manifest["entries"][0]["action"] == "project-init"


def test_manifest_load_default(tmp_path: Path) -> None:
    project_path = tmp_path / "missing-project"
    manifest = load_manifest(project_path)
    assert manifest == {"entries": []}


def test_manifest_records_template_version(tmp_path: Path) -> None:
    project_path = tmp_path / "version-project"
    gaia_dir = project_path / ".gaia"
    gaia_dir.mkdir(parents=True)

    append_manifest_entry(
        project_path,
        action="template-generate",
        source="templates/java/lightweight-layered/rest-endpoint",
        files=["OrderController.java"],
        metadata={"resourceName": "order"},
        template_version="0.1.0",
    )
    manifest = load_manifest(project_path)
    assert manifest["entries"][0]["templateVersion"] == "0.1.0"
