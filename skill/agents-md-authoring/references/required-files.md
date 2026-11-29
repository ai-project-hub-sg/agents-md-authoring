# 必备文件与条件必备文件

本清单用于选择文档骨架。它不是要求所有项目堆同样多的文件；目标是保证每类反复出现的问题都有固定归属。

## A. 核心必备（长期维护项目原则上都需要）

| 文件 | 作用 | 缺失后的典型问题 |
|---|---|---|
| `AGENTS.md` | 稳定入口、硬约束、文档地图 | agent 不知道先读什么；规则散落聊天和记忆 |
| `README.md` | 面向人或新协作者的项目简介、快速入口 | 仓库外部读者无法理解项目 |
| `docs/PRD.md` | 产品/工具目标、用户、范围、非目标、验收 | 每次实现都重新争论“要不要做” |
| `docs/ARCHITECTURE.md` | 结构、模块边界、关键数据流 | 重构或新增功能时破坏边界 |
| `docs/DEVELOPMENT.md` | 环境、启动、格式化、lint、测试、构建命令 | 命令靠猜；验证口径不一致 |
| `docs/TEST_PLAN.md` | 测试策略、关键场景、证据要求 | 只有“跑过测试”而无风险覆盖说明 |
| `docs/PROJECT_DISCOVERY.md` | 调研事实、证据、待确认项、模板适用性 | 项目事实无法追溯，初始化决策像凭空出现 |
| `docs/PROJECT_STATUS.md` | 当前阶段、验证快照、批准状态、未决事项 | 易变状态污染 AGENTS 或彻底丢失 |
| `docs/DECISIONS.md` | 决策、批准证据、替代方案、回滚约束 | “谁批准的、批准了什么”无法回答 |

小项目可合并部分内容，但不能没有归属。例如很小的 skill 项目也可保留轻量 `PROJECT_STATUS.md` 和 `DECISIONS.md`。

## B. Git 协作必备（只要会提交/推送就需要）

| 文件 | 作用 | 缺失后的典型问题 |
|---|---|---|
| `docs/GIT_GOVERNANCE.md` | 作者身份显式确认、AI 署名、push/merge 权限、主分支保护、远端传输（SSH-first/HTTP 例外）与凭据边界 | 首次提交才临时确定身份；push 前才发现署名/作者问题；误推 main；HTTPS fallback/token-in-URL；远端状态不明 |
| `docs/COMMIT_MESSAGES.md` | commit type、语言、正文结构、验证记录、机器检查 | `update/fix/misc` 无信息量，后续无法回看 |

`AGENTS.md` 顶部只放这两个文档的关键硬约束摘要；细节不要复制到根文件。`scripts/check_git_policy.py` 是推荐复制的机器检查，用于验证 remote transport、SSH alias、token-in-URL 和可选 repo-local identity。

## C. 多文档或长期项目强烈推荐

| 文件 | 作用 | 何时需要 |
|---|---|---|
| `docs/INFORMATION_AUTHORITY.md` | 定义“事实/政策/状态/决策”的唯一权威位置 | 文档超过 5 份，或已经出现同一事实多处复制 |
| `docs/authority-registry.json` | 机器可读 registry，供脚本扫描 stale phrase/归属 | 需要 CI 强制文档一致性 |
| `scripts/check_doc_authority.py` | 检查文档地图完整性、过期短语、权威归属 | 多分支并行或长期维护 |

## D. 条件必备

### UI/产品项目

| 文件/目录 | 作用 |
|---|---|
| `docs/WIREFRAMES.md` 或等价粗图基线 | 低保真结构与页面范围 |
| `docs/DESIGN_SPEC.md` 或高保真基线 | 视觉、组件、响应式、状态 |
| `docs/PRODUCT_BASELINE.md` | Demo/产品基线，页面/需求/测试映射 |
| `docs/REVIEW_GUIDE.md` 或 `design/**/walkthrough.html` | 面向人工审核的逐项讲解、术语解释、边界情况和接受/拒绝后果 |
| `docs/changes/CR-*.md` | 已批准基线实质变化的变更控制 |

