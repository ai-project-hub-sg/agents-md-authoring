# 跨项目协作指南

本文件是跨项目反馈与自我协作的权威说明：其他项目（或本仓库自身）发现问题后，如何通过 GitHub issue/PR 协作。具体执行时的通道、凭据和停止点见 [GITHUB_OPERATIONS](GITHUB_OPERATIONS.md)；本文仍是协作内容质量与身份模型的权威。

## 默认做法：直接开 issue

**不需要先写任何中间文件。** 能开 issue 就直接开，把摘要写进 issue 正文。所谓"反馈摘要"不是额外流程，只是指 issue 正文应该达到的质量：不看原始会话也能看懂。

只有这些情况才需要临时本地摘要：

- 网络/API/token 不可用，暂时开不了 issue；
- 原始会话很乱，需要先整理；
- 内容涉及私密路径、token、内部项目细节，需要先脱敏。

## 什么写什么不写

issue 正文必须自包含、脱敏：

- **写**：来源项目、发生了什么、建议的规则或修改、影响范围。
- **不写**：原始整段对话、私密路径、token、真实凭据。
- 会话链接可以作为辅助证据，但正文不能依赖链接才能看懂——链接可能过期、含隐私、只有特定机器能打开。

## 真实例子

**坏 issue（不可用）：**

```text
标题：gh-token-broker 有个问题
正文：去读一下某天下午那个 Devin 对话，里面说得比较清楚。
```

问题：上游不知道发生了什么、哪个规则失败、要改什么。

**好 issue（可直接开）：**

```text
标题：open-main-PR gate：目标 main 的未合并 PR 应暂停新 feature 工作

来源项目：gh-token-broker
来源背景：一个目标是 main 的 PR 尚未处理时，agent 仍继续修改 feature 分支。
用户指出：如果该 PR 合并后改变需求/治理规则，feature 分支已经在旧基线上返工。

建议规则：任何其他 base 为 main 的 open PR 默认阻塞新的 feature 工作；
当前 feature 自己的 integration PR 除外；base 不是 main 的 PR 忽略。

证据：可附 Devin 会话链接，但正文不依赖该链接。
```

## 边界：issue、直接 PR、还是先 CR

| 情况 | 推荐做法 |
|---|---|
| typo、明显脚本 bug、改动很小 | 可以直接 PR；issue 可选 |
| 不确定是不是上游问题、影响 contract/治理行为 | 先 issue，讨论后决定是否 CR/PR |
| 改 AGENTS 约束区、contract、检查器核心语义 | 必须先 CR/明确批准，不能只靠 issue |
| 涉及 token、私密路径、内部项目细节 | 不发公开 issue；先本地脱敏或走私有渠道 |
| 网络/API 不可用 | 先写临时本地摘要，恢复后整理成 issue |

## execution tracking 协议

本节是 execution tracking 的仓库内协议权威。`docs/GITHUB_OPERATIONS.md` 只规定实际操作时使用哪个身份、通道和凭据以及何时停止；`docs/GIT_GOVERNANCE.md` 只引用 merge/closeout 相关政策。

### 时点制度

| 时点 | 必要动作 | 检查定位 |
|---|---|---|
| T0：CR proposal 进入正式批准流程前 | 本地草案修订和初步讨论不要求 issue；正式 push/PR、请求批准决策或进入实施审批前，必须创建或选择 tracking issue：单 CR 默认创建 `[tracking] CR-xxxx:` issue；符合条件的多 CR 批组可共享 `[tracking] <slug>:` umbrella issue。把 issue 编号写入每个 CR 文件的 `执行追踪` 字段。 | CR 字段是仓库内可变 artifact，可硬检查；线上 issue 查询只做 report/warning，API 不可用时报告 unavailable。 |
| T1：CR 批准实施，或非 CR 工作确认达到风险条件 | CR 工作默认复用 proposal issue，开始实质修改前写 implementation start comment；若 proposal issue 是多 CR umbrella 且批准/实施节奏仍一致，可继续复用，否则按 T6 迁移；非 CR 工作创建 `[tracking] <slug>:` issue。 | 是否需要非 CR issue 属执行风险判断，机器不得机械 fail。 |
| T2：T1 后的实施 commit | tracked work 的实施 commit 使用行首组合 `Refs:`：CR 工作写 `Refs: CR-xxxx, #N`，有决策时并列 `D-xxxx`；非 CR 工作写 `Refs: #N`。 | v1 只要求 `Refs:` 若存在则可解析；缺失依靠 PR 声明、report reconciliation 和 merge 前停止点发现，不做泛化硬失败。 |
| T3：首次 push / PR | PR body 创建时显式声明 tracking issue，或说明用户豁免/不建 issue 的理由和批准证据；中间 PR 使用 `Refs: #N`。 | PR 平台侧可独立核对；缺失先 warning/report。 |
| T4：收尾 PR / merge 前 | 实施 PR 默认使用 `Refs: #N`；merge 前核对 tracking issue、剩余手工事项和清场要求。 | merge 是流程停止点；高置信 missing-tracking 不得仅因 CI 绿继续。 |
| T5：关闭或终结 | 最终 merge、post-merge CI 绿且无计划外修复后，先写 closeout comment，再手工 close issue；proposal 被拒绝、放弃、替代或暂缓时同样必须写 closeout comment。 | closeout 记录平台无法自动知道的结局；不用 `Closes` 的自动关闭时间冒充人工确认完成时间。 |
| T6：tracking issue 更换 | 旧 issue 链接新 issue 并说明原因；新 issue 写 recovery/迁移 comment；后续 commit/PR/CR 字段改用新 issue。 | 不重写旧 commit；mixed refs 只提示人工核对。 |

