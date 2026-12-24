# 项目状态登记处

本文件是状态索引、未决问题登记、事故记录和外部事实索引。`AGENTS.md` 不复制本文件内容。

本文件**不是**实时项目 dashboard，也不是例行验证流水账。过渡执行状态（待 commit、待 push、待 PR、待 merge、CI 当前结果、分支/worktree 当前状态）不得写入本文件；需要时按下一节到事实源现场查询。

## 状态使用规则

1. 批准、决策和替代方案：查 [DECISIONS](DECISIONS.md) 与对应 `docs/changes/CR-*.md`；已解决问题归档查 [RESOLVED_QUESTIONS](RESOLVED_QUESTIONS.md)。
2. CR/大型工作的执行意图、中断交接和 closeout：查对应 tracking issue。
3. 本地执行事实：现场运行 `git status`、`git branch`、`git log`、`git worktree list`。
4. push/PR/merge/CI 状态：现场查 GitHub PR、Checks、Actions。
5. 需要一览视图时，运行 `python skills/agents-md-authoring/scripts/report_project_status.py --repo-root .`；报告是查询瞬间事实，不得原样写回本文件。

## 人工控制基线

这里只放长期、人工可控、不会因一次 push/merge 自动失效的基线信息。不要复制具体批准证据、单次执行进度或外部实时状态。

| 字段 | 当前值 | 证据/链接 | 更新时间 |
|---|---|---|---|
| 2026-12-07 发现 | CR-0027 未经逐项 review 即实施并 merge，且 D-0033 初记把“开始下一批的逐个cr”误记为批准证据；CR 未创建时不可能存在对该 CR 的预先批准 | 用户指出后立即停止后续 CR；用户事后 review PR #38 通过；本次更正 CR/D 批准证据并明确原记录无效，不改写 main 历史。边界：逐项 review 是用户对本批 R4/R9/R10/R11/R12/R13 的指定要求，不是禁止所有未来批次集中 review 的通用规则 | resolved |
| 项目生命周期 | 自我治理迭代中 | [PRD](PRD.md)、[DECISIONS](DECISIONS.md) | 2026-12-07 |
| 常规授权边界 | push、创建/合并 PR、release/tag、仓库设置和分支删除按当次明确授权执行 | [GIT_GOVERNANCE](GIT_GOVERNANCE.md)、[GITHUB_OPERATIONS](GITHUB_OPERATIONS.md) | 2026-12-07 |
| 状态查询方式 | 执行状态不写入本文件；需要时按“状态使用规则”现场查询 git、GitHub 和 tracking issue | 本文件、[COLLABORATION](COLLABORATION.md) | 2026-12-07 |
| 协议分层重构批组 | D-0042 已批准方向：四层架构、先拆单一 agents-md-governance-tools、contract v2 立项；Phase 1 仓内整顿实施中（CR-0037），Phase 2/3/4 待逐个立项 review | [DECISIONS](DECISIONS.md) D-0042、umbrella issue #57 | 2026-12-08 |

## 外部可变事实索引

以下事实只在产生它们的系统中取当前值。会话开始或涉及 push/merge/release/安装时，必须现场查询（可用 `python skills/agents-md-authoring/scripts/check_external_status.py`），不得引用本文件静态文本充当实时状态。

