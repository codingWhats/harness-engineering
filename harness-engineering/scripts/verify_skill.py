#!/usr/bin/env python3
"""校验 harness-engineering Skill 包结构、版本和 Markdown 完整性。"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


REFERENCE_RE = re.compile(r"`(references/[^`]+?\.md)`")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")


class ChineseArgumentParser(argparse.ArgumentParser):
    def format_usage(self) -> str:
        return super().format_usage().replace("usage:", "用法:", 1)

    def format_help(self) -> str:
        return super().format_help().replace("usage:", "用法:", 1)

    def error(self, message: str) -> None:
        self.print_usage()
        raise SystemExit(f"{self.prog}: 错误：{message}\n")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def check_frontmatter(skill_md: Path) -> list[str]:
    text = read_text(skill_md)
    if not text.startswith("---\n"):
        return ["SKILL.md 缺少 YAML frontmatter。"]
    try:
        _, frontmatter, _ = text.split("---", 2)
    except ValueError:
        return ["SKILL.md frontmatter 未闭合。"]
    errors = []
    if not re.search(r"^name:\s*\S+", frontmatter, re.MULTILINE):
        errors.append("SKILL.md frontmatter 缺少 name。")
    if not re.search(r"^description:\s*.+", frontmatter, re.MULTILINE):
        errors.append("SKILL.md frontmatter 缺少 description。")
    version_match = re.search(r"^version:\s*(\S+)", frontmatter, re.MULTILINE)
    if not version_match:
        errors.append("SKILL.md frontmatter 缺少 version。")
    elif not SEMVER_RE.match(version_match.group(1).strip("\"'")):
        errors.append("SKILL.md frontmatter version 必须使用语义化版本，例如 0.1.0。")
    return errors


def check_markdown_fences(path: Path) -> list[str]:
    fence_count = 0
    for line in read_text(path).splitlines():
        if line.lstrip().startswith("```"):
            fence_count += 1
    if fence_count % 2:
        return [f"Markdown 代码块未闭合：{path}。"]
    return []


def check_reference_links(skill_dir: Path) -> list[str]:
    skill_md = skill_dir / "SKILL.md"
    errors = []
    for match in REFERENCE_RE.findall(read_text(skill_md)):
        if not (skill_dir / match).exists():
            errors.append(f"缺少引用文件：{match}")
    return errors


def check_agents_index(repo_root: Path, skill_dir: Path) -> list[str]:
    agents = repo_root / "AGENTS.md"
    if not agents.exists():
        return []
    agents_text = read_text(agents)
    errors = []
    for reference in sorted((skill_dir / "references").glob("*.md")):
        relative = reference.relative_to(repo_root).as_posix()
        short = reference.relative_to(skill_dir).as_posix()
        if relative not in agents_text and short not in agents_text:
            errors.append(f"AGENTS.md 未登记 reference 模块：{short}")
    return errors


def verify(skill_dir: Path) -> list[str]:
    errors = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"目录中缺少 SKILL.md：{skill_dir}。"]

    errors.extend(check_frontmatter(skill_md))
    for markdown in [skill_md, *sorted((skill_dir / "references").glob("*.md"))]:
        errors.extend(check_markdown_fences(markdown))
    errors.extend(check_reference_links(skill_dir))
    errors.extend(check_agents_index(skill_dir.parents[1], skill_dir))
    return errors


def main() -> int:
    parser = ChineseArgumentParser(
        description=__doc__,
        add_help=False,
        usage="%(prog)s [-h] [--skill-dir 目录]",
    )
    options = parser.add_argument_group("选项")
    options.add_argument("-h", "--help", action="help", help="显示帮助信息并退出。")
    options.add_argument("--skill-dir", default=Path(__file__).resolve().parents[1], metavar="目录", help="要校验的 Skill 目录。")
    args = parser.parse_args()

    skill_dir = Path(args.skill_dir).resolve()
    errors = verify(skill_dir)
    if errors:
        print("Skill 校验失败：")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Skill 校验通过。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
