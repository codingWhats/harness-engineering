---
name: harness-engineering
version: 1.0.0
description: "Use when 为项目搭建或改进 AI Agent Harness、创建 AGENTS.md/docs 知识库、初始化即将开发的 PRD/active task、诊断 Agent 反复犯错、修复截图/设计稿无法识别导致的页面样式偏差、提升 Codex 等工具在代码库中的开发效率。"
---

# Harness Engineering

Harness = 为项目中工作的 AI Agent 提供的操作系统。
## 核心原则

**从简单开始，仅在必要时增加复杂度。** 每一个 Harness 组件都代表了对模型无法独立完成任务的一种假设。要对这些假设进行压力测试 — 随着模型能力的提升，这些假设会失效。为"删除"而构建。

## docs 知识库协议

把 `AGENTS.md` 视为**内容目录**，不是百科全书。`AGENTS.md` 只保留 50-100 行的高频入口信息，并指向 `docs/` 中的真实信息来源。

当项目没有 `docs/` 知识库时，必须初始化以下结构；如果已经存在，则按现有内容继续补充，不覆盖用户已有文档：

```text
AGENTS.md
docs/
├── architecture/                  # 架构设计 / 编码约束 / 技术规范 / 开发宪法
│   ├── index.md                   # 架构设计文档索引
│   ├── core-beliefs.md            # 核心说明
│   └── ...
├── plans/                         # 执行计划、完成记录、handoff 和技术债
│   ├── active/                    # 正在执行的计划
│   ├── completed/                 # 已完成计划和交接记录
│   └── tech-debt-tracker.md       # 技术债和暂缓问题
└── specs/                         # 产品需求、功能规格、用户可见行为
    ├── index.md                   # 产品需求索引
    └── ...
```

每次生成或修改代码后，必须在同一轮工作中补充对应 docs：架构、编码约束、技术规范写入 `docs/architecture/`；产品行为和用户可见功能写入 `docs/specs/`；执行计划、完成记录、handoff 和技术债写入 `docs/plans/`。

## 模板资源

创建 `AGENTS.md` 时，优先使用 `docs/templates/agents-template.md`；创建执行计划时，优先使用 `docs/templates/plan-template.md`；创建产品需求或功能规格时，优先使用 `docs/templates/spec-template.md`。复杂任务需要 Context manifest 时，使用 `docs/templates/implement.jsonl` 和 `docs/templates/check.jsonl` 作为起点。模板是输出资源，不需要默认加载到 Context，只有在生成对应文档时读取。

## 视觉需求协议

当 PRD、active task 或需求文档中包含截图、设计稿、Typora 本地图片、Figma/蓝湖/摹客链接，或用户强调“严格按照截图/设计稿/页面样式执行”时，**禁止直接开始生成页面代码**。必须先完成以下步骤：

1. **确认图片可读**：逐个解析 Markdown 图片路径或设计稿链接；本地图片用图像查看工具读取，远程设计稿按可用工具打开。若图片无法读取、路径失效、权限不足或只看到占位符，先向用户说明并要求补充可访问图片，不要凭文字猜 UI。
2. **输出版式分析**：在动代码前，用 5-10 条短句确认页面结构，包括：导航/顶部栏、内容区分块、查询区、Tab/列表、表格列、弹窗/抽屉、主要间距、颜色、字号、按钮形态、滚动行为。
3. **核对截图数量和范围**：明确列出已识别的图片数量和对应页面，不要忽略多出的图。
4. **写入 PRD/plan**：在 `prd.md` 或 `plan.md` 中记录“视觉版式基线”和每张图对应的页面/组件；把“先确认版式再实现”写进执行步骤。
5. **实现后截图验证**：前端实现完成后必须用浏览器在至少一个设计稿接近宽度下截图或 DOM 检查；若页面宽度不足会影响表格，优先使用表格内部横向滚动，不允许表头/表体错位。

如果用户指出“截图不能被正确识别”“样式差异大”“没按设计稿”，应把问题归类为 Harness 失败诊断中的 Context/Workflow 缺口，并优先补视觉需求协议或项目级 `AGENTS.md`，再继续改页面。

## 何时激活此 Skill

| 信号 | 行动 |
|--------|--------|
| 空项目/新项目 | → 进行完整的项目设置 (Section 1) |
| 现有项目需要改进 | → 评估并逐步改进 |
| Agent 反复犯错或忽略约定 | → 诊断 Harness 缺口，阅读 `references/08-failure-diagnosis.md` |
| “写一份即将开发的 PRD”或“初始化开发任务” | → 在 `docs/plans/active/<task>/` 创建 PRD、计划和 Context manifests |

## 激活后必须先执行

只要在某个项目中使用本 Skill，先运行初始化脚本，把 Harness 基础文件和本地 Git 提交规范 hooks 落到项目中：

```bash
python3 .agents/skills/harness-engineering/scripts/init_harness.py --target .
```

如果 Skill 安装在其他目录，使用实际安装路径下的 `scripts/init_harness.py`。该脚本是幂等的：已有 `AGENTS.md` / `docs/` 不会覆盖；已有同名 Git hook 会迁移为 `.local` 并继续串联执行；重复运行会更新本 Skill 管理的 hook。

