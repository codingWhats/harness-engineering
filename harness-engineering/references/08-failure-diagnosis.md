# 08 - Failure Diagnosis（失败诊断）

当 Agent 反复犯错、忽略约定、过早宣告完成或输出质量不稳定时，先诊断 Harness 缺口，不要直接归因于模型能力。

本模块用于失败后的根因定位；正常代码开发流程仍按 `07-dev-workflow.md` 执行，质量度量和反馈系统按 `05-eval-feedback.md` 设计。

## 症状 → Harness 缺口

| 症状 | 常见缺口 | 最小修复 |
|---|---|---|
| 反复犯同一种错误 | 缺少可执行 Constraint | 添加测试、lint、类型约束或脚本校验 |
| 不遵守项目约定 | 约定未记录或不可发现 | 写入 `docs/architecture/`，并在 `AGENTS.md` 路由 |
| 破坏既有功能 | 缺少回归测试 | 先补失败测试，再修复实现 |
| 偏离任务范围 | 需求、非目标、验收标准不清楚 | 写 `docs/plans/active/<task>/plan.md` |
| 代码模式不一致 | 存在竞争模式且缺少选择规则 | 在架构文档记录何时使用哪种模式 |
| 忘记跨 session 决策 | 决策未持久化 | 写入 docs、handoff 或 completed plan |
| 过早宣告完成 | 缺少验证 gate | 在 workflow 或计划中列出必须运行的验证命令 |
| 输出质量不稳定 | 缺少 Eval 或评分标准 | 建立小型 Eval、rubric 或人工 Review 清单 |
| Agent 成本高但收益低 | Harness 过度工程化 | 删除不产生可测收益的文档、规则或流程 |

## 诊断流程

### 1. 收集证据

先收集可复现事实：

- 用户抱怨的具体行为
- Agent 读过或遗漏的文件
- 修改过的源码、测试和 docs
- 失败的命令、日志、截图或 Review 评论
- 是否已有 `AGENTS.md`、`docs/`、测试、lint 和验证脚本

如果证据不足，先补充观察，不急着增加 Harness 规则。

### 2. 定位层级

把问题映射到一个主要层级：

1. **Context**：Agent 没拿到正确资料，或资料太难发现
2. **Constraints**：没有测试、lint、类型或脚本阻止错误
3. **Feedback**：Agent 不知道自己失败了
4. **Workflow**：缺少探索、TDD、验证、docs 回写或 handoff gate
5. **Architecture**：任务复杂度超过单 Agent 或单阶段流程
6. **Scope**：任务过大、目标模糊或非目标缺失
7. **Entropy**：Harness 本身过重、重复或已经过期

一次优先修一个主要层级，避免同时堆叠多个大改动。

### 3. 应用最小修复

| 根因 | 首选修复位置 |
|---|---|
| 缺少 Context | `docs/architecture/`、`docs/specs/` 或局部设计说明 |
| 缺少 Constraint | 测试、lint、类型检查、`scripts/verify_skill.py` |
| 缺少 Feedback | 验证命令、Eval、rubric、Review 清单 |
| 缺少 Workflow | `references/07-dev-workflow.md` 或任务计划模板 |
| 缺少 Architecture 分工 | `references/04-multi-agent.md` 或 handoff 协议 |
| Scope 不清楚 | `docs/plans/active/<task>/plan.md` |
| Harness 过重 | 删除或合并低价值规则，并记录原因 |

最小修复必须可验证：要么有命令能失败/通过，要么有明确的 Review 清单能判断。

### 4. 验证与回写

完成修复后：

1. 重新检查原始失败场景
2. 运行最小但充分的验证命令
3. 更新对应 docs：架构规则写 `docs/architecture/`，用户可见行为写 `docs/specs/`，执行记录写 `docs/plans/`
4. 如果发现长期缺口，写入 `docs/plans/tech-debt-tracker.md`

## 每个重复错误建立一条规则

当同类错误出现第二次时，必须问：

- 能否用测试、lint、类型或脚本永久阻止？
- 如果不能，能否用 docs 或示例让 Agent 更容易发现正确模式？
- 如果仍不能，是否需要拆分任务、增加 Review 或引入 Evaluator Agent？

优先把规则做成可执行约束；只有判断型知识才写入文档。

## 何时简化 Harness

以下信号说明应减少而不是增加规则：

- Agent 花在遵守流程上的时间超过实际实现
- 多个文档重复描述同一规则
- 某条规则长期从未触发
- 新模型已经稳定处理过去需要约束的问题
- 验证成本上升，但输出质量没有可测提升

简化方式：

1. 暂停一个可疑组件
2. 用真实任务或 Eval 对比质量是否下降
3. 无明显下降则删除；有下降则保留并记录原因

Harness 应随模型能力和项目形态更新。过期规则也是失败来源。
