# 项目名称

本文件是本项目的 Agent 入口地图。详细架构、规格、计划和技术债放在 `docs/`，不要把本文件扩写成百科全书。

## 快速开始

```bash
<补充 1-3 条常用命令>
```

## 技术栈

| 类别 | 技术 |
|---|---|
| Runtime | <补充> |
| Framework | <补充> |
| Language | <补充> |
| Package Manager | <补充> |
| Test | <补充> |
| Lint / Format | <补充> |
| Deploy | <补充或删除> |

## 目录结构

```text
<补充关键目录树及单行描述>
```

## 关键约定

- 技术名词保留英文。
- 代码块保持原样。
- 代码变更后同步更新 docs。
- AI 生成或大段重写的代码必须添加成对闭合的 `AI-Generated` 注释标签；自动生成文件不得手动添加标签。
- 架构、模块边界、技术规范写入 `docs/architecture/`。
- 用户可见行为和业务规则写入 `docs/specs/`。
- 执行计划、完成记录、handoff 和技术债写入 `docs/plans/`。

## 文档地图

| 主题 | 入口 |
|---|---|
| 架构、模块边界、编码约束、技术规范 | `docs/architecture/index.md` |
| 产品需求、功能规格、用户可见行为 | `docs/specs/index.md` |
| 执行计划、完成记录、handoff、技术债 | `docs/plans/tech-debt-tracker.md` |

## 常见任务

| 任务 | 优先查看 / 执行 |
|---|---|
| 修改架构或模块边界 | `docs/architecture/` |
| 修改用户可见行为 | `docs/specs/` |
| 记录计划、完成情况或后续问题 | `docs/plans/` |
| 审计 Harness / Codex Stop hook | `python3 .agents/skills/harness-engineering/scripts/audit_harness.py --target .` |
| 审计 AI 标签 | `python3 .agents/skills/harness-engineering/scripts/audit_ai_generated.py --target .` |

## 运行与验证

```bash
<补充 lint / test / build 命令>
```

## Agent 工作规则

- 默认做最小必要改动，优先延续现有项目模式。
- 修改代码前先阅读相关源码、测试和 docs。
- 新建文件或连续生成的代码块，用 `AI-Generated-Start: <tool> <unix_timestamp_seconds> <task>` 和 `AI-Generated-End` 成对注释包住；不支持注释的格式不强行插入。
- 自动生成文件即使支持注释也不要手动添加 `AI-Generated` 标签，例如 `typed-router.d.ts`、`auto-imports.d.ts`、`components.d.ts`、`*.generated.*`、`*.gen.*`、`generated/` 和 `__generated__/` 下的文件；若审计误报，优先修正忽略规则或在 handoff 中说明，不要编辑生成产物补标签。
- 自动审计依赖项目内 `.codex/hooks.json` 和 `.codex/hooks/ai_generated_audit.py`；若 `audit_harness.py --target .` 提示缺少 Codex Stop AI 标签审计 hook，先重新运行 `init_harness.py --target .`。
- 完成实现后必须运行 `python3 .agents/skills/harness-engineering/scripts/audit_ai_generated.py --target .` 并人工复核本轮 `git diff`，确认 AI 生成或大段重写的代码已补齐成对 `AI-Generated` 标签；非生成文件缺失标签时不得提交或声称完成。
- 不覆盖用户已有文档；已有 `docs/` 时在最接近的目录中补充。
- 发现 `AGENTS.md`、`docs/` 与源码冲突时，以源码和测试为准，并在同一轮工作中回写修正。
- 项目特有扩展章节可以追加在本节之后，但不得改名或重排以上固定核心章节。
