---
name: agents-md-authoring
description: 当需要为新项目编写、为既有项目审计/重构/维护根目录 AGENTS.md 时使用。目标是把 AGENTS.md 写成稳定、可续接、可验证的项目操作入口：稳定规则与易变状态分离、事实单一权威来源、文档地图明确读写归属、Git/commit/CI/CD/分支/秘密信息/审批/变更控制有固定归属，并用脚本或 CI 尽量机器强制，避免每个项目反复遗漏同类治理问题。
license: LGPL-2.1-only
compatibility: 核心 Markdown 指导宿主中立；scripts 需要 Python 3.10+ 标准库环境，仓库检查还需要 git。
metadata:
  version: 0.1.0-dev
---

# AGENTS.md Authoring

目的：帮助 agent 为项目编写或重构一份**长期可用**的根目录 `AGENTS.md`，而不是复制一份看似完整但很快过期的模板。

核心判断：

> `AGENTS.md` 是项目入口和稳定工作约束，不是项目日记、状态板、完整开发手册、PRD 副本或所有规则的垃圾桶。

## 何时使用

使用本 skill 的场景：

- 新项目初始化，需要创建 `AGENTS.md` 与基础文档骨架。
- 既有项目的 `AGENTS.md` 过厚、过期、缺入口、互相矛盾，需审计或重构。
- 用户要求沉淀“以后每个项目都不要反复遗漏”的治理约束。
- 需要设计 commit message、Git 署名/作者身份、分支保护、CI/CD、版本控制、文档归属等规则。

不适用：只修一个小 bug 且不涉及工作规则；或用户只要方案讨论而明确不要修改文件。

## 必读参考

按任务需要读取本 skill 目录下资料，不要凭记忆套模板：

- `references/principles.md`：核心原则与事实分类方法。
- `references/required-files.md`：必备/条件必备文件清单（人类解释权威）。
- `references/governance-contract.md` + `governance-contract.json`：机器可读治理契约（机器枚举权威）与消费规则。
- `references/common-pitfalls.md`：从多个项目复盘出的共性问题。
- `references/commit-messages.md`：中文 commit message 规范。
- `references/git-identity-and-remote-transport.md`：本地仓库显式身份、SSH-first 远端传输、SSH alias 检查和 HTTPS API/PR 边界。
- `references/branching-and-pr-gates.md`：多分支并行、feature freshness 与 open-main-PR 门禁。
- `references/agents-mutation-guard.md`：AGENTS 约束区 mutation 授权标准、沉淀上升机制与分层模型。
- `assets/AGENTS.template.md`：根文件骨架。
- `assets/` 其他模板：状态、决策、Git 治理、commit 规范、分支治理、审核讲解、领域规则、authority registry。
- `scripts/`：可复制的通用检查脚本。

## 不可违反的原则

1. **先读项目事实，再写规则。** 必须读取现有 `AGENTS.md`、README、docs、Git 历史、构建/测试配置和目录结构；不能凭空编造技术栈、批准状态或命令。
2. **保留已有有效规则。** 审计/重构不是整文件覆盖；用户已有硬约束、署名/身份政策和项目特有禁令必须保留或迁移到正确归属。
3. **稳定规则与易变状态分离。** 长期基线、未决事项、事故记录和外部事实索引写入 `docs/PROJECT_STATUS.md` 或项目既有状态文档；执行状态、worktree、远端和 CI 实时事实不写入 `AGENTS.md`，需要时现场查询。
4. **一条事实只有一个权威来源。** `AGENTS.md` 放文档地图和必要原则；细节放专门文档，其他地方引用而非复制。
5. **机器能检查的就不要只靠自觉。** 文档地图完整性、commit 结构、秘密扫描、状态禁词、分支 ownership、版本一致性等，应尽量提供脚本/CI 检查。
6. **不虚构。** 文件存在、自评通过、沉默、超时、模板写着、磁盘上存在角色/CI/命令，都不等于已批准、已配置或已验证。
7. **适配项目规模。** 不强制所有项目使用重型治理；但必须明确哪些文件/阶段不适用及理由，不能静默缺失。
8. **commit 是项目记忆。** 默认中文摘要和正文，type 前缀英文机器可读；正文必须写清为什么、改了什么、边界/影响、验证。

