# CI/CD 政策

本文件是本仓库 CI 触发、质量检查和 CI/CD 边界的权威说明。实际可执行配置见 `.github/workflows/quality.yml`；GitHub Actions 的真实运行结果以 GitHub Actions 页面/API 为准，不写回仓库形成自指循环。执行 Checks/Actions 查询时的通道与凭据边界见 [GITHUB_OPERATIONS](GITHUB_OPERATIONS.md)。

## 外部状态权威原则

CI 运行结果、远端 SHA、分支保护配置的权威在仓库之外的系统中：

- 仓库内只保存政策、查询入口和带时间戳的历史观察；不把 CI/远端“当前值”写进 `PROJECT_STATUS` 或本文。
- 需要核对时现场查询：GitHub Actions 页面、commit/PR 的 Checks、`git ls-remote`、平台 API；也可使用 `python skills/agents-md-authoring/scripts/check_external_status.py` 只读查询。
- 不让 CI 自动 commit/push 状态文件回仓库，不使用 `[skip ci]`/paths-ignore 绕过检查：这会引入递归、required check 阻塞和审计噪音。
- README 的 Actions badge（如存在）只是动态引用的便捷入口，不是 commit 级审计证据。

## 范围

- 当前只有 CI quality checks；没有 CD、部署、release 或发布流水线。
- CI 用于证明“这次 push/PR 触发的检查真实通过或失败”；不用于证明分支保护、required checks 或仓库设置已经配置。
- 分支保护、required checks、secrets、deploy key 和仓库设置的核对方式见 [GIT_GOVERNANCE](GIT_GOVERNANCE.md)；其实时状态以平台为准。

## quality workflow

| 项 | 政策 |
|---|---|
| 配置文件 | `.github/workflows/quality.yml` |
| 触发 | push 到 `main`、pull request、手动 `workflow_dispatch` |
| 权限 | `contents: read`、`issues: read`；均为只读，后者用于 PR tracking reconciliation 核验 issue |
| 运行环境 | `ubuntu-latest` + Python 3.11 |
| checkout | `actions/checkout@v4`，`fetch-depth: 0` |
| 并发 | 同一 workflow/ref 的新运行取消旧运行 |

`quality.yml` 不手工复制各检查命令；它只完成 checkout、Python 环境和 diff base 解析，然后调用 `skills/agents-md-authoring/scripts/check_prepush.py --mode ci`。该脚本是本地 pre-push 与 CI 共享的 quality gate 单一事实源；CI-only 差异（如 `--allow-https-remote origin`）必须显式传参。

质量检查至少包括：

1. Python 脚本和测试编译。
2. Markdown 本地链接。
3. 模板实例化链接。
4. 高置信度 secrets 扫描。
5. 文档权威来源 registry。
6. Git transport policy。
7. reference scripts 行为测试。
8. diff 范围内 commit messages。
9. diff whitespace。
10. 可解析 diff base 时的 AGENTS mutation guard。
11. `VERSION` SemVer 与 tag 一致性（tag 上下文）。
12. governance contract 结构与 required-files 双向防漂移。
13. PROJECT_STATUS 活状态语义（人工控制基线不得写入外部实时状态或过渡执行状态，且不得继续维护例行验证快照）。
14. 文档生命周期一致性（CR/D 状态枚举、待建决策交叉引用、D heading 唯一定义、D/CR 引用存在性、已采用 TEST_PLAN `T-xxxx` 编号唯一性；只查仓库内部可证明矛盾）。
15. governance contract evaluator test vectors 与 coverage example/负例行为（通过 reference scripts 行为测试执行）。
16. PR 侧 execution tracking reconciliation：仅在 pull_request 事件中执行 `check_pr_tracking.py`，核对显式 CR 引用、PR tracking 声明和 GitHub issue 状态之间的窄范围矛盾。

PR tracking reconciliation 是 CI-only/platform-only 检查，不加入本地 `check_prepush.py` 共享门禁：本地 pre-push 阶段通常还没有 PR body 或可核验的 PR 上下文。它不检查 commit message 格式，不写入 PR/issue，只输出 hard fail、needs-review、unavailable 和 GitHub annotations/job summary。API/token/network 持续 unavailable 时不直接 hard fail，但按 merge 流程是 agent 停止点。

## CI checkout HTTP(S) 例外

GitHub Actions `actions/checkout` 默认使用平台 token + HTTPS 在 runner 内做只读 Git fetch。用户已在 D-0008 明确批准该行为作为**仅限 GitHub-hosted CI checkout** 的例外。

边界：

- 例外只覆盖 CI runner 内只读 fetch。
- 不覆盖本机或 agent 的 clone/fetch/pull/push；这些仍默认 SSH-first。
- 不授权 HTTP(S) push/pull，不授权把 token 写入 remote URL。
- 如未来配置 deploy key/SSH secret 并改用 SSH checkout，应移除该例外。

## diff base 规则

- push 事件使用 `github.event.before` 作为 diff base。
- PR 事件拉取 base 分支后使用 `origin/<base>` 作为 diff base。
- 手动触发或无可用 base 时，commit message 检查退化为 HEAD 单提交检查，diff whitespace 与 mutation guard 可跳过；跳过不代表永久豁免。

## 失败处理

- CI 失败时优先修复根因，不用重试、缩小检查或修改门禁来掩盖失败。
- 修改 workflow、检查脚本契约或 mutation guard 行为属于实质变化，按仓库变更控制执行。
- 不能把“本地通过”写成“CI 通过”；两者证据来源不同。
