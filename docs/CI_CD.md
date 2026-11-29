# CI/CD 政策

本文件是本仓库 CI 触发、质量检查和 CI/CD 边界的权威说明。实际可执行配置见 `.github/workflows/quality.yml`；GitHub Actions 的真实运行结果以 GitHub Actions 页面/API 为准，不写回仓库形成自指循环。

## 范围

- 当前只有 CI quality checks；没有 CD、部署、release 或发布流水线。
- CI 用于证明“这次 push/PR 触发的检查真实通过或失败”；不用于证明分支保护、required checks 或仓库设置已经配置。
- 分支保护、required checks、secrets、deploy key 和仓库设置的当前状态仍见 [GIT_GOVERNANCE](GIT_GOVERNANCE.md)。

## quality workflow

| 项 | 政策 |
|---|---|
| 配置文件 | `.github/workflows/quality.yml` |
| 触发 | push 到 `main`、pull request、手动 `workflow_dispatch` |
| 权限 | `contents: read` |
| 运行环境 | `ubuntu-latest` + Python 3.11 |
| checkout | `actions/checkout@v4`，`fetch-depth: 0` |
| 并发 | 同一 workflow/ref 的新运行取消旧运行 |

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
