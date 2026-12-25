# 信息权威来源

本文件定义本仓库关键事实的唯一权威位置。其他文档可以引用，不复制维护。

| 事实/事项 | 权威来源 | 其他地方允许内容 |
|---|---|---|
| 状态使用规则、长期人工控制基线、外部事实索引、未决事项和事故记录 | `docs/PROJECT_STATUS.md` | 简短链接或引用；不复制执行进度或验证流水 |
| 用户批准、项目决策、替代方案 | `docs/DECISIONS.md` | 摘要引用，不复制完整证据 |
| 作者身份、AI 署名、push/merge 权限、远端传输与凭据边界 | `docs/GIT_GOVERNANCE.md` | AGENTS 顶部即时摘要 |
| 身份名单（roster）身份条目实体 | `governance/identity-roster.jsonl`（数据权威，位置登记于 `docs/authority-registry.json`）；roster 语义与 mutation policy 的政策权威为 `docs/GIT_GOVERNANCE.md` 身份名单节 | 任何文档不复制身份取值与文件路径；约束区只承载行为红线语义 |
| GitHub issue/PR/merge/push/pull/fetch 的操作顺序、通道选择、项目身份绑定与凭据使用 | `docs/GITHUB_OPERATIONS.md` | 其他文档引用；政策细节仍归 GIT_GOVERNANCE/COLLABORATION/CI_CD |
| execution tracking issue 时点制度、CR `执行追踪` 字段、commit/PR 引用、中断恢复、closeout 与缺失 reconciliation 边界 | `docs/COLLABORATION.md` | GITHUB_OPERATIONS 只写操作顺序/通道/凭据；GIT_GOVERNANCE 只引用 merge/closeout 政策 |
| 许可证文本与选择/批准证据 | `LICENSE`（法律文本）；`docs/DECISIONS.md`（选择理由与批准证据） | README 只引用，不单独解释 |
| commit message 规则 | `docs/COMMIT_MESSAGES.md` | AGENTS 简短原则 |
| skill 使用流程 | `skills/agents-md-authoring/SKILL.md` | README/PRD 概述 |
| 编写原则 | `skills/agents-md-authoring/references/principles.md` | 其他文档引用 |
| 必备文件清单 | `skills/agents-md-authoring/references/required-files.md` | 其他文档引用 |
| 共性问题 | `skills/agents-md-authoring/references/common-pitfalls.md` | PROJECT_DISCOVERY 可记录证据来源 |
| 分支并行与 open-main-PR 门禁原则 | `skills/agents-md-authoring/references/branching-and-pr-gates.md` | BRANCHING 模板和其他文档引用 |
| 本地 Git 身份显式确认与 SSH-first 远端传输原则 | `skills/agents-md-authoring/references/git-identity-and-remote-transport.md` | GIT_GOVERNANCE 模板和其他文档引用 |
| AGENTS 约束区 mutation 授权、分层与沉淀上升原则 | `skills/agents-md-authoring/references/agents-mutation-guard.md` | 模板和其他文档引用 |
| commit 规范细节 | `skills/agents-md-authoring/references/commit-messages.md` | 本仓库自身规则以 docs/COMMIT_MESSAGES 为准 |
| 仓库结构 | `docs/ARCHITECTURE.md` | README 简短说明 |
| 验证命令和环境 | `docs/DEVELOPMENT.md` | commit 前验证写 commit message，PR 级验证写 PR body；PROJECT_STATUS 不记录例行执行结果 |
| CI 触发、质量检查、checkout 例外与 CI/CD 边界 | `docs/CI_CD.md` | workflow 只放可执行配置；PROJECT_STATUS 不长期复制 CI 结果 |
| 版本号、tag、release 流程 | `docs/VERSIONING.md` + 根 `VERSION` + `CHANGELOG.md` | 其他文档引用；release/专项验证证据放对应 release issue/PR/验收材料 |
| v1 机器可读治理契约（companion legacy 接口） | `skills/agents-md-authoring/governance-contract.json` + `references/governance-contract.md` | 人类解释以 required-files.md 为准；双向防漂移由校验脚本强制；v2 见下行 contract v2 权威 |
| v1 coverage artifact schema/example、v1 contract evaluator test vectors | `skills/agents-md-authoring/references/governance-coverage.schema.json`、`governance-coverage.example.json`、`governance-contract-test-vectors.json` | 其他文档只引用用途；机器结构/向量不在 Markdown 中复制第二份；v2 对应权威在 `contract/v2/` |
| contract v2 框架语义与 active core 协议 | `skills/agents-md-authoring/references/governance-contract-v2.md` + `skills/agents-md-authoring/contract/v2/core.json` | 其他文档只引用其存在、active 状态与入口；不复制协议细节 |
| v1→v2 迁移设计与兼容窗口规则 | `skills/agents-md-authoring/references/governance-v1-v2-migration.md` | 同上 |
| git 身份治理 Profile 语义 | `skills/agents-md-authoring/references/profiles/git-identity-governance.md` + `skills/agents-md-authoring/profiles/git-identity-governance/profile.json` | 其他文档可说明 opt-in 前提与入口；不复制 Profile 义务细节 |
| skill 安装来源政策 | `docs/DEVELOPMENT.md` | runtime 实际链接状态是外部事实，需要时现场检查 |
| 外部可变事实（CI 结果、远端 SHA、分支保护、open PR、runtime 状态） | 仓库外部系统（GitHub Actions/Checks、`git ls-remote`、平台 API、本机现场检查） | 仓库内只写查询入口、政策和带时间戳的历史观察；禁止写“当前值” |