## 标准工作流程

### 1. 判定任务类型

先判断本任务是哪类：

- **初始化**：新项目或尚无有效 `AGENTS.md`。
- **审计**：只诊断问题，不立即重写。
- **重构**：保留有效规则，迁移状态/细节，重写入口结构。
- **维护**：项目规则已有基线，只更新有证据变化的部分。

用户只问建议时，先给方案，不修改文件。

### 2. 收集事实

至少检查：

- 现有 `AGENTS.md`、`AGENTS.override.md`、README、CONTRIBUTING、SECURITY。
- `docs/` 中的 PRD、架构、开发、测试、状态、决策、部署文档。
- `git status`、最近提交、分支、远程、open PR 状态、`.gitignore`、`.gitattributes`、CI 配置。
- 本地仓库 `user.name`/`user.email` 是否经用户显式指定；remote URL 使用 SSH 还是 HTTP(S)；OpenSSH config 中可确认的 `Host` alias（只记录高层事实，不复制私钥路径/内容）。
- `LICENSE`、README 许可证声明、包管理 metadata 中的许可证字段是否一致。
- 包管理文件、锁文件、入口、测试、构建、部署文件。
- 是否有 UI、数据库、秘密材料、多分支并行、远端协作、发布需求。
- `AGENTS*.md`（含嵌套）是否已有约束区标记；`docs/agent-rules/` 是否存在领域规则。

输出或内部记录要区分：**事实 / 推断 / 建议 / 待确认**。不读取或复制 `.env`、token、私钥等秘密值。

### 3. 给事实分类并指定权威来源

把每条信息归入以下类型：

| 类型 | 例子 | 权威位置 |
|---|---|---|
| 稳定项目事实 | 目标、用户、非目标、技术边界 | PRD / PROJECT_DISCOVERY / ARCHITECTURE |
| 稳定工作约束 | 安全红线、Git 原则、变更控制、审批原则 | AGENTS.md + 专门治理文档 |
| 易变但仓库控制的状态 | 长期基线、未决事项、事故记录、外部事实索引 | `docs/PROJECT_STATUS.md` |
| 决策证据 | 批准内容、替代方案、决策理由 | `docs/DECISIONS.md` |
| 操作细节 | 环境、命令、开发流程 | `docs/DEVELOPMENT.md` |
| 政策 | commit、CI/CD、分支、版本、gitignore、秘密边界 | 对应专门文档 |
| 可执行配置 | workflow、`.gitignore`、registry、脚本 | 对应实际文件 |
| 运行结果 | commit/PR/CI 验证证据、远端状态 | commit 前验证写 commit message，PR 级验证写 PR body，CI/远端等外部可变事实的权威在仓库外，只写查询入口，需要时现场查询，不把当前值写回仓库 |

如果发现同一事实有多份副本，指定一个权威来源，其余改成链接或删除。

### 4. 选择文件骨架

按 `references/required-files.md` 选择：

- **核心必备**：`AGENTS.md`、`README.md`、`docs/PRD.md`、`docs/ARCHITECTURE.md`、`docs/DEVELOPMENT.md`、`docs/TEST_PLAN.md`、`docs/PROJECT_DISCOVERY.md`、`docs/PROJECT_STATUS.md`、`docs/DECISIONS.md`。
- **Git 协作必备**：`docs/GIT_GOVERNANCE.md`、`docs/COMMIT_MESSAGES.md`。
- **多文档/长期项目推荐**：`docs/INFORMATION_AUTHORITY.md`、`docs/authority-registry.json`。
- **条件必备**：CI/CD、版本、分支 ownership/open-main-PR gate、威胁模型、部署、许可证、UI 线框/高保真/Demo 基线、CR 目录等。

小项目可以裁剪，但必须在 `AGENTS.md` 或状态文档说明：哪些不适用、为什么、何时需要补。

### 5. 编写或重构 AGENTS.md

使用 `assets/AGENTS.template.md` 作为骨架，但必须替换为项目事实；不要直接复制模板当成果。

根文件至少包含：

