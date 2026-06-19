# skills 仓库


## 01 harness-engineering

用于搭建和优化 **Harness 工程**，让 AI Agent 在你的代码库上高效工作。

当前版本：`0.1.0`

> **Harness = AI Agent 的操作系统。**

### 安装

```bash
npx skills add "https://github.com/codingWhats/harness-engineering.git" --all
```

`skills add` 只安装 Skill 文件，不执行安装后脚本。Agent 首次使用 `harness-engineering` 时，应先运行该 Skill 的 `scripts/init_harness.py --target .`；该步骤会幂等初始化 Harness，并安装或串联本地 Git 提交规范 hooks。

### 功能介绍

这个 Skill 教你的 AI Agent 如何为任何项目构建和维护 Harness 层，包括固定核心结构的 `AGENTS.md`、`docs/`、lint 规则、约束条件和评估系统，这些决定了 Agent 产出质量的好坏。

**核心原则：** 从简单开始，按需增加复杂度。每个 Harness 组件都编码了一个关于模型无法独立完成的假设。

#### docs 知识库约定

该 Skill 会把 `AGENTS.md` 当作内容目录，而不是百科全书。`AGENTS.md` 必须包含固定核心章节：`快速开始`、`技术栈`、`目录结构`、`关键约定`、`文档地图`、`常见任务`、`运行与验证`、`Agent 工作规则`；项目特有章节可以追加，但不能替代核心章节。新项目会初始化结构化 `docs/` 知识库，包括 `docs/architecture/`、`docs/plans/` 和 `docs/specs/`；已有 `docs/` 的项目会继续补充，不覆盖现有资料。每次生成或修改代码后，Agent 都应同步更新对应 docs。

#### 触发场景

| 提示词 | Skill |
|---|---|
| "为这个项目搭建Harness" | 完整的项目 Harness 搭建 |
| "创建一个 AGENTS.md" | 生成入口文件 + docs 目录结构 |
| "Agent 总是忽略约定" | 诊断 Harness 缺陷，而非模型问题 |
| "为什么它总是把 X 做错？" | 定位 Harness 层的根因 |
| "让 Agent 在这个代码库上工作得更好" | 评估并渐进式改进 Harness |
| "写一份即将开发的 PRD" | 初始化 active task 的 PRD、计划和 Context manifests |

### 涵盖内容

该 Skill 包含 8 个参考模块，Agent 会按需查阅：

| 模块 | 涵盖内容 |
|---|---|
| **项目搭建** | `AGENTS.md` 结构、`docs/` 目录、模板、初始化脚本 |
| **Context 工程** | Agent 看到什么、渐进式信息披露、工作状态管理 |
| **约束与护栏** | Linter、类型系统、架构强制、安全自治 |
| **多 Agent 架构** | Agent 分离、协调协议、委派模式 |
| **评估与反馈** | 测试 Agent 输出、评分、可观测性、反馈循环 |
| **长时间运行任务** | 进度追踪、Context Reset、交接产物 |
| **开发工作流** | 需求澄清、TDD、最小实现、验证、Review/Handoff |
| **失败诊断** | Agent 反复失败、约定漂移、过早完成、Harness 熵治理 |

### 脚本工具

```bash
python3 skills/harness-engineering/scripts/init_harness.py --target <project>
python3 skills/harness-engineering/scripts/init_harness.py --target <project> --active-task "开发 登录页 V2"
python3 skills/harness-engineering/scripts/init_harness.py --target <project> --codex-context-hook
python3 skills/harness-engineering/scripts/audit_harness.py --target <project>
python3 skills/harness-engineering/scripts/audit_ai_generated.py --target <project>
python3 skills/harness-engineering/scripts/get_context.py --target <project> --mode map
python3 skills/harness-engineering/scripts/verify_skill.py --skill-dir skills/harness-engineering
```

这些脚本用于确定性初始化、审计、Context 路由和校验 Skill 包，默认不覆盖目标项目已有文档。`init_harness.py --target <project>` 会安装 Codex `Stop` hook，在 AI 生成结束时强制运行 AI-Generated 标签审计；自动审计只有目标项目实际存在 `.codex/hooks.json`、`.codex/hooks/ai_generated_audit.py` 和 `.codex/hooks/audit_ai_generated.py` 时才会运行。目标项目是 Git 仓库时也会安装或串联 `.git/hooks/pre-commit` 和 `.git/hooks/commit-msg`，只用于提前执行远端 pre-receive 的提交信息规范，避免 push 后才被阻断；已有同名 hook 会迁移为 `.local` 并由新 hook 继续调用。`init_harness.py --active-task` 可按自然语言任务名创建 `docs/plans/active/<task>/`。`init_harness.py --codex-context-hook` 会额外创建 `.codex/hooks/context_usage.py` 并合并 `UserPromptSubmit` hook，用于在 Prompt 前显示 Context 使用率并在超过 80% 时警告。`audit_harness.py` 会检查 `AGENTS.md` 固定核心章节、缺失文件和 Codex Stop AI 标签审计 hook 健康状态；`audit_ai_generated.py` 会审计 staged + unstaged diff 中 AI-Generated 标签闭合、时间戳和缺失风险；`get_context.py` 会按 `map`、`task`、`refs` 模式输出 Agent 下一步应读取的文件。

复杂任务可从 `docs/templates/implement.jsonl` 和 `docs/templates/check.jsonl` 复制 Context manifest 到 `docs/plans/active/<task>/`，分别约束实现前读取内容和完成前验证内容。
