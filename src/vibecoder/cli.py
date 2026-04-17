from __future__ import annotations

import argparse
import json
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .engine.router import SkillRouter

console = Console(stderr=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vibecoder")
    parser.add_argument(
        "--repo-root",
        default=None,
        help="vibecoder repo root (auto-detected if omitted)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # init
    init_parser = subparsers.add_parser("init", help="initialize a new Java project")
    init_parser.add_argument("--project-name", required=True)
    init_parser.add_argument("--package-name", required=True)
    init_parser.add_argument(
        "--architecture-mode",
        choices=["lightweight-layered", "full-ddd"],
        default="lightweight-layered",
    )
    init_parser.add_argument("--team")
    init_parser.add_argument("--output-dir")

    # generate
    gen_parser = subparsers.add_parser("generate", help="generate template code into a managed project")
    gen_parser.add_argument("--project-path", required=True)
    gen_parser.add_argument(
        "--template-name",
        choices=["rest-endpoint", "dto-assembler"],
        default="rest-endpoint",
    )
    gen_parser.add_argument("--resource-name", required=True)

    # check
    check_parser = subparsers.add_parser("check", help="run rule checks against a project")
    check_parser.add_argument("--project-path", required=True)
    check_parser.add_argument("--team")
    check_parser.add_argument("--format", choices=["json", "text"], default="json")

    # hooks-install
    hooks_parser = subparsers.add_parser("hooks-install", help="install Git hooks into a project")
    hooks_parser.add_argument("--project-path", required=True)

    return parser


def _resolve_repo_root(args: argparse.Namespace) -> Path:
    if args.repo_root:
        return Path(args.repo_root).resolve()
    # Auto-detect: walk up from this file to find configs/ directory
    current = Path(__file__).resolve().parent
    for parent in [current, *current.parents]:
        if (parent / "configs" / "platform" / "default.yaml").exists():
            return parent
    return Path(__file__).resolve().parent.parent


def _print_check_report_text(report: dict) -> None:
    status = report["status"]
    if status == "passed":
        console.print("[green]PASSED[/green] All rule checks passed.")
    else:
        console.print(f"[red]FAILED[/red] {len(report['violations'])} violation(s) found:")
        table = Table(show_header=True)
        table.add_column("Rule")
        table.add_column("Message")
        for v in report["violations"]:
            table.add_row(v.get("rule", ""), v.get("message", ""))
        console.print(table)


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    repo_root = _resolve_repo_root(args)
    router = SkillRouter(repo_root)

    if args.command == "init":
        project_root = router.run_init(args)
        console.print(f"[green]Project initialized:[/green] {project_root}")
        return

    if args.command == "generate":
        created_files = router.run_generate(args)
        # Output JSON to stdout for script consumption
        print(json.dumps({"createdFiles": created_files}, ensure_ascii=False, indent=2))
        console.print(f"Generated {len(created_files)} file(s)")
        return

    if args.command == "check":
        report = router.run_check(args)
        if args.format == "json":
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            _print_check_report_text(report)
        if report["status"] != "passed":
            raise SystemExit(1)
        return

    if args.command == "hooks-install":
        installed = router.run_hooks_install(args)
        console.print(f"[green]Installed {len(installed)} hook(s):[/green]")
        for h in installed:
            console.print(f"  {h}")
        return


if __name__ == "__main__":
    main()