如果采用三阶段人工审核（粗图→高保真→Demo），AGENTS 只写原则和入口；当前批准状态写 PROJECT_STATUS/DECISIONS。审核材料不能只给图和术语；必须让非专业用户理解自己正在批准什么，必要时应提供 walkthrough、场景示例和接受/拒绝后果。

### CI/CD、发布、部署

| 文件 | 作用 |
|---|---|
| `docs/CI_CD.md` | CI 触发、必需检查、PR/push 分工、远端保护要求 |
| `docs/VERSIONING.md` | VERSION、tag、release、pre-release 策略 |
| `docs/DEPLOYMENT.md` | 部署环境、迁移、回滚、运行参数 |
| `scripts/check_version.py` | 版本/tag/changelog 一致性机器检查 |

注意：政策文件存在不代表远端 CI/分支保护已经配置；必须用 STATUS/DECISIONS 区分。

### AGENTS 约束治理与分层

| 文件 | 作用 |
|---|---|
| `docs/agent-rules/<domain>.md` | 逻辑领域规则文件；只能收紧根约束；多领域/多模块项目推荐（默认领域机制） |
| `scripts/check_agents_mutation.py` | AGENTS*.md 约束区变更必须附 DECISIONS D-xxxx 证据；guard 自身修改视同 mutation |

约束区标记（`<!-- CONSTRAINTS:BEGIN/END -->`）写入 `AGENTS.md` 模板；无标记的既有文件按全文件约束面保守处理。细节见 `references/agents-mutation-guard.md`。

### 多分支并行开发

| 文件 | 作用 |
|---|---|
| `docs/BRANCHING.md` | 分支生命周期、合并策略、清理规则、集成窗口 |
| `docs/branch-ownership.json` | 文件/目录所有权登记，防止多个分支冲突 |
| `docs/INTEGRATION_QUEUE.md` 或纳入 PROJECT_STATUS | 集成顺序、冲突风险、合并后清理 |
| `scripts/check_branch_ownership.py` | 机器检查 ownership、冲突和 `origin/main` freshness |
| `scripts/check_main_pr_gate.py` | 查询 open PR；存在其他 base 为 main 的 open PR 时阻止 feature 继续推进 |

### 许可证与分发合规

| 文件 | 作用 |
|---|---|
| `LICENSE` / `COPYING` | 公开、分发或第三方复用时明确许可证 |
| `docs/DECISIONS.md` 中的许可证决策 | 记录 why、only/or-later 等关键选择和用户批准证据 |
| README / package metadata 许可证字段 | 与 LICENSE 保持一致，避免多处声明冲突 |

纯私有、一次性或不分发项目可以标记不适用；一旦准备公开、发布或给他人复用，就不能继续缺失。

### 安全敏感或有凭据/外部服务

| 文件 | 作用 |
|---|---|
| `SECURITY.md` 或 `docs/THREAT_MODEL.md` | 资产、信任边界、敏感数据处理、泄漏响应 |
| `scripts/check_secrets.py` | secrets/私钥/token 模式扫描 |
| `.gitignore` / `docs/GITIGNORE_POLICY.md` | 生成物、秘密材料、本地环境文件不入库 |

如果项目只是纯文档且确无凭据，可标记不适用，但要写明理由。

## E. 裁剪规则

裁剪不是省略，而是显式决策：

```markdown
| 文件/机制 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| docs/WIREFRAMES.md | 不适用 | 无产品 UI | 增加 UI 时 |
| docs/DEPLOYMENT.md | 不适用 | 本地工具无部署 | 出现远端服务时 |
```

## F. 最小可行骨架

对于非常小的一次性工具，最低也不要低于：

```text
AGENTS.md
README.md
docs/PROJECT_STATUS.md
docs/DECISIONS.md
docs/GIT_GOVERNANCE.md
docs/COMMIT_MESSAGES.md
```

如果项目预期会被多次维护，再补 PRD/ARCHITECTURE/DEVELOPMENT/TEST_PLAN/PROJECT_DISCOVERY。
