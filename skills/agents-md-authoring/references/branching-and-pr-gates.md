# 多分支并行、feature freshness 与 open-main-PR 门禁

本文沉淀多 worktree/多分支并行开发时最容易被击穿的一组规则。核心结论：

> 仅检查 Git 历史不足以防止 feature 分支在错误基线上继续开发；还必须把“当前是否存在目标是 main 的未合并 PR”纳入门禁。

## 1. 为什么需要这组规则

典型失败顺序：

1. 用户或 agent 开了一个目标是 `main` 的 PR。
2. 这个 PR 还没合并，`main` 尚未前进。
3. 另一个 feature 分支继续开发。
4. 该 PR 合并后改变治理规则、需求基线或共享文件。
5. feature 分支已经在旧规则/旧基线上写了大量代码，只能返工或强行冲突解决。

只靠 `origin/main` freshness 无法发现第 2-3 步，因为此时 `main` 还没有变化。必须查询代码托管平台当前的 open PR 状态。

## 2. 核心不变量

### 2.1 main 是唯一集成交汇点

- feature 分支不直接互相 merge。
- 已验收成果应尽快集成进 `main`。
- 一个 feature 合入 `main` 且 main CI 通过后，其他活跃 feature 分支必须先同步新 `main`，再继续自己的实现或 integration。

### 2.2 feature freshness

对活跃 `feat/**` 分支：

```text
origin/main 必须是当前 feature HEAD 的 ancestor
```

如果不是，说明 main 已前进而 feature 分支尚未同步。此时不得 push、开 integration PR 或继续新增 feature 工作；必须先同步。

没有远端时，本地检查可退化到本地 `main`；CI/远端协作场景必须以 `origin/main` 为准。

### 2.3 open-main-PR gate

对任何 `feat/**` 分支：

> 只要存在其他尚未关闭、base 为 `main` 的 open PR，就不得继续新增 feature 工作。

必须先处理该 PR：

1. 合并或关闭该 PR；
2. 如果合并，等待 main CI 通过；
3. 把最新 `main` 同步进 feature 分支；
4. ownership、freshness、测试和文档检查通过后，才继续。

### 2.4 例外边界

- 当前 feature 分支自己的 main integration PR 不阻塞自己。更新该分支、修复 CI、响应 review 都是在处理这个 integration。
- 当前 feature 自己的 main integration PR 会阻塞其他 feature 分支。
- base 不是 `main` 的 PR 不触发该门禁。例如子代理向 feature 分支提交局部实现 PR，不应阻塞其他 feature 工作。
- 不按 PR 内容、标题、路径或“是否治理性”判断重要性。任何 open main PR 默认阻塞。分类穷举一定会遗漏。

## 3. 文件 ownership

多分支并行时，仅说“注意不要冲突”不够。需要登记文件/目录所有权：

- `docs/branch-ownership.json` 记录哪个 active feature 分支有权写哪些路径。
- 活跃 feature 分支只能修改自己登记的路径或显式例外。
- 共享治理文件（AGENTS、DECISIONS、PROJECT_STATUS、CI/workflow、检查脚本等）默认不属于长期 feature 分支。
- `chore/**`、`fix/**` 短分支不得修改 active feature 分支登记的路径。
- ownership 不能阻止本地编辑，但应阻止越权 diff 进入 main。

### 3.1 与 CODEOWNERS 的关系

GitHub CODEOWNERS 与 `branch-ownership.json` 都使用路径规则，但语义不同，不能互相替代：

| 机制 | 表达什么 | 典型用途 | 不表达什么 |
|---|---|---|---|
| CODEOWNERS | review ownership：哪些路径需要哪些 reviewer/team | 与 GitHub branch protection 的 Code Owner review 集成；last-match-wins | 不表示哪个分支有权修改或集成这些路径 |
| `branch-ownership.json` | write/change ownership：哪个 active feature 分支有权把哪些路径差异带入 main | 多分支并行时减少越权修改和冲突 | 不表示谁必须 review，也不自动产生 GitHub 权限 |

同一路径可以同时配置两者。例如 `src/api/**` 的 CODEOWNER reviewer 是团队 A，同时 `feature-x` 在当前 integration 窗口中拥有该路径写入边界；这不是矛盾，因为前者约束 review，后者约束并行写入。不要默认做自动映射或双向生成：reviewer/team 与 feature branch 是不同维度，机械同步会把 review ownership 错当 write ownership。若项目确需同时维护，应在文档中明确各自权威来源并人工审核映射关系。

## 4. integration queue

同一时刻只允许一个 feature integration。推荐顺序：

1. feature 分支同步最新 `origin/main`。
2. 本地检查通过。
3. push 并开 integration PR。
4. PR CI 通过后合并。
5. main CI 通过。
6. 其他活跃 feature 分支同步新 main。
7. 再开始下一个 integration。

若成果已验收但暂不合入，必须在 PROJECT_STATUS 未决问题或 tracking issue 记录原因和解除条件，否则 main 会成为影子分支。

## 5. merged branch 清理

- 短生命周期 `chore/**`、`fix/**`、docs/ci/release prep 分支在合并后应及时删除本地和远端。
- 已合并短分支不得复用来提交新工作。
- 长期 `feat/**` 分支在最终集成后默认也应删除；若用户要求保留，必须在 registry 标记为 `integrated` 或 `inactive`，不再拥有写入权。
- 删除前必须确认 tip 已合并进 `origin/main` 或没有独有提交。
- 远端删除属于不可逆分支操作，必须获得用户明确确认。

## 6. 自动化检查建议

至少两类脚本：

1. `check_branch_ownership.py`
   - 校验 registry 结构；
   - 检查 active ownership 是否重叠；
   - 基于 `origin/main...HEAD` 检查当前分支改动路径；
   - 对 `feat/**` 要求 `origin/main` 是 HEAD ancestor；
   - 防止 chore/fix 修改 active feature ownership 路径。

2. `check_main_pr_gate.py`
   - 只对 `feat/**` 生效；
   - 查询 GitHub/GitLab/代码托管平台 open PR；
   - 排除当前 feature 自己的 main integration PR；
   - 忽略 base 不是 main 的 PR；
   - CI 无法查询时 fail closed；本地无网络时可警告，但最终以 CI 为准。

这些检查是 merge/push gate，不是对本地编辑能力的绝对限制。

## 7. 常见误判

- “PR 还没合并，所以 main 没变，feature 可以继续”——错误，open main PR 本身就是阻塞源。
- “这个 PR 只是 docs/chore，不影响 feature”——错误，分类判断会遗漏；任何 open main PR 默认阻塞。
- “base 到 feature 的子 PR 也要阻塞所有工作”——错误，只有 base 是 main 的 PR 触发门禁。
- “ownership 登记后就不会冲突”——错误，ownership 只是准入边界，仍需要 freshness 和 integration queue。
- “main CI 绿了就不用同步 feature”——错误，main 前进后 feature 必须先同步再继续。

## 8. AGENTS.md 中应该怎么写

根 `AGENTS.md` 不复制这些细节。只需要：

- 在文档地图中链接 `docs/BRANCHING.md`；
- 在核心不变量写明“多分支并行时必须遵守 BRANCHING 的 ownership、freshness 和 open-main-PR gate”；
- 详细规则、registry、脚本和长期集成决策分别放 `docs/BRANCHING.md`、`docs/branch-ownership.json`、`scripts/`、PROJECT_STATUS 未决问题或 integration queue；实时分支/PR 状态现场查询。