“实质修改”指超出 CR 文件、批准记录和 tracking 元数据本身的实施改动。CR proposal 文件本身的创建/修订不属于 T1 后的实施 commit 范围；但 proposal issue 已存在时，相关 commit 仍推荐引用它。

### 何时必须创建 tracking issue

1. CR proposal 默认必须创建 tracking issue；未批准 CR 的 issue 不是噪音，因为它承载 proposal 讨论、审批结果和最终结局。
2. CR proposal 即使 rejected、withdrawn、abandoned 或 superseded，也必须通过 closeout comment 记录结局类别、原因和后续 artifact：彻底放弃、被更好方案替代、拆分到其他 CR、暂缓等待条件，或其他原因。
3. 用户明确豁免时，必须在 CR `执行追踪` 字段写明豁免及批准证据；豁免不得只存在于聊天记录。
4. 非 CR 工作满足任一条件时，也必须在开始实质修改前创建 issue：预期多个 PR、跨会话或可能中断、涉及多个 worktree/branch/repo/迁移阶段、有较多远端设置/分支清理/release/凭据核对等手工操作、属于大型重构/迁移/批量维护/跨仓库协调，或用户明确要求可跟踪。
5. typo、小 fix/chore、单 PR、单会话、低中断成本的小改动不要求 issue；若小任务膨胀成上述情况，应在继续扩大修改前补建。

### 单 CR 与多 CR umbrella issue

1. 单 CR 默认一个 tracking issue；这是生命周期最简单、closeout 最清晰的形态。
2. 同源、同批复审且初始执行边界一致的一组 CR，可以共享一个 umbrella tracking issue；典型场景是同一次调研、审计或用户决策拆出的多个 CR proposal。umbrella 标题使用非 CR slug，不能占用其中某一个 CR 编号冒充单 CR issue。
3. umbrella issue 正文必须把 in-scope CR 清单作为范围写明，但不得用 checkbox 手工镜像批准、PR 或 CI 实时状态；每个 CR 仍以自己的 CR 文件、DECISIONS 和 PR 为权威。
4. 每个 CR 的 `执行追踪` 字段记录当前 primary tracking issue；多个 CR 可以引用同一个 `#N`。机器关联以该字段为准，不要求 issue 唯一，也不从标题反推完整范围。
5. umbrella issue 只有在所有 in-scope CR 都达到终局后才能 closeout/close；closeout 必须逐个说明 approved/implemented、rejected/withdrawn/superseded/deferred 或已迁移去向。
6. 如果部分 CR 的批准节奏、实施时间、风险或 PR 生命周期分叉，应按 T6 把分叉 CR 迁移到单 CR issue；不要为了少建 issue 把生命周期不同的实施强行绑定。

### 标题与 CR 稳定字段

- 标题统一使用小写 ASCII 前缀 `[tracking] `；单 CR 写 `[tracking] CR-xxxx: ...`，多 CR umbrella 或非 CR 工作写 `[tracking] <kebab-case-slug>: ...`。
- 机器识别正则：`^\[tracking\] (CR-\d{4}|[a-z0-9][a-z0-9-]*):`。冒号是 ASCII 冒号；全角冒号不匹配是已知边界。
- 其他用途 issue 禁止使用 `[tracking]` 前缀。
- CR metadata 使用 `- 执行追踪：#N`，或 `- 执行追踪：用户豁免（原因和批准证据）`。该字段是 CR ↔ issue 的稳定关联；标题只作展示、查询和 fallback。
- CR 状态枚举不变：`proposed / approved / rejected / superseded`。实施完成不是 CR 状态；执行完成由 merge 记录、post-merge CI、closeout comment 和手工 close 共同承载。
- 硬检查边界：`CR 编号 > 0020` 的新建 CR 在进入正式批准流程前必须有可解析字段；编号 `<= 0020` 的历史 CR grandfathered，重新进入实施时按 needs-review，不 retroactively 硬失败。