1. **顶部即时硬约束**：AI 署名、贡献者身份、主分支保护、秘密信息等必须第一时间看到的政策摘要。详细内容链接到专门文档。硬约束与核心不变量、授权边界必须放在 `<!-- CONSTRAINTS:BEGIN/END -->` 约束区内；约束区禁止写任何含"当前"的状态。
2. **最低阅读顺序**：先读状态文档，再按任务读专门文档。
3. **项目事实摘要**：目标、类型、技术形态、关键目录、非目标。
4. **文档地图**：什么内容去哪里读，改了什么写到哪里。
5. **核心不变量**：安全、真实性、权限边界、禁止事项。
6. **Git 与 commit 原则**：分支、提交语言/结构、push/merge 授权边界。
7. **验证原则**：真实命令在 DEVELOPMENT；commit/PR/CI 验证证据分别在 commit message、PR body 和 Checks；AGENTS 不维护易过期结果。
8. **变更控制**：已批准基线的实质变化走 CR。
9. **Definition of Done / Review Packet**。

根文件不应包含：

- 当前阶段表、最近验证结果、开放事项清单。
- 大段逐字命令清单、完整 PRD、完整威胁模型、完整 CI/CD 规范。
- “当前运行时有什么角色”这类易变事实；如确属长期人工控制事实，应放 PROJECT_STATUS 基线/未决问题，否则现场查询或写 tracking issue。
- 未核实的技术栈、CI 状态、批准状态。

### 6. 补齐 Git 与 commit 治理

即使项目很小，也要明确：

- 本地允许作者身份：agent 创建仓库时必须让用户显式指定具体 `user.name`/`user.email`，发现其他作者怎么办。
- 远端 Git transport：clone/fetch/pull/push 默认 SSH-first；设置远端前检查 OpenSSH `Host` alias；无可用 SSH 时不得静默 fallback 到 HTTP(S)，HTTP(S) 只能是显式记录的例外。
- token + HTTPS 的边界：PR/API/release 等非 Git transport 操作如获授权可用；不得把 token、密码或敏感 userinfo 写入 remote URL。
- AI 署名是允许、剥离还是每次询问。
- 是否禁止直接 push `main`；若禁止，PR/CI 门禁是什么。
- commit type、语言、正文信息密度、验证记录要求。
- merge commit、PR squash/rebase 等合并方式，以及 merge commit message 与 GitHub merge 身份是否例外。
- 多分支并行时，`origin/main` freshness、文件 ownership、integration queue、open-main-PR gate 和 merged branch cleanup 如何执行。
- CR proposal/大型跨会话工作是否使用 execution tracking issue；若使用，标题前缀、CR `执行追踪` 字段、commit/PR 组合引用、closeout 和中断恢复边界是什么。

默认采用 `references/commit-messages.md` 的中文规范，除非项目已有明确且一致的约定。不要把 commit 规范只写“Conventional Commits 英文”就结束；那不足以支持后续回看。

### 7. 机器化验证

按项目规模选择检查：

- Markdown 本地链接检查。
- 文档地图完整性：每个 `.md` 是否登记，登记项是否存在。
- stale phrase 扫描：状态词句是否出现在非权威文档。
- secret scan。
- commit message 结构检查。
- git policy：remote transport SSH-first、SSH alias、token-in-URL、URL rewrite 与可选 repo-local identity 检查。
- branch ownership、feature freshness、integration queue 检查。
- open-main-PR gate：存在其他 base 为 main 的 open PR 时阻止 feature 继续推进。
- AGENTS 约束区 mutation guard：约束区变更必须附 DECISIONS 中的 D-xxxx 用户批准证据。
- version/tag 一致性检查。
- skill 源仓库布局检查：项目产出/分发 agent skill 时，用 `scripts/check_skill_repo_layout.py` 机械扫描分发侧 `SKILL.md` 容器命名（必须复数 `skills/`）；规范权威见 `references/required-files.md`「skill 源仓库布局」。
- PROJECT_STATUS 活状态语义检查：人工控制基线不得写入 CI/远端等外部实时状态或过渡执行状态，且不得继续维护例行验证快照（`scripts/check_project_status.py`）；需要外部事实时用 `scripts/check_external_status.py` 或 `scripts/report_project_status.py` 现场只读查询。
- 使用本 skill 作为 companion 时，运行 `scripts/validate_governance_contract.py` 确认 contract 与 required-files 未漂移；用 `scripts/evaluate_governance_contract.py` 和 `references/governance-contract-test-vectors.json` 核对 consumer 协议求值；用 `scripts/validate_governance_coverage.py` 核对 coverage artifact。

