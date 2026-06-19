#!/usr/bin/env python3
"""审计目标项目的 Harness 结构并输出可执行改进项。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


REQUIRED_PATHS = [
    "AGENTS.md",
    "docs/architecture/index.md",
    "docs/architecture/core-beliefs.md",
    "docs/plans/active",
    "docs/plans/completed",
    "docs/plans/tech-debt-tracker.md",
    "docs/specs/index.md",
]

REQUIRED_AGENTS_SECTIONS = [
    "快速开始",
    "技术栈",
    "目录结构",
    "关键约定",
    "文档地图",
    "常见任务",
    "运行与验证",
    "Agent 工作规则",
]

# AI-Generated-Start: Codex 1781776021 audit-harness-codex-hook-health
CODEX_AI_AUDIT_COMMAND = "python3 .codex/hooks/ai_generated_audit.py"
CODEX_AI_AUDIT_REQUIRED_PATHS = [
    ".codex/hooks.json",
    ".codex/hooks/ai_generated_audit.py",
    ".codex/hooks/audit_ai_generated.py",
]
# AI-Generated-End


class ChineseArgumentParser(argparse.ArgumentParser):
    def format_usage(self) -> str:
        return super().format_usage().replace("usage:", "用法:", 1)

    def format_help(self) -> str:
        return super().format_help().replace("usage:", "用法:", 1)

    def error(self, message: str) -> None:
        self.print_usage()
        raise SystemExit(f"{self.prog}: 错误：{message}\n")


def count_lines(path: Path) -> int:
    if not path.exists() or not path.is_file():
        return 0
    return len(path.read_text(encoding="utf-8").splitlines())


def check_agents_sections(path: Path) -> dict:
    if not path.exists() or not path.is_file():
        return {"missing": REQUIRED_AGENTS_SECTIONS, "order": ""}

    text = path.read_text(encoding="utf-8")
    positions = {}
    for section in REQUIRED_AGENTS_SECTIONS:
        marker = f"## {section}"
        index = text.find(marker)
        if index >= 0:
            positions[section] = index

    missing = [section for section in REQUIRED_AGENTS_SECTIONS if section not in positions]
    present_positions = [positions[section] for section in REQUIRED_AGENTS_SECTIONS if section in positions]
    order = ""
    if present_positions != sorted(present_positions):
        order = "固定核心章节顺序不正确。"

    return {"missing": missing, "order": order}


# AI-Generated-Start: Codex 1781776021 audit-harness-codex-hook-health
def has_codex_stop_command(config: dict) -> bool:
    hooks = config.get("hooks")
    if not isinstance(hooks, dict):
        return False

    stop_entries = hooks.get("Stop")
    if not isinstance(stop_entries, list):
        return False

    for entry in stop_entries:
        if not isinstance(entry, dict):
            continue
        entry_hooks = entry.get("hooks")
        if not isinstance(entry_hooks, list):
            continue
        for hook in entry_hooks:
            if isinstance(hook, dict) and hook.get("command") == CODEX_AI_AUDIT_COMMAND:
                return True
    return False


def check_codex_ai_audit_hook(target: Path) -> dict:
    missing = [
        relative
        for relative in CODEX_AI_AUDIT_REQUIRED_PATHS
        if not (target / relative).is_file()
    ]
    config_error = ""
    command_present = False
    config_path = target / ".codex/hooks.json"

    if config_path.is_file():
        try:
            loaded = json.loads(config_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            config_error = ".codex/hooks.json JSON 解析失败。"
        else:
            if isinstance(loaded, dict):
                command_present = has_codex_stop_command(loaded)
            else:
                config_error = ".codex/hooks.json 顶层必须是对象。"

    return {
        "missing": missing,
        "command_present": command_present,
        "config_error": config_error,
        "ok": not missing and command_present and not config_error,
    }
# AI-Generated-End


def audit(target: Path) -> dict:
    missing = [relative for relative in REQUIRED_PATHS if not (target / relative).exists()]
    agents_lines = count_lines(target / "AGENTS.md")
    agents_section_issues = check_agents_sections(target / "AGENTS.md")
    # AI-Generated-Start: Codex 1781776021 audit-harness-codex-hook-health
    codex_ai_audit_hook = check_codex_ai_audit_hook(target)
    # AI-Generated-End
    warnings = []
    recommendations = []

    if agents_lines == 0:
        warnings.append("缺少 AGENTS.md。")
        recommendations.append("运行 init_harness.py 创建 Harness 入口文件。")
    elif agents_lines < 20:
        warnings.append("AGENTS.md 过短，可能不足以路由 Agent 工作。")
        recommendations.append("补充快速开始、架构概览、文档地图和常见任务。")
    elif agents_lines > 100:
        warnings.append("AGENTS.md 过长，不适合作为入口文件。")
        recommendations.append("将详细规则迁移到 docs/ 下的聚焦文档中。")

    if agents_section_issues["missing"] or agents_section_issues["order"]:
        warnings.append("AGENTS.md 固定核心章节缺失或顺序不正确。")
        recommendations.append("按固定顺序补齐：快速开始、技术栈、目录结构、关键约定、文档地图、常见任务、运行与验证、Agent 工作规则。")

    if missing:
        recommendations.append("补齐缺失的 Harness 文件和目录，不覆盖已有 docs。")

    # AI-Generated-Start: Codex 1781776021 audit-harness-codex-hook-health
    if not codex_ai_audit_hook["ok"]:
        warnings.append("缺少 Codex Stop AI 标签审计 hook，AI 代码标签不会自动审计。")
        recommendations.append("运行 init_harness.py --target . 安装或刷新 .codex Stop hook；最终回复前仍必须手动运行 audit_ai_generated.py。")
    # AI-Generated-End

    score = round(((len(REQUIRED_PATHS) - len(missing)) / len(REQUIRED_PATHS)) * 100)
    return {
        "target": str(target),
        "score": score,
        "agents_lines": agents_lines,
        "agents_section_issues": agents_section_issues,
        # AI-Generated-Start: Codex 1781776021 audit-harness-codex-hook-health
        "codex_ai_audit_hook": codex_ai_audit_hook,
        # AI-Generated-End
        "missing": missing,
        "warnings": warnings,
        "recommendations": recommendations,
    }


def render_markdown(report: dict) -> str:
    missing = "\n".join(f"- `{item}`" for item in report["missing"]) or "- 无"
    warnings = "\n".join(f"- {item}" for item in report["warnings"]) or "- 无"
    recommendations = "\n".join(f"- {item}" for item in report["recommendations"]) or "- 无"
    section_missing = "\n".join(f"- `{item}`" for item in report["agents_section_issues"]["missing"]) or "- 无"
    section_order = report["agents_section_issues"]["order"] or "无"
    # AI-Generated-Start: Codex 1781776021 audit-harness-codex-hook-health
    codex_hook_missing = "\n".join(f"- `{item}`" for item in report["codex_ai_audit_hook"]["missing"]) or "- 无"
    codex_hook_command = "是" if report["codex_ai_audit_hook"]["command_present"] else "否"
    codex_hook_error = report["codex_ai_audit_hook"]["config_error"] or "无"
    codex_hook_section = f"""## Codex Stop AI 标签审计 hook

