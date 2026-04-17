from __future__ import annotations

from pathlib import Path

import pytest

from vibecoder.engine.scaffold import initialize_project


def test_scaffold_init_lightweight_creates_project(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root,
        project_name="demo-svc",
        package_name="com.gaia.demo",
        architecture_mode="lightweight-layered",
        output_dir=tmp_path,
        team_name="platform",
    )
    assert project_root.exists()
    assert (project_root / "pom.xml").exists()
    assert (project_root / "src" / "main" / "java").exists()
    assert (project_root / "src" / "test" / "java").exists()


def test_scaffold_init_full_ddd_creates_project(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root,
        project_name="ddd-svc",
        package_name="com.gaia.ddd",
        architecture_mode="full-ddd",
        output_dir=tmp_path,
        team_name="platform",
    )
    assert project_root.exists()
    assert (project_root / "pom.xml").exists()
    domain_dir = project_root / "src" / "main" / "java" / "com" / "gaia" / "ddd" / "domain" / "model"
    assert domain_dir.exists()


def test_scaffold_init_rejects_duplicate_project(tmp_path: Path, repo_root: Path) -> None:
    initialize_project(
        repo_root=repo_root,
        project_name="dup-svc",
        package_name="com.gaia.dup",
        architecture_mode="lightweight-layered",
        output_dir=tmp_path,
        team_name="platform",
    )
    with pytest.raises(FileExistsError):
        initialize_project(
            repo_root=repo_root,
            project_name="dup-svc",
            package_name="com.gaia.dup",
            architecture_mode="lightweight-layered",
            output_dir=tmp_path,
            team_name="platform",
        )


def test_scaffold_init_creates_gaia_config(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root,
        project_name="cfg-svc",
        package_name="com.gaia.cfg",
        architecture_mode="lightweight-layered",
        output_dir=tmp_path,
        team_name="platform",
    )
    config_path = project_root / ".gaia" / "vibecoding.yaml"
    assert config_path.exists()


def test_scaffold_init_creates_manifest(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root,
        project_name="man-svc",
        package_name="com.gaia.man",
        architecture_mode="lightweight-layered",
        output_dir=tmp_path,
        team_name="platform",
    )
    manifest_path = project_root / ".gaia" / "generated-manifest.json"
    assert manifest_path.exists()


def test_scaffold_pom_contains_gaia_gfs_dependencies(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root,
        project_name="dep-svc",
        package_name="com.gaia.dep",
        architecture_mode="lightweight-layered",
        output_dir=tmp_path,
        team_name="platform",
    )
    pom_text = (project_root / "pom.xml").read_text()
    assert "gaia-gfs-web-core" in pom_text
    assert "gaia-gfs-core" in pom_text
    assert "gaia-gfs-apollo-client" in pom_text


def test_scaffold_version_recorded(tmp_path: Path, repo_root: Path) -> None:
    project_root = initialize_project(
        repo_root=repo_root,
        project_name="ver-svc",
        package_name="com.gaia.ver",
        architecture_mode="lightweight-layered",
        output_dir=tmp_path,
        team_name="platform",
    )
    config_text = (project_root / ".gaia" / "vibecoding.yaml").read_text()
    assert "scaffoldVersion" in config_text
