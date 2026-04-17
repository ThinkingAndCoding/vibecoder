from __future__ import annotations

import shutil
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture()
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture()
def tmp_project_dir(tmp_path: Path) -> Path:
    """Temporary directory for project output."""
    return tmp_path / "out"


@pytest.fixture()
def lightweight_project(tmp_path: Path) -> Path:
    """Create a lightweight-layered project in a temp directory."""
    from vibecoder.engine.scaffold import initialize_project

    output_dir = tmp_path / "out"
    project_root = initialize_project(
        repo_root=REPO_ROOT,
        project_name="test-service",
        package_name="com.gaia.test",
        architecture_mode="lightweight-layered",
        output_dir=output_dir,
        team_name="platform",
    )
    return project_root


@pytest.fixture()
def full_ddd_project(tmp_path: Path) -> Path:
    """Create a full-ddd project in a temp directory."""
    from vibecoder.engine.scaffold import initialize_project

    output_dir = tmp_path / "out"
    project_root = initialize_project(
        repo_root=REPO_ROOT,
        project_name="ddd-service",
        package_name="com.gaia.ddd",
        architecture_mode="full-ddd",
        output_dir=output_dir,
        team_name="platform",
    )
    return project_root