| 外部事实 | 权威来源 | 何时必须核对 | 仓库内允许记录 |
|---|---|---|---|
| main quality CI | [GitHub Actions](https://github.com/ai-project-hub-sg/agents-md-authoring/actions) 与 commit Checks | push 后、release 前、继续受 CI 影响的工作前 | 查询入口；带时间戳的历史 incident/run 链接 |
| 远端 main SHA | `git ls-remote origin refs/heads/main` / GitHub branch API | push/pull/merge 前 | 不写当前值；必要命令 |
| 分支保护/仓库设置 | GitHub 仓库设置页面/API | 修改 Git 治理、release、首次协作前 | 政策要求和带时间的历史核验记录，不写当前配置 |
| open PR / tracking issue | GitHub PR/issue 列表或 API | 并行开发、合并前、恢复中断工作前 | 不写当前数量或状态；入口链接 |
| runtime 安装状态 | 本机 link/worktree 现场检查 | 安装、升级、排查 skill 行为异常前 | 政策和未决事项；不写本机隐私路径 |

## 验证证据入口

例行验证成功不登记到本文件。验证证据按对象分层：

| 对象 | 权威载体 |
|---|---|
| commit 创建前本地验证 | 对应 commit message 的 `验证：` section |
| PR/branch 级验证说明 | PR body 的“验证”区域 |
| commit/merge 后机器验证 | GitHub Checks/Actions |
| 失败、flake、环境事故、阻塞后续工作的验证问题 | 本文件事故记录或未决问题 |
| release/专项审计证据 | 对应 release issue/PR/验收材料 |

## 未决问题

| ID | 问题 | 阻塞什么 | 提议处理 | 状态 |
|---|---|---|---|---|
| Q-2026-12-07-1 | companion（ai-project-discovery）事实采集尚不能回答新谓词 `ships_agent_skills`，coverage 遇该谓词将 unknown/blocked | companion 消费 contract 1.5.0+ 时的治理生成完成性 | 在 companion 仓库按变更控制更新事实采集（SKILL.md 存在性可作 repo_evidence） | open |
| Q-2026-12-07-2 | companion 仓库 ai-project-discovery 自身也是单数 `skill/` 布局，违反 skill.repo-layout 规范 | 该仓库自身的生态互操作与 dogfooding 一致性 | 在 companion 仓库按变更控制独立整改（参照 CR-0035 模式） | open |


## 事故记录（incidents）

| 时间 | 事故 | 处置 | 状态 |
|---|---|---|---|
| 2026-12-24 登记（事发 2026-12-03） | 作者身份漂移事件：本机两个 update-branch merge commit 使用了非本机登记创作身份的一次性身份，与 CR-0020 流程偏差同期；按防回泄原则去细节化登记，不记录身份字符串细节（该身份在 git 历史本身中可查） | 用户 2026-12-23 裁决：该身份为本人一次性使用身份，不入 roster（roster 是面向未来的合法性认可）；历史不改写，仅定性登记；防漂移机制经 CR-0039 阶段 1 建立——roster 单一权威、约束区两重期望语义与 push 前人工核对（D-0046/D-0047）；未来该身份再现由暂停+询问门处置 | resolved |
| 2026-12-08 | umbrella tracking issue 重复创建：创建脚本对非幂等 POST 盲重试，首次提交实际成功（#56）但响应在网络抖动中丢失，重试产生 #57；两份正文一致 | #56 已写 closeout 说明并关闭互链，#57 为权威版本；整改：非幂等写操作禁止盲重试，重试前必须先查询目标是否已创建（PR 创建脚本已按此改造） | resolved |
| 2026-12-07 发现 | CR-0020 实施流程偏差：stacked/update-branch merge 造成 main 历史循环指向和低可读 merge 正文；测试矩阵一度从 76 回退到 74；issue #22 被 `Closes` 在 PR #26 和 closeout 前自动关闭；阶段 comment 未按设计书写 | 已用 PR #26 恢复测试并在 issue #22 写 correction comment；CR-0021 修正协议，不改写 main 历史 | resolved |
| 2026-12-04 发现 | pre-push hook 注入的 `GIT_DIR` 等环境变量泄漏进门禁测试子进程：合成仓库的 git init/branch/commit 被重定向到真实仓库，分支 ref 被垃圾提交覆盖、共享 config 被写入 bare 与 tester 身份、HEAD 被移到合成分支 | push 被门禁中止，远端零污染；经 reflog/备份完整恢复，零数据损失；根因修复 `fix(prepush)`（子进程统一净化 GIT_*）+ 独立回归测试已随 PR #15 合并；追溯登记见 CR-0017 | resolved |
| 2026-12-03 发现 | main 上 PR #1/#2 两个 merge commit 的 CI 为 failure：GitHub 机器生成 merge message 被自家 commit checker 判失败；merge 后未核对 post-merge CI，无 branch protection，事故无提示 | CR-0010 已合并：checker 豁免 merge commit、merge 后强制核对流程；post-merge 清场规则与协作通道已落地（PR #8）；实施中发现 main 实际已配置 strict required check（PR #6 merge 曾被 behind 拒绝，平台强制生效实证）；三个滞留分支已删（D-0015）；历史 SHA 上红色 check 不可变，不重写历史 | resolved |

## 裁剪/不适用项

| 文件/机制 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| UI 粗图/高保真/Demo 三阶段 | 不适用 | 本项目无产品 UI | 若未来提供可视化模板预览/管理界面 |
| 后端/数据库文档 | 不适用 | 无服务端与持久化 | 若未来增加服务化能力 |
| 多分支并行门禁本仓库启用 | 暂不适用 | 当前无多 feature 并行开发；单个短生命周期 feature worktree 属正常分支流程，已合并分支清场纳入 CR-0011 | 出现多条 feature/worktree 并行开发或跨项目并行 PR 时 |
| `docs/agent-rules/` 本仓库启用 | 暂不适用 | 单领域 skill 项目，无多模块边界 | 出现多领域/多模块时 |
