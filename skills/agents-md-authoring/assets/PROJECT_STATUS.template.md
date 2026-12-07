# 项目状态登记处

本文件是状态索引、未决问题登记、事故记录和外部事实索引。`AGENTS.md` 不复制本文件内容。

本文件**不是**实时项目 dashboard，也不是例行验证流水账。过渡执行状态（待 commit、待 push、待 PR、待 merge、CI 当前结果、分支/worktree 当前状态）不得写入本文件；需要时按下一节到事实源现场查询。

## 状态使用规则

1. 批准、决策和替代方案：查 [DECISIONS](DECISIONS.md) 与对应 `docs/changes/CR-*.md`；已解决问题归档查项目约定的 resolved questions 文档。
2. CR/大型工作的执行意图、中断交接和 closeout：查对应 tracking issue。
3. 本地执行事实：现场运行 `git status`、`git branch`、`git log`、`git worktree list`。
4. push/PR/merge/CI 状态：现场查 GitHub PR、Checks、Actions 或平台等价对象。
5. 需要一览视图时，运行只读现场报告脚本（如 `report_project_status.py`）；报告是查询瞬间事实，不得原样写回本文件。

## 人工控制基线

这里只放长期、人工可控、不会因一次 push/merge 自动失效的基线信息。不要复制具体批准证据、单次执行进度或外部实时状态。

| 字段 | 当前值 | 证据/链接 | 更新时间 |
|---|---|---|---|
| 项目生命周期 | <发现/设计/实现/维护> | <PRD/决策链接> | <YYYY-MM-DD> |
| 常规授权边界 | <push/PR/merge/release 等操作按何规则授权> | <治理文档链接> | <YYYY-MM-DD> |
| 状态查询方式 | <执行状态到哪些事实源查询；使用哪个报告命令> | <文档链接> | <YYYY-MM-DD> |

## 外部可变事实索引

以下事实只在产生它们的系统中取当前值。会话开始或涉及 push/merge/release/安装时，agent 必须现场派生或查询，不得引用本文件中的静态文本充当实时状态。

| 外部事实 | 权威来源 | 何时必须核对 | 仓库内允许记录 |
|---|---|---|---|
| CI 运行结果 | <CI 系统页面 / commit Checks，例如 GitHub Actions> | push 后、release 前、继续受 CI 影响的工作前 | 查询入口；带时间戳的历史 incident/run 链接 |
| 远端分支 SHA | `git ls-remote` / 平台 branch API | push/pull/merge 前 | 不写当前值；必要命令 |
| 分支保护/仓库设置 | <平台设置页面/API> | 修改 Git 治理、release、首次协作前 | 政策要求和带时间的历史核验记录，不写当前配置 |
| open PR / tracking issue | <平台 PR/issue 列表或 API> | 并行开发、合并前、恢复中断工作前 | 不写当前数量或状态；入口链接 |
| runtime 安装状态 | 本机 link/worktree 现场检查 | 安装、升级、排查 runtime 行为异常前 | 政策和未决事项；不写本机隐私路径 |

如 CI 失败影响后续工作，把“需要处理某外部失败”记录为未决问题或事故，并附 run URL/ID——这记录的是项目处置状态，不是把 CI 实时状态复制进仓库。

## 验证证据入口

例行验证成功不登记到本文件。验证证据按对象分层：

| 对象 | 权威载体 |
|---|---|
| commit 创建前本地验证 | 对应 commit message 的 `验证：` section |
| PR/branch 级验证说明 | PR body 的“验证”区域 |
| commit/merge 后机器验证 | CI Checks/Actions |
| 失败、flake、环境事故、阻塞后续工作的验证问题 | 本文件事故记录或未决问题 |
| release/专项审计证据 | 对应 release issue/PR/验收材料 |

## 未决问题

这里只保留真正 `open` 的问题；问题解决后迁移到项目约定的 resolved questions 归档文档，不在这里长期堆叠。

| ID | 问题 | 阻塞什么 | 提议处理 | 状态 |
|---|---|---|---|---|
| Q-0001 | <待确认问题> | <影响> | <建议> | open |

## 事故记录（incidents）

| 时间 | 事故 | 处置 | 状态 |
|---|---|---|---|
| <YYYY-MM-DD> | <失败/异常/flake/环境问题> | <根因与修复> | <open/mitigated/resolved；按时间倒序，最新在前> |

## 裁剪/不适用项

| 文件/机制 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| <例如 WIREFRAMES> | 不适用 | <无 UI> | <出现 UI 时> |
