# 01 - Setup（初始化）

如何设置项目的基础 Harness 文件，以便 Agent 能够高效工作。

## AGENTS.md (入口点)

AGENTS.md 是一个**目录**，而不是百科全书。它告诉 Agent 在哪里可以找到所需内容，而不是包含它需要知道的所有信息。

### 固定核心结构

`AGENTS.md` 必须包含以下核心章节，标题和顺序不得随意改名或重排。项目特有内容可以追加在核心章节之后，或作为核心章节内的简短小节；详细说明必须下沉到 `docs/`。

```markdown
# 项目名称

## 快速开始
<1-3 条运行命令>

## 技术栈
<Runtime / Framework / Language / Package Manager / Test / Lint / Deploy 等>

## 目录结构
<关键目录树及单行描述>

## 关键约定
<Agent 必须遵守的 5-10 条规则 —— 仅包含最重要的规则>

## 文档地图
<按主题指向 docs/ 文件的指针>

## 常见任务
<任务 → 相关文件/命令的映射>

## 运行与验证
<lint / test / build / audit 命令>

## Agent 工作规则
<Agent 修改代码、阅读 Context、docs 回写和冲突处理规则>
```

### 可选扩展章节

以下章节可以按项目需要追加，但不能替代固定核心章节：

- `## 当前重点`
- `## 本地访问`
- `## 环境变量`
- `## 接口注意事项`
- `## 发布流程`
- `## 最终响应格式`

### 反模式 (Anti-patterns)
- 将整个代码库的知识全部堆砌在 AGENTS.md 中（太长，Agent 会跳读）
- 完全没有 AGENTS.md（Agent 只能靠猜）
- AGENTS.md 内容陈旧且与现实冲突（比没有文件更糟糕）

## docs/ 目录 (记录系统)

`docs/` 目录是存放详细知识的地方。AGENTS.md 指向这里。

### 初始化规则

- 如果 `docs/` 不存在，必须初始化完整知识库结构
- 如果 `docs/` 已存在，保留现有文档并在最接近的目录中继续补充
- 不把 `AGENTS.md` 扩写成百科全书；它只作为路由地图
- 每次生成或修改代码后，都要把对应变化写回 docs

### 固定结构

```
AGENTS.md
docs/
├── architecture/                  # 架构设计 / 编码约束 / 技术规范 / 开发宪法
│   ├── index.md                   # 架构设计文档索引
│   ├── core-beliefs.md            # 核心说明
│   ├── agent-permissions.md       # 权限说明
    └── ...                        # 根据项目生成的其他说明
├── plans/                         # 执行计划、完成记录、handoff 和技术债
│   ├── active/                    # 正在执行的计划
│   ├── completed/                 # 已完成计划和交接记录
│   └── tech-debt-tracker.md       # 技术债和暂缓问题
└── specs/                         # 产品需求、功能规格、用户可见行为
    ├── index.md                   # 产品需求索引
    └── ...
```

### 目录职责

| 路径 | 职责 |
|---|---|
| `docs/architecture/` | 架构设计、编码约束、技术规范、开发宪法 |
| `docs/plans/active/` | 正在执行的计划 |
| `docs/plans/completed/` | 已完成计划和交接记录 |
| `docs/plans/tech-debt-tracker.md` | 已知技术债、暂缓问题、后续修复 |
| `docs/specs/` | 产品需求、功能规格、用户可见行为 |

### 代码变更后的 docs 回写

| 代码变化 | 更新位置 |
|---|---|
| 架构、模块边界、依赖关系、技术规范、开发宪法变化 | `docs/architecture/` |
| 用户可见功能或业务规则变化 | `docs/specs/` |
| 执行计划、遗留问题、后续任务变化 | `docs/plans/` |

### 模板使用

在创建计划或需求文档时，严格按照 `docs/templates/`目录下模板生成。

| 文档类型 | 模板 |
|---|---|
| AGENTS 入口地图 | `docs/templates/agents-template.md` |
| 执行计划、handoff、完成记录 | `docs/templates/plan-template.md` |
| 产品需求、功能规格、用户可见行为 | `docs/templates/spec-template.md` |
| 实现前 Context manifest | `docs/templates/implement.jsonl` |
| 完成前验证 Context manifest | `docs/templates/check.jsonl` |

当用户用自然语言提出“写一份即将开发的 PRD”“初始化一个开发任务”“准备某功能开发计划”时，不要只创建散落的需求文档。优先使用：

```bash
python3 skills/harness-engineering/scripts/init_harness.py --target <project> --active-task "<任务名>"
```

该命令会在 `docs/plans/active/<task>/` 下创建 `prd.md`、`plan.md`、`implement.jsonl` 和 `check.jsonl`。

### 本地 Git Hooks

`init_harness.py --target <project>` 在目标项目是 Git 仓库时，会默认安装或串联 `.git/hooks/pre-commit` 和 `.git/hooks/commit-msg`：

- `pre-commit`：确认本地提交规范 hook 套件已安装，缺失 `commit-msg` 时阻断提交并提示重装
- `commit-msg`：在提交创建前校验远端 pre-receive 的提交信息规范，避免 push 后才被远端阻断

已存在的同名 hook 会迁移为 `pre-commit.local` 或 `commit-msg.local`，新 hook 会先调用 `.local`，再执行 Harness 校验；如果 `.local` 已存在，为避免误覆盖会跳过串联并提示。

### Codex 生成结束 Hooks

`init_harness.py --target <project>` 会默认创建 `.codex/hooks.json`、`.codex/hooks/ai_generated_audit.py` 和 `.codex/hooks/audit_ai_generated.py`，并合并 Codex `Stop` hook。该 hook 在 AI 生成结束时强制审计本轮 diff 的 `AI-Generated` 标签，失败时返回阻断决策；它不依赖 Git commit，也不放入 `pre-commit`。如果目标项目缺少这些 `.codex` 文件，自动审计不会运行；用 `audit_harness.py --target <project>` 可以检查是否缺少 Codex Stop AI 标签审计 hook。

## 源码树中的设计笔记 (Design Notes)

在 Agent 会遇到的地方嵌入 Context —— 就在源码树本身，不要侵入已有代码。

```
src/
├── components/
│   ├── DESIGN_NOTES.md    # 为什么组件要这样构建
│   └── Button/
├── api/
│   ├── DESIGN_NOTES.md    # API 设计原则
│   └── routes/
```

这些文件在不同会话 (session) 间持久存在。它们是跨会话的记忆，防止 Agent 重新做决策或违背过去的决定。


## 质量评分 (可选)

对于较大的 docs/，添加质量元数据：

```markdown
---
quality: 0.8
last_verified: 2026-05-11
owner: @username
---
```

这有助于 Agent（以及人类）了解哪些文档值得信任，哪些需要更新。