复制 `scripts/` 中的通用脚本时必须项目化：路径、分支名、文档名、豁免规则都要按实际调整；不要保留不适用的硬编码。`validate_governance_coverage.py` 依赖同目录的 `evaluate_governance_contract.py`；CLI 入口还依赖同目录内部 `_console_output.py` 固定 stdout/stderr UTF-8 输出。复制时必须一起复制所需依赖，或显式项目化等效实现。

### 8. companion/consumer 的 machine-readable contract

当其他 skill 把本 skill 作为治理依赖（companion）消费时，不得硬编码第二份治理清单；必须读取本 skill 根目录的 `governance-contract.json` 并逐项枚举：

- contract 拥有机器枚举事实：治理项 ID、必备级别、适用条件、证据类型、资产清单。
- `references/required-files.md` 拥有人类可理解的解释与裁剪原则。两者冲突时标记冲突并走变更控制，不得自行选择。
- 谓词三态求值、unknown fail-closed、版本兼容规则、canonical hash、coverage artifact 和 companion 定位/失败语义见 `references/governance-contract.md`。
- `scripts/evaluate_governance_contract.py` 是协议参考求值器，只处理 hash、版本、`applies_when` 三态求值和逐项枚举；它不是完整 consumer，不扫描目标仓库或生成治理文档。
- `references/governance-contract-test-vectors.json` 是跨语言 test vectors；consumer 应用它自检三态逻辑、fail-closed 和 MINOR 新 item 自动枚举。
- `references/governance-coverage.schema.json` / `governance-coverage.example.json` / `scripts/validate_governance_coverage.py` 定义并验证推荐的 machine-readable coverage artifact；v1.x 中它是推荐而非强制格式。
- contract version 与本 skill 项目版本号（根 `VERSION`）相互独立：前者描述机器接口兼容性，后者描述产物演进。

本 skill 自用场景（直接为某个项目编写/审计 AGENTS）可以不解析 JSON，但治理项判断必须与 contract/required-files 一致；`scripts/validate_governance_contract.py` 负责双向防漂移。

### 9. 交付审核包

结束时输出一页以内 Review Packet：

1. 完成内容和产物入口。
2. 已验证结果和置信度；未运行的检查明确说明。
3. 至多三项必须人工决定的问题。
4. 风险和未完成事项。
5. 当前停在哪个审核门，通过后允许做什么。

如果任务是审计，不要顺手重写；如果任务是重构，不要擅自开始产品实现、push、发布或远端配置。

## 常见失败模式

遇到以下情况必须纠正，不要照搬：

- `AGENTS.md` 里写“当前阶段/验证通过/未决事项”，导致每轮都要改根文件。
- 多处复制同一事实，后来只改一处造成文档失步。
- 写了 CI/CD policy，却暗示 CI 已配置或已通过。
- 只写 `Conventional Commits 英文`，没有正文信息密度和验证记录要求。
- 只在 push 时才第一次考虑 AI 署名和作者身份。
- agent 创建仓库后静默继承全局 `user.name`/`user.email`，或未检查 SSH alias 就默认使用 HTTPS remote。
- 主分支保护、CI 触发范围、合并后分支清理没有规则。
- 长期 feature 分支互相冲突，main 成为影子分支。
- 存在目标是 main 的未合并 PR 时仍继续 feature 开发，导致规则/需求变化在半空击穿分支基线。
- 把"修正""按规范处理"等模糊指令当成修改 AGENTS 既有约束的授权，静默改写约束自己的规则。
- agent 自创的治理默认值（如"每次单独询问"）未经用户选择就以既定政策姿态写入 AGENTS.md。
- 把 `.gitignore` 具体规则或 CI 细节写死在 AGENTS，而不是放入专门政策/配置文件。
- 把秘密扫描、威胁模型、真实凭据边界遗漏，直到 secrets 已进入测试或文档。
- 机器解析字段使用自然语言近义词，导致 hook/脚本无法识别。
- 小项目因为“简单”完全没有状态、决策、Git 治理和 commit 规范。

详细案例见 `references/common-pitfalls.md`。
