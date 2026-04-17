from __future__ import annotations

from pathlib import Path

import pytest

from vibecoder.engine.scaffold import initialize_project
from vibecoder.engine.template import generate_template


def test_template_generate_rest_endpoint_lightweight(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root, project_name="tpl-svc", package_name="com.gaia.tpl",
        architecture_mode="lightweight-layered", output_dir=tmp_path, team_name="platform",
    )
    created = generate_template(repo_root, project_root, "rest-endpoint", "order")
    assert len(created) > 0
    assert any("OrderController" in f for f in created)
    assert any("OrderApplicationService" in f for f in created)


def test_template_generate_rest_endpoint_full_ddd(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root, project_name="tpl-ddd", package_name="com.gaia.tpl",
        architecture_mode="full-ddd", output_dir=tmp_path, team_name="platform",
    )
    created = generate_template(repo_root, project_root, "rest-endpoint", "product")
    assert len(created) > 0
    assert any("ProductController" in f for f in created)
    assert any("ProductView" in f for f in created)
    assert any("ProductRepository" in f for f in created)


def test_template_generate_dto_assembler(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root, project_name="dto-svc", package_name="com.gaia.dto",
        architecture_mode="lightweight-layered", output_dir=tmp_path, team_name="platform",
    )
    created = generate_template(repo_root, project_root, "dto-assembler", "order")
    assert len(created) > 0
    assert any("OrderRequest" in f for f in created)
    assert any("OrderResponse" in f for f in created)
    assert any("OrderAssembler" in f for f in created)


def test_template_generate_rejects_incompatible_scaffold(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root, project_name="inc-svc", package_name="com.gaia.inc",
        architecture_mode="lightweight-layered", output_dir=tmp_path, team_name="platform",
    )
    with pytest.raises(ValueError, match="not compatible"):
        # Try to use a full-ddd only template path (this would fail if template.yaml
        # specifies compatibleScaffolds as [full-ddd] only)
        # For now, the lightweight-layered rest-endpoint template is compatible,
        # so we test the validation logic directly
        from vibecoder.engine.template import _validate_scaffold_compatibility
        _validate_scaffold_compatibility(
            {"compatibleScaffolds": ["full-ddd"]},
            "lightweight-layered",
            "rest-endpoint",
        )


def test_template_generate_records_manifest(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root, project_name="man-tpl-svc", package_name="com.gaia.man",
        architecture_mode="lightweight-layered", output_dir=tmp_path, team_name="platform",
    )
    generate_template(repo_root, project_root, "rest-endpoint", "item")
    import json
    manifest = json.loads((project_root / ".gaia" / "generated-manifest.json").read_text())
    template_entries = [e for e in manifest["entries"] if e["action"] == "template-generate"]
    assert len(template_entries) == 1