### CR 格式与 artifact 边界

新 CR 使用 `skills/agents-md-authoring/assets/CR.template.md` 的结构：必备 metadata、必备 section 和 `## 下游传播` 不得省略；条件必备 section 按模板和 CR-0031 的触发规范判断。CR 是设计 artifact，不维护 PR/CI/issue 实时状态；`## 实施计划` 只表达阶段/依赖/手工操作，不使用 checkbox 充当进度板。批准证据唯一权威是 DECISIONS，CR 通过 `关联决策` 链接，不复制完整批准原文。incident/postmortem 承载事故事实；事故后的预防性基线修复才形成 `incident-followup` CR。

### issue 正文与 comment 纪律

tracking issue 正文必须自包含，包含 CR/D 编号和标题、非 CR slug 或 umbrella 范围、批准状态/证据入口、范围和非目标、预期 worktree/branch/PR 策略、非 PR 手工操作项、已知风险和当前执行者/会话入口（若有）。

comment 只在关键检查点书写：implementation start、每个阶段 PR 创建、每个阶段 PR merge、post-merge CI 确认、计划外修复、handoff、recovery、blocked、closeout。不得最后一杆到底补叙事。comment 是自然语言交接，不固定逐字模板，不用 checkbox 手工镜像平台已经能追踪的 PR 状态；每条必须足以让新会话恢复上下文。

引用单一形式：同一手工 comment 对同一 PR/issue 只引用一次；仓库内优先 `#N`，不要再并列同一对象完整 URL。不在 issue 自己的 comment 中写指向该 issue 的 `Refs:` 或 `#N` 自引用。PR body 的 `Tracking issue`/`Refs:` 是机器声明，不适用该限制；GitHub 自动 cross-reference 是平台事实，不靠手工格式消除。CI 不读取 issue comment 自引用。

### commit 与 PR 链接规则

1. T1 后 tracked work 的实施 commit 使用项目已有的行首 `Refs:`；CR 工作写 `Refs: CR-xxxx, #N`，有对应决策时继续并列 `D-xxxx`；非 CR 工作写 `Refs: #N`。
2. PR body 创建时必须显式声明 `## 执行追踪`：写 `Tracking issue: #N`，或说明用户豁免/小改动不建 issue 的理由和批准证据。PR body 仍应另外写明 CR/D 批准证据，不能只靠 issue 链接替代。
3. 实施 PR 默认使用 `Refs: #N`；只有非常简单、单 PR、无需 post-merge closeout 的工作才可显式评估 `Closes #N`，且必须说明为什么自动关闭不会早于 closeout。issue 更换时不重写旧 commit，后续 commit/PR/CR 字段改用新 issue，并在旧/新 issue 中解释迁移关系。
4. commit `Refs:` 是语义证据，不是排版装饰；自然语言说明和多余空白细节不做硬格式化。

### 分支/stack 与 merge 历史可读性

1. 多阶段实施默认顺序执行：前一 PR merge 进 main 后，从最新 main 开下一阶段；不把 feature 分支回合 main 再合回 main，避免循环指向和测试/内容语义丢失。
2. 确需 stacked PR 时，必须在 tracking issue 写明基线、retarget、update-branch 和语义冲突风险；禁止使用 GitHub 默认英文 `Merge branch 'main' into ...` 作为无信息量历史。
3. merge commit 即使被 checker 结构性豁免，也必须有可读正文：为什么合并、包含什么、验证证据、后续阶段和 tracking 引用；不得只写 `Refs:`。

### 中断恢复

open tracking issue 已有 implementation start comment，但没有后续 handoff、没有 linked PR，不直接判定崩溃，只标记为 recovery-required。发现后必须先只读重建现场：读 issue 正文/comments/timeline/linked PR，扫描本地 worktree/branch/CR/DECISIONS/PROJECT_STATUS；对候选 worktree 查 `git status`、`git diff`、`git log`、upstream、ahead/behind 和 outgoing commits；查询 open/draft PR/Checks。此阶段不得修改文件、commit、push 或评论 issue。

若可能仍活跃、状态矛盾或用户未要求继续，必须停下报告。确认继续后先写 recovery comment，说明只读核查结果、分支/worktree、是否存在活跃冲突和恢复依据。

### 机器检查边界与缺失 reconciliation

