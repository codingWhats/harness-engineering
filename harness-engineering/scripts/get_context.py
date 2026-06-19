#!/usr/bin/env python3
"""按模式输出 Agent 应读取的 Harness Context 路由信息。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[1]
REFERENCE_DIR = SKILL_DIR / "references"


class ChineseArgumentParser(argparse.ArgumentParser):
    def format_usage(self) -> str:
        return super().format_usage().replace("usage:", "用法:", 1)

    def format_help(self) -> str:
        return super().format_help().replace("usage:", "用法:", 1)

    def error(self, message: str) -> None:
        self.print_usage()
        raise SystemExit(f"{self.prog}: 错误：{message}\n")


def relative_existing_files(target: Path, candidates: list[str]) -> list[str]:
    return [relative for relative in candidates if (target / relative).is_file()]


def list_markdown_files(target: Path, directory: str) -> list[str]:
    root = target / directory
    if not root.exists():
        return []
    return sorted(path.relative_to(target).as_posix() for path in root.rglob("*.md") if path.is_file())


def build_map_context(target: Path) -> dict:
    return {
        "mode": "map",
        "target": str(target),
        "entry_points": {
            "agent_instructions": relative_existing_files(target, ["AGENTS.md", "CLAUDE.md", "CODEX.md"]),
            "architecture": list_markdown_files(target, "docs/architecture"),
            "specs": list_markdown_files(target, "docs/specs"),
            "plans": list_markdown_files(target, "docs/plans"),
        },
        "next_actions": [
            "先阅读 AGENTS.md，再按任务读取相关 docs。",
            "架构、模块边界、编码约束读取 docs/architecture/。",
            "用户可见行为和业务规则读取 docs/specs/。",
            "执行计划、handoff 和技术债读取 docs/plans/。",
        ],
    }


def task_files(target: Path, task_dir: Path) -> dict:
    files = sorted(path.relative_to(target).as_posix() for path in task_dir.rglob("*") if path.is_file())
    context_manifests = [
        path
        for path in files
        if path.endswith("implement.jsonl") or path.endswith("check.jsonl")
    ]
    return {
        "name": task_dir.name,
        "path": task_dir.relative_to(target).as_posix(),
        "files": files,
        "context_manifests": context_manifests,
    }


def build_task_context(target: Path) -> dict:
    active_root = target / "docs/plans/active"
    active_tasks = []
    if active_root.exists():
        for task_dir in sorted(path for path in active_root.iterdir() if path.is_dir()):
            active_tasks.append(task_files(target, task_dir))

    return {
        "mode": "task",
        "target": str(target),
        "active_tasks": active_tasks,
        "next_actions": [
            "先阅读 active task 的 prd.md 或 plan.md。",
            "实现前读取 implement.jsonl 中列出的 Context。",
            "完成前读取 check.jsonl 中列出的验证 Context。",
            "完成后将结果移动或记录到 docs/plans/completed/。",
        ],
    }


def first_heading(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def build_refs_context() -> dict:
    references = []
    for path in sorted(REFERENCE_DIR.glob("*.md")):
        references.append(
            {
                "path": path.relative_to(SKILL_DIR).as_posix(),
                "title": first_heading(path),
            }
        )
    return {
        "mode": "refs",
        "target": str(SKILL_DIR),
        "references": references,
        "next_actions": [
            "只读取当前任务相关的 reference 模块。",
            "Setup 读取 01，Context 读取 02，约束读取 03，开发流程读取 07，失败诊断读取 08。",
        ],
    }


def render_markdown(report: dict) -> str:
    lines = [f"# Harness Context：{report['mode']}", "", f"- 目标：`{report['target']}`", ""]
    if report["mode"] == "map":
        lines.append("## 入口文件")
        for group, paths in report["entry_points"].items():
            lines.append(f"### {group}")
            lines.extend(f"- `{path}`" for path in paths)
            if not paths:
                lines.append("- 无")
    elif report["mode"] == "task":
        lines.append("## Active Tasks")
        if not report["active_tasks"]:
            lines.append("- 无")
        for task in report["active_tasks"]:
            lines.append(f"### {task['name']}")
            lines.append(f"- 路径：`{task['path']}`")
            lines.append("- 文件：")
            lines.extend(f"  - `{path}`" for path in task["files"])
    else:
        lines.append("## Reference 模块")
        lines.extend(f"- `{item['path']}`：{item['title']}" for item in report["references"])

    lines.extend(["", "## 下一步"])
    lines.extend(f"- {item}" for item in report["next_actions"])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = ChineseArgumentParser(
        description=__doc__,
        add_help=False,
        usage="%(prog)s [-h] [--target 目录] [--mode {map,task,refs}] [--format {markdown,json}]",
    )
    options = parser.add_argument_group("选项")
    options.add_argument("-h", "--help", action="help", help="显示帮助信息并退出。")
    options.add_argument("--target", default=".", metavar="目录", help="要读取 Context 的项目根目录。")
    options.add_argument("--mode", choices=["map", "task", "refs"], default="map", help="Context 输出模式。")
    options.add_argument("--format", choices=["markdown", "json"], default="markdown", help="输出格式。")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if args.mode != "refs" and (not target.exists() or not target.is_dir()):
        parser.error(f"--target 必须是已存在的目录：{target}")

    if args.mode == "map":
        report = build_map_context(target)
    elif args.mode == "task":
        report = build_task_context(target)
    else:
        report = build_refs_context()

    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
