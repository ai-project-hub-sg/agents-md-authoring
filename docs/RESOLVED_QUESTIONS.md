# 已解决问题登记处

本文件是已解决问题（resolved questions）的权威归档。`PROJECT_STATUS` 的“未决问题”只保留真正 open 的问题；问题解决后迁移到本文件，避免状态文件膨胀和信息丢失。

每行必须尽量给出可回溯证据：相关 CR、D 决策、tracking issue/PR。

| ID | 问题 | 结局/证据 |
|---|---|---|
| Q-0001 | 仓库最终名称是否接受 `agents-md-authoring` | 用户决策接受该名称（D-0012） |
| Q-0002 | 是否创建 GitHub 远端 `ai-project-hub-sg/agents-md-authoring` 并 push | 用户已创建远端；首次 SSH push 已完成 |
| Q-0003 | 是否提供自动 install.ps1/install.sh | 用户决策实现 copy/link 安装器（D-0012）；已实现并经 T-016 测试 |
| Q-0004 | 本仓库最终选择什么许可证 | 用户决策 LGPL-2.1 only（D-0012）；LICENSE 已写入，README 已同步 |
| Q-0005 | 是否补建最小 GitHub Actions CI workflow | 用户已批准建立；实现范围见 CR-0004 |
| Q-0006 | 是否授权 CR-0004 本地 commit；commit 后是否授权 SSH push | 用户对本轮两项明确授权问题回复“同意” |
| Q-0007 | 是否授权 CI 环境隔离修复的本地 commit；commit 后是否授权 SSH push | 用户选择“commit 并 push” |
| Q-0008 | 是否批准 CR-0005：建立机器可读 governance contract | 用户回复“批准三个cr” |
| Q-0009 | 是否批准 CR-0006：补齐本仓库自身版本与运行时安装源治理基线 | 用户回复“批准三个cr”；许可证和自动安装器仍另行决策 |
| Q-0010 | 是否批准 CR-0007：外部化 CI/远端实时状态并重构 PROJECT_STATUS 时间语义 | 用户回复“批准三个cr” |
| Q-0011 | 本机 runtime 当前使用 live 开发链接（junction 指向开发工作区）；是否以及何时切换为稳定安装来源 | 用户澄清 link 是一等方式、目标由用户选择；D-0012 的稳定 worktree 实施口径已由 D-0017 澄清并取代：link 锚定唯一主 main 工作树，固定版本用 copy |
| Q-0012 | 是否批准 CR-0011：协作闭环与文档生命周期一致性 | 用户批准实施（D-0015）；branch protection 未授权不配置 |
| Q-0013 | 是否授权 CR-0012 commit/push/PR，以及后续 issue #12 评论/关闭 | 用户已按顺序授权 commit/push/PR/merge/issue 评论与关闭；执行结果以 GitHub 平台现场查询为准 |
| Q-0014 | 是否授权 CR-0013 commit/push/PR/merge | 用户指示"分别提交，按规则尝试合并入main"；PR #14 已合并，post-merge CI 绿 |
| Q-0015 | 是否授权 CR-0014 commit/push/PR/merge；CR-0013/0014 当前同处一个 feature worktree，commit/PR 如何拆分与排序 | 用户指示 CR-0014 拆两个 fix；PR #15 已合并（3 个独立提交，含计划外 fix(prepush)），post-merge CI 绿 |
| Q-0016 | GitHub PR merge commit 的 author/committer 身份政策如何定义 | 用户决策选项 A：平台 merge commit 不适用作者身份政策（D-0021，CR-0016） |
| Q-0017 | 是否把文档生命周期一致性（CR/D heading、状态、引用、TEST_PLAN 编号）纳入 governance contract 新 item | 用户指示新开 CR 实施；CR-0015 已本地实施（contract 1.3.0，14 项） |
| Q-0018 | 是否批准 CR-0018 实施：验证行宽容化、commit-msg 创建前门禁与诊断改善 | 用户指示“批准执行cr-0018,同意使用cr的建议”（D-0023） |
| Q-0019 | 是否批准 CR-0019 实施：新增 GitHub 使用操作规范文档，明确项目身份绑定、其他账号显式授权边界与凭据使用规则 | 用户指示“执行cr-0019，本地验证通过后直接commit，push,ci，pr,ci绿后合并”（D-0024） |
| Q-0020 | 是否批准 CR-0020 实施：重构 PROJECT_STATUS 活状态模型、取消例行验证快照、建立 T0-T6 execution tracking 时点制度、CR 稳定追踪字段、组合 Refs、issue closeout、中断恢复协议、分层缺失检测、必需 report v1，并按 PR-1/2/3 分阶段实施 | 用户已批准实施（D-0025）；执行追踪见 issue #22 |
| Q-0021 | 是否批准 CR-0021：修正 execution tracking closeout、merge 历史可读性、阶段 comment 和 stacked/update-branch 边界 | 用户指示“按建议执行”（D-0026）；执行追踪见 issue #27 |
