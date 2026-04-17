from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def _run_cli(*args: str, repo_root: str | None = None) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-m", "vibecoder.cli"]
    if repo_root:
        cmd.extend(["--repo-root", repo_root])
    cmd.extend(args)
    return subprocess.run(cmd, capture_output=True, text=True, timeout=30)


def test_cli_init_command(tmp_path: Path, repo_root: Path) -> None:
    result = _run_cli(
        "init",
        "--project-name", "cli-svc",
        "--package-name", "com.gaia.cli",
        "--architecture-mode", "lightweight-layered",
        "--output-dir", str(tmp_path),
        "--team", "platform",
        repo_root=str(repo_root),
    )
    assert result.returncode == 0
    assert (tmp_path / "cli-svc" / "pom.xml").exists()


def test_cli_check_command_pass(tmp_path: Path, repo_root: Path) -> None:
    _run_cli(
        "init",
        "--project-name", "check-svc",
        "--package-name", "com.gaia.check",
        "--architecture-mode", "lightweight-layered",
        "--output-dir", str(tmp_path),
        "--team", "platform",
        repo_root=str(repo_root),
    )
    result = _run_cli(
        "check",
        "--project-path", str(tmp_path / "check-svc"),
        "--format", "json",
        repo_root=str(repo_root),
    )
    assert result.returncode == 0


def test_cli_check_command_fail_exit_code(tmp_path: Path, repo_root: Path) -> None:
    result = _run_cli(
        "check",
        "--project-path", str(tmp_path / "nonexistent"),
        repo_root=str(repo_root),
    )
    assert result.returncode != 0