- CR `执行追踪` 字段可硬检查，因为它是仓库内可变 artifact；标题正则、comment 内容、handoff 质量、issue open/closed 细节不做硬门禁。多 CR 共享 issue 时，机器关联仍以每个 CR 的字段为准，不强制 issue 唯一性。
- v1 不做自动 tracking context 硬推断：worktree 中“唯一”含字段的 CR 不等于当前 commit 属于它。commit-msg/提交前只验证 `Refs:` 若存在则可解析并提醒；pre-push/CI 对缺失 `Refs:` 不做泛化硬失败。
- GitHub API/token/network/rate limit 不可用时报告 unavailable，不得转换成 prepush/CI 失败。
- `report_project_status.py` 输出 `missing-tracking-high-confidence`、`needs-review`、`unavailable` 三档 reconciliation 信号。v1 覆盖仓库内可证明子集；完整 linked PR、handoff/closeout、迁移链和 recovery 聚合是 v2/后续增强。
- merge 前发现 high-confidence missing-tracking、显式引用不存在 issue 或 recovery 状态矛盾时，即使 CI 绿也必须停止并报告。
- issue 状态只定义少量时间语义：T0-T4 通常 open，T5 closeout，T6 迁移链完整；异常只提示 recovery-required/needs-review。

### PR 侧 tracking reconciliation（v2）

`scripts/check_pr_tracking.py` 是本协议在 PR 侧的窄范围机器检查。它只在 PR title/body 显式引用 `CR-xxxx` 时执行 reconciliation；无显式 CR 引用时输出 not-applicable，不从 branch、文件路径、commit 数或自然语言推断 CR 工作。

机器可解析的 PR 声明以 `## 执行追踪` 小节为准，推荐使用：

```markdown
## 执行追踪

Tracking issue: #42

Refs: CR-0029, #42
```

也可使用 `执行追踪：#N` 或明确豁免说明。小节外单独的 `Refs: #N` 只是引用，不自动等同于 tracking 声明。

hard fail 仅限四类客观硬矛盾：

1. 显式引用 CR 但没有任何机器可解析的 tracking 声明或豁免说明；
2. 对可唯一确定的 CR/tracking 关系，PR 声明 issue 与 CR 文件 `执行追踪` 字段不一致；
3. CR/PR 引用的 tracking issue 经 API 确认不存在，或该编号实际是 PR；
4. 实施 PR 仍 open，但显式 tracking issue 已 closed。

`needs-review` 只覆盖显式元数据歧义，例如多个 CR 对应多个不同 issue、同一 PR 冲突声明、显式 CR 文件缺失或豁免声明互相矛盾。它不评估 issue 标题是否“看起来匹配”、非 CR 工作是否应建 issue、handoff/closeout 质量或授权是否真实。

API/token/network/rate limit 不可用时报告 unavailable；unavailable 本身不 hard fail，但对显式引用 CR 的实施 PR，merge 前持续 unavailable 是 agent 停止点。agent 必须先重试或现场核对；仍无法确认 issue 存在性、类型和 open/closed 状态时，不得只看其他 CI 绿就 merge，必须停止并报告。CI 绿之后、merge 之前，agent 必须查看本次 PR tracking check 的结构化结果，并逐条处理 needs-review/unavailable；agent 无权忽略 hard fail。

该 checker 是采用本协议的项目的可选参考实现，不加入通用 pre-push/commit-msg 默认链，不检查 commit message 格式，也不要求未采用 CR/execution tracking 协议的下游项目使用。

## 身份模型：同一账号可以自我 issue/PR

- 同一信任边界内的项目复用 GitHub actor `ai-project-hub-sg`（SSH alias `github-ai`），不需要每项目一个账号。
- 同一账号可以直接开 issue、推分支、开 PR、merge PR。
- 区分三层身份：GitHub actor（平台操作者）、SSH alias（本机连接配置）、commit author（commit 署名，各项目自定）。
- **自我 PR 不是独立 review**：它的价值是 diff 边界、CI 触发、checklist 和讨论记录；最终判断责任在人。
- 跨项目引用决策编号时写 `<项目>:D-xxxx`（如 `gh-token-broker:D-0019`），避免与本仓库编号混淆；本仓库 `check_doc_lifecycle.py` 按此约定豁免。

## merge 后清场与进度追踪

规则权威来源是 [GIT_GOVERNANCE](GIT_GOVERNANCE.md) 的 merge 后清场一节；每个 PR 的执行记录统一写 merged PR 的 `post-merge closeout：` comment。本文不重复规则内容，只强调协作视角的两个要点：

1. **用链接关键字而不是手工镜像**：PR 正文写 `Refs: #N`，GitHub 自动在 issue 页面显示关联 PR 和状态。不要在 issue 里手工维护 PR 进度 checkbox——手工同步必然滞后（实测教训：merge 很久后才补更新，会话中断即失真）。
2. **当场写记录**：merge 的完成态 = main CI 绿 + 清场记录当场写完。先写记录再开下一件工作，不批量补记。

## 中长期方向

如需更细权限和归因（区分哪个项目/agent 做了什么），评估 GitHub App 或 `gh-token-broker` 签发短期最小权限凭据；当前同一信任边界内复用 `ai-project-hub-sg` 是已批准决策（D-0015）。