- 状态：{"已安装" if report["codex_ai_audit_hook"]["ok"] else "未安装或配置异常"}
- Stop 命令存在：{codex_hook_command}
- 配置错误：{codex_hook_error}

### 缺失文件

{codex_hook_missing}
"""
    # AI-Generated-End
    # AI-Generated-Start: Codex 1781776021 audit-harness-codex-hook-health
    return (
        f"""# Harness 审计报告

- 目标：`{report["target"]}`
- 分数：{report["score"]}/100
- AGENTS.md 行数：{report["agents_lines"]}

## 缺失项

{missing}

## 警告

{warnings}

## AGENTS.md 固定章节问题

### 缺失章节

{section_missing}

### 顺序问题

- {section_order}

"""
        + codex_hook_section
        + f"""
## 建议

{recommendations}
"""
    )
    # AI-Generated-End


def main() -> int:
    parser = ChineseArgumentParser(
        description=__doc__,
        add_help=False,
        usage="%(prog)s [-h] [--target 目录] [--format {markdown,json}]",
    )
    options = parser.add_argument_group("选项")
    options.add_argument("-h", "--help", action="help", help="显示帮助信息并退出。")
    options.add_argument("--target", default=".", metavar="目录", help="要审计的项目根目录。")
    options.add_argument("--format", choices=["markdown", "json"], default="markdown", help="输出格式。")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists() or not target.is_dir():
        parser.error(f"--target 必须是已存在的目录：{target}")

    report = audit(target)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
