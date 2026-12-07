# 项目状态登记处

本文件是状态索引、未决问题登记、事故记录和外部事实索引。`AGENTS.md` 不复制本文件内容。

本文件**不是**实时项目 dashboard，也不是例行验证流水账。过渡执行状态（待 commit、待 push、待 PR、待 merge、CI 当前结果、分支/worktree 当前状态）不得写入本文件；需要时按下一节到事实源现场查询。

## 状态使用规则

1. 批准、决策和替代方案：查 [DECISIONS](DECISIONS.md) 与对应 `docs/changes/CR-*.md`。
2. CR/大型工作的执行意图、中断交接和 closeout：查对应 tracking issue。
3. 本地执行事实：现场运行 `git status`、`git branch`、`git log`、`git worktree list`。
4. push/PR/merge/CI 状态：现场查 GitHub PR、Checks、Actions。
5. 需要一览视图时，运行 `python skill/agents-md-authoring/scripts/report_project_status.py --repo-root .`；报告是查询瞬间事实，不得原样写回本文件。

## 人工控制基线

这里只放长期、人工可控、不会因一次 push/merge 自动失效的基线信息。不要复制具体批准证据、单次执行进度或外部实时状态。

| 字段 | 当前值 | 证据/链接 | 更新时间 |
|---|---|---|---|
| 项目生命周期 | 自我治理迭代中 | [PRD](PRD.md)、[DECISIONS](DECISIONS.md) | 2026-12-07 |
| 常规授权边界 | push、创建/合并 PR、release/tag、仓库设置和分支删除按当次明确授权执行 | [GIT_GOVERNANCE](GIT_GOVERNANCE.md)、[GITHUB_OPERATIONS](GITHUB_OPERATIONS.md) | 2026-12-07 |
| 状态查询方式 | 执行状态不写入本文件；需要时按“状态使用规则”现场查询 git、GitHub 和 tracking issue | 本文件、[COLLABORATION](COLLABORATION.md) | 2026-12-07 |

## 外部可变事实索引

以下事实只在产生它们的系统中取当前值。会话开始或涉及 push/merge/release/安装时，必须现场查询（可用 `python skill/agents-md-authoring/scripts/check_external_status.py`），不得引用本文件静态文本充当实时状态。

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
| Q-0001 | 仓库最终名称是否接受 `agents-md-authoring` | 远端命名、对外引用 | 用户决策接受该名称（D-0012） | resolved |
| Q-0002 | 是否创建 GitHub 远端 `ai-project-hub-sg/agents-md-authoring` 并 push | 远端发布 | 用户已创建远端；首次 SSH push 已完成 | resolved |
| Q-0003 | 是否提供自动 install.ps1/install.sh | skill 安装便利性 | 用户决策实现 copy/link 安装器（D-0012）；已实现并经 T-016 测试 | resolved |
| Q-0004 | 本仓库最终选择什么许可证 | 公开发布/第三方复用 | 用户决策 LGPL-2.1 only（D-0012）；LICENSE 已写入，README 已同步 | resolved |
| Q-0005 | 是否补建最小 GitHub Actions CI workflow | CI 验证、mutation guard 远端接入 | 用户已批准建立；实现范围见 CR-0004 | resolved |
| Q-0006 | 是否授权 CR-0004 本地 commit；commit 后是否授权 SSH push | CR-0004 同步远端、真实 Actions 验证 | 用户对本轮两项明确授权问题回复“同意” | resolved |
| Q-0007 | 是否授权 CI 环境隔离修复的本地 commit；commit 后是否授权 SSH push | 让 quality CI 达到可验证通过状态 | 用户选择“commit 并 push” | resolved |
| Q-0008 | 是否批准 CR-0005：建立机器可读 governance contract | companion/consumer 架构演进 | 用户回复“批准三个cr” | resolved |
| Q-0009 | 是否批准 CR-0006：补齐本仓库自身版本与运行时安装源治理基线 | 自我治理一致性和 contract/version 可信度 | 用户回复“批准三个cr”；许可证和自动安装器仍另行决策 | resolved |
| Q-0010 | 是否批准 CR-0007：外部化 CI/远端实时状态并重构 PROJECT_STATUS 时间语义 | 解决状态文件永远滞后和自引用问题 | 用户回复“批准三个cr” | resolved |
| Q-0011 | 本机 runtime 当前使用 live 开发链接（junction 指向开发工作区）；是否以及何时切换为稳定安装来源 | runtime 消费内容可确定、可回退 | 用户澄清 link 是一等方式、目标由用户选择；D-0012 的稳定 worktree 实施口径已由 D-0017 澄清并取代：link 锚定唯一主 main 工作树，固定版本用 copy | resolved |
| Q-0012 | 是否批准 CR-0011：协作闭环与文档生命周期一致性 | 遗留语义失步、跨项目协作、post-merge 清场 | 用户批准实施（D-0015）；branch protection 未授权不配置 | resolved |
| Q-0013 | 是否授权 CR-0012 commit/push/PR，以及后续 issue #12 评论/关闭 | 远端同步、人工审核和 issue 收尾 | 用户已按顺序授权 commit/push/PR/merge/issue 评论与关闭；执行结果以 GitHub 平台现场查询为准 | resolved |
| Q-0014 | 是否授权 CR-0013 commit/push/PR/merge | 文档治理变更同步远端 | 用户指示"分别提交，按规则尝试合并入main"；PR #14 已合并，post-merge CI 绿 | resolved |
| Q-0015 | 是否授权 CR-0014 commit/push/PR/merge；CR-0013/0014 当前同处一个 feature worktree，commit/PR 如何拆分与排序 | commit message 规范修正同步远端；避免两个批准范围在提交/PR 中混淆 | 用户指示 CR-0014 拆两个 fix；PR #15 已合并（3 个独立提交，含计划外 fix(prepush)），post-merge CI 绿 | resolved |
| Q-0016 | GitHub PR merge commit 的 author/committer 身份政策如何定义 | GIT_GOVERNANCE 作者身份表完整性；未来 merge/push 前身份扫描口径 | 用户决策选项 A：平台 merge commit 不适用作者身份政策（D-0021，CR-0016） | resolved |
| Q-0017 | 是否把文档生命周期一致性（CR/D heading、状态、引用、TEST_PLAN 编号）纳入 governance contract 新 item | companion/consumer 是否能动态枚举该治理要求；contract version/hash 需要 MINOR 演进 | 用户指示新开 CR 实施；CR-0015 已本地实施（contract 1.3.0，14 项） | resolved |
| Q-0018 | 是否批准 CR-0018 实施：验证行宽容化、commit-msg 创建前门禁与诊断改善 | checker/reference/template/hook 实施范围 | 用户指示“批准执行cr-0018,同意使用cr的建议”（D-0023） | resolved |
| Q-0019 | 是否批准 CR-0019 实施：新增 GitHub 使用操作规范文档，明确项目身份绑定、其他账号显式授权边界与凭据使用规则 | 正式文档、AGENTS 文档地图、authority registry 与既有政策文件的归属同步 | 用户指示“执行cr-0019，本地验证通过后直接commit，push,ci，pr,ci绿后合并”（D-0024） | resolved |
| Q-0020 | 是否批准 CR-0020 实施：重构 PROJECT_STATUS 活状态模型、取消例行验证快照、建立 T0-T6 execution tracking 时点制度、CR 稳定追踪字段、组合 Refs、issue closeout、中断恢复协议、分层缺失检测、必需 report v1，并按 PR-1/2/3 分阶段实施 | PROJECT_STATUS 模板/checker/reference 语义、CR `执行追踪` 字段、tracking commit/PR 引用与机器检查边界、report v1/v2 范围、contract 暂不枚举、实施拆分 | 用户已批准实施（D-0025）；执行追踪见 issue #22 | resolved |

