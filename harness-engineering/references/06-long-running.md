# 06 - Long-Running Tasks （长任务）

Agent 处理跨越数小时、多个会话或超出 Context 窗口的任务时的模式。

## 两个核心问题

1. **Context 退化**：随着 Context 填满，Agent 失去连贯性，并可能"急于完成"
2. **状态丢失**：在会话之间，任何未保存在磁盘上的内容都会被遗忘

## Initializer + Worker 模式

将长任务分解为设置和执行：

### Initializer Agent
在开始时运行一次。创建：
- `init.sh` —— 根据实现项目环境设置脚本
- `docs/plans/active/<task>/progress.md` —— 跟踪已完成内容和下一步计划
- `docs/plans/active/<task>/features.json` —— 带有状态的结构化功能列表；如果是长期产品范围，则放入 `docs/specs/features.json`

**Bootstrap Contract**：当新 Agent 能够满足以下条件时，Initializer 才算完成：
1. **能启动** —— 一条命令即可运行环境（`init.sh`）
2. **能测试** —— 测试套件在基准线上通过
3. **能看到进度** —— 进度文件显示了已完成和待完成的内容
4. **能接手** —— 下一步足够明确，可以立即开始工作

### Worker Agent
迭代运行。在每个周期中：
1. 读取进度文件
2. 选择下一个未完成的功能
3. 实现它
4. 运行测试
5. 更新进度文件
6. 重复或执行 Handoff

## 进度跟踪

### 基于文件的进度（关键）
```markdown
# docs/plans/active/dashboard/progress.md
更新时间：2026-05-11T14:30:00Z

## 已完成功能
- [x] 用户身份验证

## 进行中
- [ ] Dashboard UI —— 布局已完成，图表待处理

## 剩余工作
- [ ] 设置页面
- [ ] 导出功能

## 已知问题
- Auth Token 刷新在会话过期时存在边界情况
- Dashboard 图表库版本冲突（目前固定在 2.x）

## 已做决策
- 已完成首页页面搭建任务（见 docs/architecture/001-homePage-build-20260513.md）
```

**在每次 生成 后更新。** 这是跨会话的记忆。

### 结构化功能跟踪
```json
{
  "features": [
    {
      "id": 1,
      "name": "User Auth",
      "status": "complete",
      "sprint": 1,
      "commits": ["abc123"],
      "tests": "passing",
      "notes": "JWT + refresh tokens"
    }
  ],
  "current_sprint": 3,
  "total_sprints": 8
}
```

## Context Reset vs Compaction

### Context Reset（完全替换）
- 终止当前 Agent，启动全新的 Agent
- 传递包含完整状态的 Handoff Artifact
- 优点：Context 干净，没有"焦虑感"，推理新鲜
- 缺点：延迟较高，必须在 Artifact 中对所有状态进行编码

### Compaction（就地总结）
- 总结早期的对话，在同一个会话中继续
- 优点：保持连续性，延迟较低
- 缺点：可能无法完全重置"Context 焦虑"，存在残留的混乱

### 决策指南
- 模型在长 Context 下表现下降 → Context Reset
- 模型能很好地处理长 Context → Compaction 即可
- 任务需要新鲜视角 → Context Reset
- 任务受益于连续性 → Compaction

## Handoff Artifacts

当一个 Agent 将工作交给另一个 Agent 时：

```markdown
# docs/plans/active/dashboard/handoff.md

## 已完成工作
<带有 Commit 引用的已完成项目列表>

## 当前状态
<代码库现在的样子，运行中的服务，环境状态>

## 下一步工作
<剩余任务的有序列表>

## 关键 Context
<下一个 Agent 必须知道的决策、约束、注意事项>

## 已修改文件
<已更改的文件列表以及每个文件的具体更改内容>
```

**Handoff 必须包含足够的状态，以便新 Agent 能够在不阅读完整对话历史的情况下继续工作。**

任务完成后，将最终 Handoff 或完成总结写入 `docs/plans/completed/`，并将未解决问题同步到 `docs/plans/tech-debt-tracker.md`。

## Git 作为检查点系统

Git checkpoint 应服务于可恢复性，而不是替代 docs 状态：

- 大任务按可验证里程碑提交或记录 diff
- commit message 应说明完成行为、验证命令和剩余问题
- 禁止用 commit 掩盖未更新的 progress/handoff

## 增量验证

不要等到最后才测试。在每个功能完成后：

```bash
# 边做边验证 根据项目实际命令
npm run typecheck      # 类型是否仍然正确？
npm run test           # 测试是否仍然通过？
npm run dev            # 应用是否仍然可以运行？
```

及早发现错误可以防止难以调试的复合故障。

## 反模式 (Anti-Patterns)

- **过早宣告完成**：Agent 在未完成时宣告"Done"。对策：显式的功能清单 + 验证步骤。
- **范围漂移 (Scope drift)**：Agent 添加了未要求的特性。对策：结构化功能列表，Agent 对照检查。
- **WIP > 1**：Agent 同时处理多个功能，结果一个都没完全完成。对策：强制 **WIP=1** —— 完成并验证一个功能后再开始下一个。过度扩展和未完成是共生问题。
- **未记录的状态**：Agent 进行了更改但未记录。对策：强制性的进度更新。
- **大爆炸式测试 (Big bang testing)**：仅在最后进行测试。对策：在每个功能后进行测试。

## 会话退出清单 (Session Exit Checklist)

在结束会话前，验证以下六个维度是否干净：

1. **构建**：项目能编译 / 通过类型检查
2. **测试**：所有测试通过（没有新增的失败）
3. **进度**：进度文件已更新为当前状态
4. **docs**：`docs/` 已按实际代码变更更新
5. **产物**：没有未提交的变更，没有遗留的临时文件
6. **启动**：新 Agent 仅凭磁盘上的产物即可恢复工作（Bootstrap Contract 成立）

**会话退出是完成的必要条件，不是礼节。** 不干净的退出会将调试成本转嫁给下一个会话。
