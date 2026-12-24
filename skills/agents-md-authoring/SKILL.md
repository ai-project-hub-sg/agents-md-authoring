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

## 参考索引（按需读取，不要凭记忆套模板）

默认不预读全部；做到哪一步读哪一份：

- 原则与事实分类：`references/principles.md`；共性问题复盘：`references/common-pitfalls.md`
- 文件骨架决策：`references/required-files.md`（人类解释权威）+ `governance-contract.json`（v1 机器枚举权威）
- Git 身份/远端传输：`references/git-identity-and-remote-transport.md`；分支与 PR 门禁：`references/branching-and-pr-gates.md`；commit 规范：`references/commit-messages.md`
- 约束区 mutation 授权：`references/agents-mutation-guard.md`
- companion 消费契约语义：v1 `references/governance-contract.md`；v2 `references/governance-contract-v2.md`；迁移/兼容窗口 `references/governance-v1-v2-migration.md`
- git 身份治理 Profile：`references/profiles/git-identity-governance.md` + `profiles/git-identity-governance/profile.json`（项目 opt-in 后生效）
- 模板：`assets/`（根文件、状态、决策、Git 治理等）；检查脚本：`scripts/`

`scripts/` 分两层：**v1 协议一致性工具**（`evaluate/validate_governance_*` 与 test vectors）与**业务检查参考实现**（其余脚本——可复制可替换，项目化调整后等价实现同样满足治理要求；安装器同属参考实现性质）。v2 协议一致性工具位于 `contract/v2/`，不在 `scripts/`。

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

至少检查：现有 `AGENTS*.md`（含嵌套约束区标记）、README、docs 骨架、git 状态/历史/分支/远端与 open PR、CI 配置、本地身份指定方式与 SSH alias 高层事实、许可证一致性、包管理与构建测试入口、秘密材料痕迹、`docs/agent-rules/` 存在性。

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

按 `references/required-files.md` 选择核心必备、Git 协作必备、推荐与条件必备文件；机器枚举以 contract `core.docs-skeleton` 等治理项为准。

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

红线（不可省）：

- agent 创建仓库时必须让用户显式指定具体 `user.name`/`user.email`，不得静默继承全局身份；身份取值只以 git config 为权威，文档不复制取值。
- 远端 Git transport 默认 SSH-first；无可用 SSH 配置时不得静默 fallback 到 HTTP(S) remote；token 不得写入 remote URL。
- AI 署名、直接 push main 与否、合并方式，必须显式决策，不得采用 agent 自创的默认值。

细则（commit 结构、传输例外、分支并行、tracking issue 边界）按 `references/git-identity-and-remote-transport.md`、`references/branching-and-pr-gates.md`、`references/commit-messages.md` 执行；机器枚举见 contract 中 `git.*`/`branch.*` 治理项。

### 7. 机器化验证

按项目规模从 `scripts/` 参考实现选择检查臂并接入 CI/prepush：markdown 链接、文档地图完整性、stale phrase、secret scan、commit message 结构、git policy、branch ownership/freshness、open-main-PR gate、约束区 mutation guard、version 一致性、skill 仓库布局、PROJECT_STATUS 活状态语义等。各检查臂的语义与接入方式见对应脚本 docstring 与 references；治理要求的机器枚举权威是项目当前 protocol major 对应的 contract artifact，不是本清单。

复制 `scripts/` 中的通用脚本时必须项目化：路径、分支名、文档名、豁免规则都要按实际调整；不要保留不适用的硬编码。`scripts/validate_governance_coverage.py` 依赖同目录的 `evaluate_governance_contract.py`；CLI 入口还依赖同目录内部 `_console_output.py` 固定 stdout/stderr UTF-8 输出。复制时必须一起复制所需依赖，或显式项目化等效实现。v2 协议工具请从 `contract/v2/` 整体复制或引用，不与 v1 脚本混用。

### 8. companion/consumer 的 machine-readable contract

兼容窗口内 v1/v2 artifacts 并存，protocol major 选择不得硬编码：显式输入 > decision_log 协议决策 > 持久化 coverage 推导 > 默认 prefer-v2；完整发现、pin 与失败语义见 `references/governance-contract-v2.md` §2.2，迁移规则见 `references/governance-v1-v2-migration.md`。v1 legacy artifact 是根 `governance-contract.json`；v2 core artifact 是 `contract/v2/core.json`。两者同时 active，禁止把一者当另一者解析或静默 fallback。

v2 消费路径：

- 机器枚举权威是 `contract/v2/core.json`；语义权威是 `references/governance-contract-v2.md`；profile 语义与 manifest 分别见 `references/profiles/` 与 `profiles/`。
- consumer 逐项枚举 core obligations/capabilities/predicates 与项目 opt-in 的 profile manifest，不硬编码第二份治理清单。
- capability mapping 按 `project_custom` > `profile_default` > `core_default`；`decision_log` 无 core 默认，缺失时必须询问并记录。
- v2 coverage 是 consumer 必需互操作格式，包含 `protocol.major`、`selected_by`/`pin_ref`、capability mappings、opt-in profiles 与分维度 completion；schema/validator 在 `contract/v2/`。
- `contract/v2/evaluate.py`、`validate_core.py`、`validate_coverage.py` 与 `test-vectors.json` 是协议一致性工具；consumer 应原样使用或用 test vectors 自检等价实现。

v1 legacy 消费路径：

- contract 拥有机器枚举事实：治理项 ID、必备级别、适用条件、证据类型、资产清单。
- `references/required-files.md` 拥有人类可理解的解释与裁剪原则。两者冲突时标记冲突并走变更控制，不得自行选择。
- 谓词三态求值、unknown fail-closed、版本兼容规则、canonical hash、coverage artifact 和 companion 定位/失败语义见 `references/governance-contract.md`。
- `scripts/evaluate_governance_contract.py` 是协议参考求值器，只处理 hash、版本、`applies_when` 三态求值和逐项枚举；它不是完整 consumer，不扫描目标仓库或生成治理文档。
- `references/governance-contract-test-vectors.json` 是跨语言 test vectors；consumer 应用它自检三态逻辑、fail-closed 和 MINOR 新 item 自动枚举。
- `references/governance-coverage.schema.json` / `governance-coverage.example.json` / `scripts/validate_governance_coverage.py` 定义并验证 v1 推荐的 machine-readable coverage artifact；该推荐级表述只适用于 v1，不得外推到 v2。
- contract version 与本 skill 项目版本号（根 `VERSION`）相互独立：前者描述机器接口兼容性，后者描述产物演进。

本 skill 自用场景（直接为某个项目编写/审计 AGENTS）可以不解析 JSON，但治理项判断必须与适用 contract/required-files 一致；`scripts/validate_governance_contract.py` 负责 v1/required-files 双向防漂移，`contract/v2/validate_core.py` 负责 v2 artifact/profile 结构校验。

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