| Q-0021 | 是否批准 CR-0021：修正 execution tracking closeout、merge 历史可读性、阶段 comment 和 stacked/update-branch 边界 | CR-0020 实施事故后的协议可信度 | 用户指示“按建议执行”（D-0026）；执行追踪见 issue #27 | resolved |

## 事故记录（incidents）

| 时间 | 事故 | 处置 | 状态 |
|---|---|---|---|
| 2026-12-03 发现 | main 上 PR #1/#2 两个 merge commit 的 CI 为 failure：GitHub 机器生成 merge message 被自家 commit checker 判失败；merge 后未核对 post-merge CI，无 branch protection，事故无提示 | CR-0010 已合并：checker 豁免 merge commit、merge 后强制核对流程；post-merge 清场规则与协作通道已落地（PR #8）；实施中发现 main 实际已配置 strict required check（PR #6 merge 曾被 behind 拒绝，平台强制生效实证）；三个滞留分支已删（D-0015）；历史 SHA 上红色 check 不可变，不重写历史 | 已清场（CR-0011 实施完成） |
| 2026-12-07 发现 | CR-0020 实施流程偏差：stacked/update-branch merge 造成 main 历史循环指向和低可读 merge 正文；测试矩阵一度从 76 回退到 74；issue #22 被 `Closes` 在 PR #26 和 closeout 前自动关闭；阶段 comment 未按设计书写 | 已用 PR #26 恢复测试并在 issue #22 写 correction comment；CR-0021 修正协议，不改写 main 历史 | open |
| 2026-12-04 发现 | pre-push hook 注入的 `GIT_DIR` 等环境变量泄漏进门禁测试子进程：合成仓库的 git init/branch/commit 被重定向到真实仓库，分支 ref 被垃圾提交覆盖、共享 config 被写入 bare 与 tester 身份、HEAD 被移到合成分支 | push 被门禁中止，远端零污染；经 reflog/备份完整恢复，零数据损失；根因修复 `fix(prepush)`（子进程统一净化 GIT_*）+ 独立回归测试已随 PR #15 合并；追溯登记见 CR-0017 | 已修复并登记（CR-0017） |

## 裁剪/不适用项

| 文件/机制 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| UI 粗图/高保真/Demo 三阶段 | 不适用 | 本项目无产品 UI | 若未来提供可视化模板预览/管理界面 |
| 后端/数据库文档 | 不适用 | 无服务端与持久化 | 若未来增加服务化能力 |
| 多分支并行门禁本仓库启用 | 暂不适用 | 当前无多 feature 并行开发；单个短生命周期 feature worktree 属正常分支流程，已合并分支清场纳入 CR-0011 | 出现多条 feature/worktree 并行开发或跨项目并行 PR 时 |
| `docs/agent-rules/` 本仓库启用 | 暂不适用 | 单领域 skill 项目，无多模块边界 | 出现多领域/多模块时 |
