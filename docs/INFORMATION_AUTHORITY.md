# 信息权威来源

本文件定义本仓库关键事实的唯一权威位置。其他文档可以引用，不复制维护。

| 事实/事项 | 权威来源 | 其他地方允许内容 |
|---|---|---|
| 当前阶段、验证快照、未决事项 | `docs/PROJECT_STATUS.md` | 简短链接或引用 |
| 用户批准、项目决策、替代方案 | `docs/DECISIONS.md` | 摘要引用，不复制完整证据 |
| 作者身份、AI 署名、push/merge 权限、远端传输与凭据边界 | `docs/GIT_GOVERNANCE.md` | AGENTS 顶部即时摘要 |
| 许可证选择与分发合规决策 | `docs/DECISIONS.md`；未来 `LICENSE` | README 只引用，不单独解释 |
| commit message 规则 | `docs/COMMIT_MESSAGES.md` | AGENTS 简短原则 |
| skill 使用流程 | `skill/agents-md-authoring/SKILL.md` | README/PRD 概述 |
| 编写原则 | `skill/agents-md-authoring/references/principles.md` | 其他文档引用 |
| 必备文件清单 | `skill/agents-md-authoring/references/required-files.md` | 其他文档引用 |
| 共性问题 | `skill/agents-md-authoring/references/common-pitfalls.md` | PROJECT_DISCOVERY 可记录证据来源 |
| 分支并行与 open-main-PR 门禁原则 | `skill/agents-md-authoring/references/branching-and-pr-gates.md` | BRANCHING 模板和其他文档引用 |
| 本地 Git 身份显式确认与 SSH-first 远端传输原则 | `skill/agents-md-authoring/references/git-identity-and-remote-transport.md` | GIT_GOVERNANCE 模板和其他文档引用 |
| AGENTS 约束区 mutation 授权、分层与沉淀上升原则 | `skill/agents-md-authoring/references/agents-mutation-guard.md` | 模板和其他文档引用 |
| commit 规范细节 | `skill/agents-md-authoring/references/commit-messages.md` | 本仓库自身规则以 docs/COMMIT_MESSAGES 为准 |
| 仓库结构 | `docs/ARCHITECTURE.md` | README 简短说明 |
| 验证命令和环境 | `docs/DEVELOPMENT.md` | PROJECT_STATUS 只记录执行结果 |
| CI 触发、质量检查、checkout 例外与 CI/CD 边界 | `docs/CI_CD.md` | workflow 只放可执行配置；PROJECT_STATUS 不长期复制 CI 结果 |

## 维护规则

1. 新增事实类型时先指定权威来源。
2. 同一事实已在多处复制时，保留权威来源，其余改链接或删除。
3. 对机器解析字段使用固定枚举，不用近义词替代。
4. 本文件变化时同步检查 `docs/authority-registry.json`。