说明：`skills add` 只负责安装 Skill 文件，目前没有可依赖的安装后生命周期；因此自动初始化发生在 Skill 被 Agent 激活使用时，而不是 `skills add` 命令结束时。只有目标项目中存在 `.codex/hooks.json`、`.codex/hooks/ai_generated_audit.py` 和 `.codex/hooks/audit_ai_generated.py` 时，Codex `Stop` AI 标签审计才会自动运行；否则必须视为未启用自动审计。

## 工作流

### 对于新项目

1. **评估 (Assess)** — 项目是什么？技术栈？团队规模？Agent 将如何被使用？
2. **设置 (Setup)** — 创建基础 Harness 文件；若 `docs/` 不存在，按 docs 知识库协议初始化；若存在，继续补充 → 阅读 `references/01-setup.md`
3. **Context** — 设计信息架构 → 阅读 `references/02-context-engineering.md`
4. **约束 (Constraints)** — 添加护栏和 Linters → 阅读 `references/03-constraints.md`
5. **Workflow** — 设计 Agent 执行路径、TDD gate、验证和 handoff → 阅读 `references/07-dev-workflow.md`
6. **评估 (Evaluate)** — 设置反馈循环 → 阅读 `references/05-eval-feedback.md`
7. 如果项目涉及多 Agent 或长任务 → 阅读 `references/04-multi-agent.md`, `references/06-long-running.md`

### 对于 Agent 失败诊断

1. 收集用户抱怨、失败命令、Review 评论和 Agent 已读取的 Context
2. 按 `references/08-failure-diagnosis.md` 判断缺口属于 Context、Constraints、Feedback、Workflow、Architecture、Scope 或 Harness 熵
3. 应用最小修复：优先测试、lint、脚本校验等可执行约束；判断型知识再写入 docs
4. 同步更新 `docs/architecture/`、`docs/specs/` 或 `docs/plans/`，并运行 `scripts/verify_skill.py`

### 对于代码生成或代码变更

1. 先确认 `docs/` 知识库和 Codex `Stop` AI 标签审计 hook 是否存在；不存在则按协议初始化，并运行 `scripts/audit_harness.py --target .` 确认不再提示缺少 Codex Stop hook
2. 按 `references/07-dev-workflow.md` 执行：探索 → 需求/设计 → TDD/实现 → 验证 → docs 回写 → Review/Handoff
3. 根据实际变更补充 docs，不把细节塞回 `AGENTS.md`
4. 最终回复前必须手动运行 `scripts/audit_ai_generated.py --target .`；自动 Stop hook 是兜底，不替代本轮显式验证
5. 在最终回复中说明已更新哪些 docs 文件和执行过的验证命令

## 脚本工具

可重复、确定性的 Harness 操作优先使用 `scripts/`，不要每次让 Agent 重新生成：

| 脚本 | 用途 |
|---|---|
| `scripts/init_harness.py --target <project>` | 幂等初始化 `AGENTS.md`、`docs/` 知识库、本地 Git 提交规范 hooks，并安装 Codex `Stop` AI 标签审计 hook |
| `scripts/init_harness.py --target <project> --active-task "<任务名>"` | 按自然语言任务名初始化 `docs/plans/active/<task>/` |
| `scripts/init_harness.py --target <project> --codex-context-hook` | 追加安装 Codex `UserPromptSubmit` Context 使用率 hook，超过 80% 时警告；`Stop` AI 标签审计 hook 默认安装 |
| `scripts/audit_harness.py --target <project>` | 审计项目 Harness 完整度和 Codex Stop AI 标签审计 hook 健康状态，输出 Markdown 或 JSON |
| `scripts/audit_ai_generated.py --target <project>` | 审计 staged + unstaged diff 中的 AI-Generated 标签闭合、时间戳和缺失风险 |
| `scripts/get_context.py --target <project> --mode <map\|task\|refs>` | 输出 Agent 应读取的 Context 路由信息，避免临场猜测 |
| `scripts/verify_skill.py --skill-dir <skill>` | 校验本 Skill 的 frontmatter 版本、reference 链接、Markdown fence 和 AGENTS 索引 |

## Harness 层级 (快速参考)

| 层级 | 内容 | 参考文档 |
|-------|------|-----------|
| **项目设置 (Setup)** | AGENTS.md, docs/, 目录规范、模板 | `01-setup.md` |
| **Context 工程 (Context Engineering)** | Agent 看到的信息、渐进式展示、工作状态 | `02-context-engineering.md` |
| **约束与护栏 (Constraints & Guardrails)** | Linters、类型系统、架构强制执行、安全自主权 | `03-constraints.md` |
| **多 Agent 架构 (Multi-Agent Architecture)** | Agent 分离、协作协议、委派模式 | `04-multi-agent.md` |
| **Eval 与反馈 (Eval & Feedback)** | 测试、评分、GC Agent、可观测性 | `05-eval-feedback.md` |
| **长运行任务 (Long-Running Tasks)** | 进度跟踪、Context 重置、交付产物 | `06-long-running.md` |
| **开发工作流 (Dev Workflow)** | 需求澄清、TDD、最小实现、验证、Review/Handoff | `07-dev-workflow.md` |
| **失败诊断 (Failure Diagnosis)** | Agent 反复失败、约定漂移、过早完成、Harness 熵治理 | `08-failure-diagnosis.md` |