## 非权威临时与保留输入区域

`inbox/` 与 `retained-inputs/` 不是权威文档目录，也不进入上方权威表。二者政策如下：

1. `inbox/` 是纯本地临时工作区，永远不得进入 git 追踪、main 或任何分支 commit；根 `.gitignore` 必须忽略它，并禁止 `git add -f inbox/...`。
2. inbox artifact 必须带 metadata：性质、状态、创建时间、最近复核时间、复核截止、来源/委托、吸收目标；状态枚举为 `待吸收/吸收中/待归档/待删除`。`待归档` 还必须写归档原因和拟归档路径。
3. inbox 复核截止不得超过最近复核时间后 48 小时；过期 checker fail 并触发人工 review。机器不得自动删除、归档或顺延。
4. `retained-inputs/` 只用于少数经用户明确授权、需要进入 git 历史或被多个工作区依赖的重要输入材料。每项保留必须覆盖具体文件、原因和目标路径；授权证据权威在用户明确表达、tracking issue comment 或 PR 评论。
5. retained input artifact 是被保留的证据/输入，不是批准证据、决策权威或长期事实权威。CR/DECISIONS/PROJECT_DISCOVERY 等权威 artifact 必须自包含。
6. 完全吸收且无保留价值的 inbox 文件状态改为 `待删除`；删除需要用户明确授权。需要保留的 inbox 文件状态改为 `待归档`；移入 `retained-inputs/` 需要用户明确授权。
7. retained-inputs 文件默认视为不可变历史材料；实质改写需要用户明确授权。
8. 详细机器边界由 `check_doc_lifecycle.py --inbox-dir/--retained-inputs-dir` 执行；这些目录不参与权威 phrase 扫描和 docs CR/D 引用存在性扫描，但不豁免 Markdown links、secrets、whitespace 等基础检查。

## 维护规则

1. 新增事实类型时先指定权威来源。
2. 同一事实已在多处复制时，保留权威来源，其余改链接或删除。
3. 对机器解析字段使用固定枚举，不用近义词替代。
4. 本文件变化时同步检查 `docs/authority-registry.json`。

| 已解决问题归档 | [RESOLVED_QUESTIONS](RESOLVED_QUESTIONS.md) | 解决后从 PROJECT_STATUS 迁移，记录 CR/D/issue 回溯证据 |
