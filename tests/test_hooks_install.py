from __future__ import annotations

from pathlib import Path

from vibecoder.engine.router import install_hooks


def test_hooks_install_creates_pre_commit(tmp_path: Path, repo_root: Path) -> None:
    git_dir = tmp_path / "project" / ".git" / "hooks"
    git_dir.mkdir(parents=True)
    installed = install_hooks(repo_root, tmp_path / "project")
    assert any("pre-commit" in h for h in installed)
    assert (git_dir / "pre-commit").exists()


def test_hooks_install_creates_commit_msg(tmp_path: Path, repo_root: Path) -> None:
    git_dir = tmp_path / "project" / ".git" / "hooks"
    git_dir.mkdir(parents=True)
    installed = install_hooks(repo_root, tmp_path / "project")
    assert any("commit-msg" in h for h in installed)
    assert (git_dir / "commit-msg").exists()


def test_hooks_install_makes_executable(tmp_path: Path, repo_root: Path) -> None:
    git_dir = tmp_path / "project" / ".git" / "hooks"
    git_dir.mkdir(parents=True)
    install_hooks(repo_root, tmp_path / "project")
    hook = git_dir / "pre-commit"
    assert hook.exists()
    import os
    assert os.access(hook, os.X_OK)


def test_hooks_install_raises_if_no_git(tmp_path: Path, repo_root: Path) -> None:
    import pytest
    project = tmp_path / "nogit-project"
    project.mkdir()
    with pytest.raises(FileNotFoundError, match="No .git/hooks"):
        install_hooks(repo_root, project)
