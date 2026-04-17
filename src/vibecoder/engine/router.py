from __future__ import annotations

from pathlib import Path

from .rule_engine import run_rule_check
from .scaffold import initialize_project
from .template import generate_template


class SkillRouter:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root

    def run_init(self, args) -> Path:
        return initialize_project(
            repo_root=self.repo_root,
            project_name=args.project_name,
            package_name=args.package_name,
            architecture_mode=args.architecture_mode,
            output_dir=Path(args.output_dir).resolve() if args.output_dir else None,
            team_name=args.team,
        )

    def run_generate(self, args) -> list[str]:
        return generate_template(
            repo_root=self.repo_root,
            project_path=Path(args.project_path).resolve(),
            template_name=args.template_name,
            resource_name=args.resource_name,
        )

    def run_check(self, args) -> dict:
        return run_rule_check(
            repo_root=self.repo_root,
            project_path=Path(args.project_path).resolve(),
            team_name=args.team,
        )

    def run_hooks_install(self, args) -> list[str]:
        return install_hooks(
            repo_root=self.repo_root,
            project_path=Path(args.project_path).resolve(),
        )


def install_hooks(repo_root: Path, project_path: Path) -> list[str]:
    hooks_source = repo_root / "harness" / "hooks"
    git_hooks_dir = project_path / ".git" / "hooks"
    if not git_hooks_dir.exists():
        raise FileNotFoundError(
            f"No .git/hooks directory found at {project_path}. "
            "Initialize a git repository first."
        )

    installed: list[str] = []
    for hook_file in sorted(hooks_source.iterdir()):
        if hook_file.is_dir() or hook_file.name.endswith(".sample"):
            continue
        target = git_hooks_dir / hook_file.name
        content = hook_file.read_text(encoding="utf-8")
        # Replace placeholder with actual repo root
        content = content.replace("__REPO_ROOT__", str(repo_root))
        target.write_text(content, encoding="utf-8")
        target.chmod(0o755)
        installed.append(hook_file.name)
    return installed
