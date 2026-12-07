# 分支与集成治理

本文件是多分支并行、feature freshness、open-main-PR gate、ownership 和 merged branch cleanup 的权威规则。实时分支/PR 状态现场查询；长期集成决策可写 [PROJECT_STATUS](PROJECT_STATUS.md) 未决问题或单独 integration queue，本文件不维护实时状态。

## 1. 分支角色

| 分支 | 角色 | 规则 |
|---|---|---|
| `<main>` | 受保护集成交汇点 | 不直接 push；只通过 PR 集成 |
| `feat/<short-kebab>` | 长期/阶段 feature 分支 | 必须登记 ownership；遵守 freshness 与 open-main-PR gate |
| `fix/<short-kebab>` | 短生命周期修复 | 不得修改 active feature ownership 路径；合并后及时删除 |
| `chore/<short-kebab>` | 短生命周期维护 | 不得修改 active feature ownership 路径；合并后及时删除 |

## 2. 集成队列

1. 同一时刻只允许一个 feature integration。
2. feature 分支开 integration PR 前必须同步最新 `<main>`。
3. 一个 feature 合入 `<main>` 且 main CI 通过后，其他活跃 feature 分支必须先同步新 `<main>`，再继续或发起自己的 integration。
4. 集成顺序和冲突风险若是长期人工决策，可记录在 PROJECT_STATUS 未决问题或单独 integration queue；实时分支/PR 状态现场查询。静态 ownership 规则登记在 `docs/branch-ownership.json`。
5. 已验收成果默认应尽快集成进 `<main>`；若暂不合入，必须在未决问题或 tracking issue 记录原因和解除条件。

## 3. open main PR 阻塞门禁

1. 对任何 `feat/**` 分支，只要代码托管平台存在其他尚未关闭、base 为 `<main>` 的 open PR，就不得继续新增 feature 工作。必须先处理该 PR：合并或关闭；若合并，还需等待 main CI 通过并把最新 `<main>` 同步进 feature 分支后才能继续。
2. 当前 feature 分支自己的 integration PR 不阻塞自己，因为更新该分支、修复 CI 和响应 review 都是在处理这个 integration。该 PR 仍会阻塞其他 feature 分支。
3. base 不是 `<main>` 的 PR 不触发该门禁；例如子代理向 feature 分支提交的局部实现 PR 不需要阻塞其他 feature 工作。
4. 该规则不按 PR 内容分类，也不要求判断 PR 是否“治理性”。任何 open main PR 都默认阻塞 feature 新工作；若 PR 已过时，应关闭而不是绕过。
5. 该门禁使用代码托管平台当前 open PR 状态作为输入，因此能覆盖“main 尚未前进但规则/需求 PR 已悬空”的场景；仅检查 Git 历史的 freshness 规则不能覆盖该场景。
6. `origin/<main>` 必须是活跃 feature 分支 HEAD 的 ancestor。main 前进后，feature 分支必须先同步，再 push、开 PR 或继续实现。

## 4. 文件 ownership 边界

- feature 分支可以继承 main 的文件，但不得独立修改未登记路径。
- 共享治理文件包括 AGENTS、DECISIONS、PROJECT_STATUS、CI/Git 治理、workflow 和仓库脚本；它们不归属长期 feature 分支。
- 新路径若不属于任何已登记 ownership，长期 feature 分支必须先更新 registry 再修改。
- 例外必须有原因和解除条件；集成完成后应清除临时例外。
- 释放 ownership 不等于删除分支；只表示其他分支可按流程接管该路径。

## 5. merged branch 清理

1. 短生命周期 `chore/**`、`fix/**`、docs/ci/release prep 分支在 PR 合并后必须及时删除；默认在确认 merge 成功后删除远端分支，并在本地同步 main 后删除本地分支。若必须等待 main CI，应在 main CI 通过后立即删除，不得长期堆积。
2. 已合并短分支不得复用来提交新工作；新工作必须创建新分支。
3. 长期 `feat/**` 分支在阶段成果最终集成后默认也应删除。只有用户明确要求保留时才可以暂存；暂存期间必须在 registry 标记为 `integrated` 或 `inactive`，不再拥有写入权。
4. 删除任何分支前必须确认其 tip 已合并进 `origin/<main>` 或没有独有提交；不得删除仍有未合并工作的分支。远端删除属于不可逆分支操作，必须获得用户明确确认。
5. branch cleanup 结果记录在当次 PR/tracking issue closeout；若保留已合并 feature 分支，必须记录保留原因。

## 6. 自动检查

`<填写检查命令，例如：>`

```bash
python scripts/check_branch_ownership.py
python scripts/check_main_pr_gate.py
```

检查失败时不得 push 或合并。该检查是 merge/push gate，不是对本地编辑能力的绝对限制。
