# Governance Contract v2 设计：四层对象、capability/mapping、Profile 框架与 normativity

> **生效状态**：本文件是 contract v2 的语义权威（spec prose）。生效状态不由本文声明，而由 machine artifact 的位置表达：artifact 位于 `<skill-root>/contract/v2/` 即 active；artifact 未落稿或仍处仓库根 `contract-draft/` 即未生效，此时本文件内容不得作为现行义务执行。

## 权威边界

| 内容 | 权威来源 |
|---|---|
| v1 世代协议语义（其生效状态以该文件自身声明为准） | `references/governance-contract.md` + `governance-contract.json` |
| v2 设计语义（四层对象、schema 骨架、capability/mapping、Profile 框架、normativity、兼容规则） | 本文件 |
| v1→v2 迁移路径、15 项处置矩阵、consumer 迁移步骤 | `references/governance-v1-v2-migration.md` |
| 首个 Profile 设计 | `references/profiles/git-identity-governance.md` |

同一事实不得在多份设计文档重复维护；冲突时标记冲突并走变更控制。

## 1. 四层对象模型

<!-- normativity: normative -->

v2 将以下四层对象显式分离。每一层只拥有表中列出的权力；越层拥有即层泄漏。

| 层 | 对象 | 拥有什么 | 不拥有什么 |
|---|---|---|---|
| 0 | AGENTS.md 生态格式（外部） | agent 入口文件的存在性约定 | 不由本 contract 所有，仅引用 |
| 1 | core protocol（`core.json` + 本规格） | 语义 obligation/capability、core predicates、coverage/conformance 语义、版本兼容与 fail-closed 规则 | 精确项目文件名（除生态级默认外）、脚本路径、commit 语言、传输方式细节、分支门禁强度、CR 编号格式 |
| 2 | named profile（独立 artifact） | 对 core 的 narrowing、capability 默认 mapping 补全、profile-specific predicates/obligations、可选资产描述符 | 与 core 冲突的规则；对未 opt-in 项目的任何义务 |
| 3 | implementation tool（companion/hook/checker/CI） | 扫描、拦截、报告、编排 | 协议语义最终裁判权；对未声明 profile 的执法标准 |
| 4 | project instance（目标项目） | opt-in 选择、capability mapping 定制、例外/豁免批准、实际配置取值 | 复制整份 core/profile 规则正文 |

层间规则：

1. profile 可以 narrowing core（在 core 要求的语义义务上增加更严细则），不得放宽或 contradict core。例：core 要求 commit 治理有显式决策，profile 才可进一步要求中文摘要、72 显示列。
2. implementation tool 的判定语义来自 core/profile 文本；tool 自身文档不是协议权威。tool 可以比协议更严格（作为项目选择），但不得自称代表协议。
3. project instance 的取值（身份、路径选择、例外）是项目数据，不回流进 core/profile 文本。
4. core 不知道 profile 的存在；profile 必须声明兼容的 core MAJOR。

## 2. 物理布局与发现协议

<!-- normativity: normative -->

### 2.1 并存布局

v1 的教训：扁平固定路径 `governance-contract.json` 没有并存空间，任何 MAJOR 升级都只能覆盖。v2 使用按 MAJOR 版本分区的目录命名空间：

```text
<skill-root>/
  governance-contract.json            # v1.x legacy artifact——兼容窗口内保持 active，不被覆盖
  contract/
    v2/
      core.json                       # v2 core contract——机器权威与 hash 对象
      core.schema.json                # core.json 的 JSON Schema
      coverage.schema.json            # v2 coverage artifact 的 JSON Schema
      test-vectors.json               # 跨语言协议测试向量
      evaluate.py                     # 零依赖 reference evaluator（协议一致性工具）
      validate_core.py                # core artifact 一致性校验
      validate_coverage.py            # coverage artifact 校验
  profiles/
    <profile-id>/
      profile.json                    # profile manifest——机器权威与 hash 对象
```

补充规则：

1. 目录段 `v2` 字面即 MAJOR 版本号；未来 v3 使用 `contract/v3/`，不需要重新设计布局。
2. profile 不嵌套在 core MAJOR 目录下：profile 是独立版本化 artifact，可在多个 core MAJOR 上声明兼容，位置必须稳定。profile 的兼容关系由 manifest 内 `compatible_core_majors` 表达，不靠路径表达。
3. 协议一致性工具（evaluator/validators/test vectors）是协议层的验钞机，随协议 artifact 同居 `contract/v2/`；业务检查参考实现不在此目录，其归属与迁移见迁移设计文档。
4. draft 期 artifact 落稿于仓库根 `contract-draft/v2/`（skill-root 分发树之外，理由见第 2.2 节），目录结构与上表镜像，activation 时整体移入 `<skill-root>/contract/v2/`。
5. 本设计只固定以上布局；具体文件名在 CR-0038 实施阶段可按本表落稿，但目录结构（`contract/v<major>/`、`profiles/<id>/`）与职责划分不得偏离。

### 2.2 draft/active 状态表达与 consumer 发现协议

**draft/active 由位置表达，不由文件内容或存在性表达。**

1. draft 状态的 v2 机器 artifact 落稿于**仓库根** `contract-draft/v2/`——刻意在 skill-root 分发树之外：draft artifact 不随 copy/link 安装分发到下游，物理隔离而非仅靠散文声明（A12 决策）。该路径对发现协议**不可见**：consumer 在常规发现中不得探测它；其存在不产生任何消费信号。
2. activation = 把 artifact 从仓库根 `contract-draft/v2/` 移动进 `<skill-root>/contract/v2/`。**activation 只含这一步位置移动，不改任何 artifact 或 prose 字节**——这是 hash 证据链真实成立的前提，配套规则是：prose 首行 `artifact-status` 标记是 Phase 2a 设计评审期的临时装置，在 CR-0038 实施阶段落稿 artifact 的**同一提交中移除**；此后 prose 与 artifact 字节冻结，Phase 2c dogfooding 验证的字节即最终字节，`git mv` 不改字节，故 draft 期验证过的 canonical hash 与 `spec_document.sha256` 配对在 activation 后完整有效。activation 之外的伴随动作（SKILL.md 路由接入、`governance-contract.md` 边界小节改写）是仓库文档 wiring，不属于 artifact 变更，权威定义以本节为准，其他文档引用不重述。
3. draft 期的 consumer 验证（dogfooding）通过既有「显式路径输入」机制进行：调用方显式把 consumer 指向 `contract-draft/v2/core.json`，视同显式指定 artifact，按同等 version/hash 规则审核。这不是发现，不适用下方的默认选择规则。**机器解析规则**：由于 draft artifact 在 skill-root 之外，而 `spec_document.path` 等路径相对 skill-root 解析，dogfooding 的显式输入必须**成对提供** artifact 路径与 skill-root 路径；consumer 不得从 artifact 位置反推 skill-root。activation 后 artifact 位于 skill-root 内，该成对要求不再必要（skill-root 即 artifact 的上溯根）。
4. **profile 没有独立 activation 生命周期，这是刻意设计而非遗漏**：core 需要 draft/active 门禁是因为 prefer-v2 默认值会使存量项目被动消费它；profile 只在项目显式 opt-in 后被消费，opt-in 证据链本身就是门禁——`profiles/<id>/` 下 manifest 落稿即「可供 opt-in」，不存在被动消费面。v2 activation 之前 profile 物理上可被落稿但无 consumer 能消费（发现协议从 core 进入），因此 core 的位置门禁顺带覆盖了整个 profile 层。profile manifest/prose 的字节冻结规则与 core 相同：首行标记在 implementation 落稿时移除。

companion 定位沿用 v1 最低协议（显式输入 > 环境变量 > 宿主查找；多候选 fail closed；禁止 vendored 静默 fallback）。定位到 skill-root 后的 protocol major 选择，按以下优先级：

1. **调用方/用户当次显式输入**最高优先——显式指定 v1 或 v2 时从其指定。
2. **decision_log 中的协议版本决策**次优——项目自己的持久事实权威在 decision_log，不在 consumer 生成物；存在 protocol major 决策记录即从其记录。
3. **持久化 coverage 推导 pin**再次之——读取 `protocol.major`；该字段缺失时回退读 `companion.contract_version` 的主版本号（v1 生成的 coverage 没有 `protocol` 字段，但其 `companion.contract_version` 恒以 `1.` 开头，天然 pin 到 1）。coverage 是 consumer 生成物、可丢弃可误生成，因此它只提供操作默认值：coverage 推导 pin 与 decision_log 记录冲突时以 decision_log 为准，且 consumer 应在提示中说明 pin 来源。
4. **无任何 pin 证据时默认 prefer-v2**：`contract/v2/core.json` 存在、可解析、MAJOR 受支持则按 v2 消费；否则回退检查 legacy `governance-contract.json`（v1）。这意味着 activation 后，无持久化 coverage 的存量项目默认按 v2 评估——迁移设计文档必须如实披露该接入成本。
5. 两者都不可用 → fail closed，报告 companion incompatible。
6. 禁止把 v1 artifact 当 v2 解析或反向静默 fallback；两份 artifact 同时存在不是冲突，选择结果只由上述优先级决定。
7. consumer 每次运行必须重新验证 version/hash；同 version 不同 hash fail closed（继承 v1 规则）。
8. 选择结果必须记入 coverage artifact 的 `protocol` 对象（`major`/`selected_by`/`pin_ref`），连同 contract version/hash 与启用 profiles，使审核可追溯。

## 3. core contract 逻辑 schema 骨架

<!-- normativity: normative -->

v2 core contract 的顶层骨架（CR-0038 实施阶段定稿键名层级，但以下键与语义不得偏离）：

```json
{
  "contract_type": "agents-md-governance.core-contract",
  "contract_version": "2.0.0",
  "spec_document": {
    "path": "references/governance-contract-v2.md",
    "sha256": "<spec 文件原始字节 SHA-256>"
  },
  "obligation_levels": { "core": "...", "conditional": "...", "recommended": "..." },
  "predicates": { "<name>": { "type": "boolean", "unknown": "blocks_completion", "question": "..." } },
  "capabilities": {
    "<capability>": {
      "description": "...",
      "kind": "path|mechanism",
      "default": "<value、值数组（any_of）或 null>",
      "overridable": true
    }
  },
  "obligations": [
    {
      "id": "core.<name>",
      "title": "...",
      "level": "core|conditional|recommended",
      "applies_when": { "any|all|not": "..." },
      "spec_ref": "references/governance-contract-v2.md#<anchor>",
      "requirements": [
        { "type": "capability_mapping", "capability": "<capability>" },
        { "type": "decision", "value": "<决策证据语义>" },
        { "type": "external_query", "value": "<外部事实语义>" },
        { "type": "human_review", "value": "<人工核对语义>" }
      ]
    }
  ],
  "extensions": {}
}
```

与 v1 的结构差异及理由：

1. `items` → `obligations`：语义正名。obligation 是规范义务陈述，不是清单条目；`items`/`required_evidence` 命名曾助长「路径存在即合规」的误读。
2. `required_evidence` → `requirements`，且**取消 `target_path` 证据类型**。core 中不再存在任何直接写字面路径的 requirement；路径诉求一律经 capability/mapping 间接表达（见第 4 节）。
3. 新增 `capabilities` 注册表（见第 4 节）。
4. 新增 `spec_document` 自描述：spec prose 的位置与 hash，使 machine artifact 与 prose 的配对可验证（见第 8 节）。`spec_document.path` 与 profile `assets` 中一切路径**均相对 skill-root 解析**（与 v1 `provided_assets` 同一基准），consumer 不得按 artifact 所在目录解析。
5. 新增 `extensions` 命名空间机制（见第 7 节 forward compatibility）。
6. `obligation_levels` 语义继承 v1 `levels` 不变（core/conditional/recommended 三档与 waived/not_applicable/unknown 诚实语义不变）。
7. `applies_when` 组合语义不变：`any/all/not`、三态、注册谓词、unknown blocks completion。v2 不引入通用表达式语言的理由与 v1 相同，不因 v2 重开。

## 4. capability/mapping/evidence 模型

<!-- normativity: normative -->

### 4.1 capability

capability 是一个**语义角色**，代表项目治理中必须存在的东西——一个物件位置（文档、章节）或一个执行机制（检查、拦截、流程）。core 注册表只放满足以下全部条件的 capability：

1. 它是 core obligation 的直接证据对象；
2. 它无法从其他 capability 派生；
3. 它的默认 mapping（如有）仅当是生态级惯例。capability 本身入选 core 的判据是**后果判据**：该语义角色的缺失会造成不可接受后果（法律风险、安全敞口、agent 无法执行治理），且其存在性检查有实质信号价值（必要非充分，内容质量由 human_review 兜住）。`LICENSE` 入选的真实理由：分布式项目缺失许可证文件意味着默认"保留所有权利"、下游法律上不可用——缺失后果不可接受，存在性检查信号直接；`AGENTS.md` 入选是因为它是第 0 层生态的构成性入口，缺失则 agent 治理无从附着。`README.md` 出局的真实理由：无 core obligation 以它为证据对象——它的缺失不阻碍 agent 执行治理，其内容质量也无法机器判定，故降为 informative 编写指导。如实说明：capability 集是设计决策的后果，判据是事后的合理性检验而非先验推导器；后续新增 capability 须同时通过后果判据与"opt-in profile 无法承载"论证。

capability 分为两种 kind：

| kind | 含义 | mapping 值形态 | 存在性判定 |
|---|---|---|---|
| `path` | 物件位置（文件或文件内小节） | 路径，可含 `#section` fragment | 映射目标存在（必要非充分） |
| `mechanism` | 执行机制（检查器、hook、流程、外部服务） | 机制描述符：名称/类型/载体位置，项目自定义格式但须在 decision_log 可追溯 | 存在性由 decision 证据 + human_review 判定；机制是否符合其语义要求（conformance）按 profile/core 相应 normative 条款核对 |

mechanism kind 是 capability/mapping 模型的自然延伸：core/profile 问"你有没有承担这个语义角色的东西"，不问"你用哪个实现"。实现工具（author-drift-guard 类 companion、CI 检查、人工流程）都可以映射同一个 mechanism capability；conformance 条款（实现必须满足的语义行为）随 obligation 写入相应 spec 的 normative 小节。

v2.0 core 初始注册表只有三个 capability（克制是设计目标，谓词/治理域膨胀是 v1 已确诊事故）：

| capability | kind | core 默认 mapping | overridable | 默认的理由 |
|---|---|---|---|---|
| `agent_entry_document` | path | `AGENTS.md` | 是 | 第 0 层生态构成性入口 |
| `decision_log` | path（可含 `#section`） | 无 | 不适用（必须显式映射） | 生态无统一惯例；`docs/DECISIONS.md` 是本方法论高标准，只能由 profile 提供默认 |
| `license_file` | path | `LICENSE` 或 `COPYING`（any_of） | 是 | 分发授权的构成性 artifact |

path 型 mapping 值的具体语法（实施约束）：fragment 写作 `<path>#<anchor>`；anchor 按 GitHub 风格 slug（小写、空格转连字符、去除标点、非 ASCII 如中文按字符保留）解析；`any_of` 型默认在 schema 中表达为数组，consumer 按数组顺序取第一个存在的映射目标，全部不存在则判定缺失。`decision_log` 的**最小合法形态**：单一文件或文件内单一小节，一条决策一条记录，引用可唯一定位——满足此形态即达标，不评判格式美学。

新增 core capability 是 contract MINOR 变更，且必须逐项论证本节全部准入条件；论证记录进 DECISIONS。

### 4.2 mapping 与来源优先级

mapping 是「capability → 项目内具体位置」的绑定。来源优先级：

```text
project_custom  >  profile_default  >  core_default
```

1. coverage artifact 必须记录每个 applicable capability 的实际 mapping 值与来源（`project_custom`/`profile_default`/`core_default`）。
2. `core_default` 仅在 capability 注册表 `default` 非空时可用；`decision_log` 无 core 默认，项目必须显式映射或经 profile 默认获得——没有决策记录机制本身即核心治理缺失。
3. profile 可以为 core 未提供默认的 capability 提供默认 mapping（补全），不得提供与 core 默认冲突的默认（窄化方向只能是更具体，例如把 `decision_log` 默认定为 `docs/DECISIONS.md` 是补全；把 `agent_entry_document` 默认改成别的文件是 conflict，禁止）。
4. 项目定制 mapping 可以覆盖任何 overridable 默认，但覆盖本身要有 decision 证据。
5. mapping 是必要非充分证据：文件存在于映射位置不证明内容合格；内容质量仍由 consumer/human review 判断。

### 4.3 requirement 类型

v2 requirement 类型闭集（初始四个）：

| 类型 | 含义 | 检查方式 |
|---|---|---|
| `capability_mapping` | 指定 capability 必须有有效 mapping | 按 capability kind 区分：path kind——机器检查映射目标存在（必要非充分）；mechanism kind——mapping 非空 + decision 证据 + human_review 按 conformance 条款核对 |
| `decision` | decision_log 中应存在对应决策/批准证据 | agent 阅读判断 |
| `external_query` | 外部可变事实必须现场查询产生它的系统 | 现场查询 |
| `human_review` | 需人工核对的一致性/质量事项 | 人工审核 |

profile 不得发明新 requirement 类型。新类型只能由 core MINOR 新增；旧 consumer 遇到未知 requirement 类型时，把该 requirement 按 unknown 处理（阻塞 completion，fail-safe 方向），而不是解析失败或静默跳过。

实施约束：`requirements[].type` 在 schema 中**不封闭枚举**（允许未来 MINOR 扩展），schema 失败与 unknown-requirement 退化必须在 test vectors 中区分两个用例——类型错误的已知字段是 schema 失败（fail closed），未知类型字符串是 graceful degradation（该 requirement unknown）。

## 5. predicates 层位与命名空间

<!-- normativity: normative -->

1. core predicates 只服务 core obligations 的 `applies_when`。v2.0 core 初始谓词集：

| 谓词 | 服务的 core obligation |
|---|---|
| `uses_git` | `core.git-collaboration` |
| `public_or_distributed` | `core.license` |
| `uses_agents_constraints` | `core.constraint-integrity` |

2. profile-specific predicates 定义在 profile manifest 中，命名空间为 `<profile-id>:<predicate>`；只在 profile 被 opt-in 后参与求值。
3. 未 opt-in profile 的 predicates/obligations 对 core completion 零影响：不再因为相邻治理域新增 predicate 而全局阻塞 consumer（修复 v1 谓词爆炸半径）。
4. 谓词值三态与 `unknown` 传播规则不变；profile predicate 的 unknown 只阻塞该 profile 的 completion 维度（见第 8 节 completion 语义）。
5. `uses_agents_constraints` 入选 rationale（回应"近乎恒真"质疑）：生态中大量 AGENTS.md 是纯信息入口、没有约束区；该谓词把 `core.constraint-integrity` 正确圈定在使用约束区的项目范围内。约束区是本治理契约机器可检性的承重结构——对采用者，其完整性保护是核心治理而非高标准细则。曾考虑的两个替代：(a) 降为 2 个谓词并把 constraint-integrity 改无条件——会让不使用约束区的项目背负 vacuous 义务的 decision 证据负担；(b) 整体移出 core 进 profile——会推迟到无名 profile 就绪才保护约束区完整性，而约束区漂移恰是本仓库事故史中真实造成损失的域。维持 3 谓词，但该取舍必须在 CR review 决策表中显式批准。
6. 谓词判定细则（问题文本的语义域边界，与本节同为 normative）：
   - `uses_git`：以项目自身协作是否经 git commit/push 进行为准；仅作为下游镜像或被克隆来源不使本谓词为 true。
   - `public_or_distributed`：询问项目的分发事实与明确意图，而非仅当前可见性设置。计入：公开仓库；以任何形态（源码/二进制/包/镜像）交付给本法律实体之外的接收方——含外部客户、承包商、公开 registry，即便有合同/NDA 覆盖仍计入（license 卫生成本低于误判代价）。不计入：仅在同一法律实体内部使用与内部分发（兄弟团队、不对外开放的内部 registry）。私有但已有明确公开/分发计划（仓库内可举证）按 true 计。
   - `uses_agents_constraints`：以机器可辨别约束区标记（`CONSTRAINTS:BEGIN`/`CONSTRAINTS:END`）为准；无标记的 prose 纪律文本不计入——其完整性保护本就不可机器化。

## 6. Profile 框架

<!-- normativity: normative -->

### 6.1 manifest 骨架

```json
{
  "profile_type": "agents-md-governance.profile",
  "id": "<kebab-case 稳定 id>",
  "version": "<独立 SemVer>",
  "description": "<一句话简介：治理什么 + 什么项目该 opt-in>",
  "compatible_core_majors": [2],
  "spec_document": {
    "path": "references/profiles/<id>.md",
    "sha256": "<prose 文件原始字节 SHA-256>"
  },
  "predicates": { "<predicate>": { "type": "boolean", "unknown": "blocks_completion", "question": "..." } },
  "capabilities": { "<profile-id>:<capability>": "<同 core capability 结构>" },
  "obligations": [ "<同 core obligation 结构>" ],
  "default_mappings": { "<capability>": "<默认值>" },
  "narrows": [ "<被 narrowing 的 core obligation id>" ],
  "assets": {
    "references": ["<companion 内相对路径>"],
    "templates": ["<companion 内相对路径>"],
    "tools": [
      {
        "id": "<逻辑工具名>",
        "kind": "checker|hook|reporter",
        "availability": "reference-implementation|external",
        "reference_location": "<当前可复制路径或外部仓库坐标>"
      }
    ]
  },
  "extensions": {}
}
```

`description` 是**必需字段**：profile 的机器可读自介绍，供 opt-in 选择场景（consumer 列出可选套餐、用户决定是否启用）使用。纪律：一两句话说明治理对象与适用项目，schema 层 `maxLength` 1024 兜底；它不是 spec prose 范围章节的副本——语义权威永远是 spec prose，description 只是指向它的电梯陈述，二者失义即 artifact 质量问题（比照 §6.5 生产者不变量第 2 条的精神）。该字段的增设动机：Agent Skills 生态中 frontmatter `description` 是 agent 判断相关性的核心字段，profile 作为"可勾选的规则套餐"需要等价的机器可读入口，否则选择场景下机器只能呈现一排裸 id。

profile 自有 capability 的准入规则（防止谓词/治理域膨胀在 profile 层重开）：

1. 命名必须带 profile 命名空间 `<profile-id>:<capability>`，不得与 core capability 或其他 profile capability 同名；多 profile opt-in 时 coverage 中 capability 键因此全局唯一。
2. 每个自有 capability 必须被本 profile 至少一条 obligation 的 requirement 直接引用——不被引用的 capability 是死注册，禁止。
3. 不得与 core capability 语义重叠（能对 core capability 做 default_mapping 补全的，不得另立自有 capability）。
4. 新增自有 capability 属 profile MINOR 变更，manifest 中必须声明 kind 与描述；mechanism kind 的 conformance 条款必须写入 spec prose 的 normative 小节。

### 6.2 版本、hash 与 spec 配对

1. profile 版本独立于 core 版本演进；profile 变更不得引起 core hash 变化，core 变更也不得引起 profile hash 变化。
2. profile 的 canonical hash = `profile.json` **原始字节** SHA-256（规则与 v1 contract hash 相同：二进制读取、换行/空白/键序皆属 identity、不采用 canonical serialization）。
3. `spec_document.sha256` 是 prose spec 文件原始字节 SHA-256。prose 的任何修改都必须同步更新 manifest 中的该值并至少做 PATCH 版本递增——prose 是义务的语义权威，manifest 是机器枚举权威，两者失步即 artifact 损坏。**成本如实披露**：哪怕只改一个错字，profile canonical hash 也会变化，所有记录过该 profile 的 coverage 都需要重新枚举与复核。这是刻意的 provenance 严格度（与 v1 contract raw-byte hash 同一立场：格式化变化也产生不同 hash），不是疏忽；缓解手段是生产者的版本纪律（任何修改都 PATCH+递增，让失配表现为"版本变化需重新枚举"而非"同版本不同 hash"死锁）与 activation 的位置语义（draft→active 移动不改字节，draft 期验证证据完整传递，见第 2.2 节）。曾考虑只对 normative 正文计算 hash——拒绝：规范化提取规则会引入跨语言实现分裂，违背 v1 选择 raw bytes 的既定教训。
4. coverage 记录启用 profile 的 id/version/hash/spec_sha256；同 version 不同 hash fail closed。

### 6.3 opt-in 与作用域

1. 项目 opt-in 是显式决策：记录在项目的 decision_log，并由 consumer 在 coverage artifact `profiles` 数组中机器化登记。
2. consumer 确定 opt-in 集合的优先顺序：**调用方/用户当次显式输入 > decision_log 中记录的 opt-in 决策 > 项目持久化的既有 coverage artifact（仅作再确认提示，不是批准证据）**。无证据时不得假设 opt-in。coverage artifact 是 consumer 生成物而非用户批准证据，不能作为 opt-in 的首要来源；它的作用是提醒 consumer「上次运行时此 profile 处于启用状态，请与用户确认是否延续」。
3. 未 opt-in 的 profile 对项目零义务；其 advisory/推荐逻辑不得把 unknown 传入 core completion。
4. profile 的 obligations 只在自身 scope 内求值与报告；profile completion 与 core completion 分别报告（见第 8 节）。

### 6.4 narrowing 规则

1. `narrows` 声明本 profile 对哪些 core obligations 做窄化；窄化语义必须在 spec prose 的 normative 小节中显式陈述。
2. 合法窄化：更具体的机制枚举、更严的格式要求、补全默认 mapping、增加 profile obligations。
3. 非法窄化（即 conflict，禁止）：放宽 core 义务、允许 unknown 冒充 false、免除 core 要求的批准证据、替换 core capability 默认值为冲突值。
4. implementation tool 声称实现某 profile 时，consumer 只按 profile 文本核对，不要求特定 tool 内部结构。

### 6.5 生产者不变量（约束协议/profile 作者，不约束项目）

以下不变量约束 core/profile/模板/协议文档的**作者**（本仓库与 profile 生产者），不是项目 completion 的义务——项目不应因 companion 自身缺陷而不达标；这些不变量由生产者侧检查与 review 强制：

1. 协议、模板、profile 文档中不得出现任何具体项目的实例取值（身份、路径实例、机器名、凭据形状）作为普遍规则或示范事实；示例必须使用显式占位符。
2. profile 的规则正文必须能以 manifest 结构实例化——只有散文、无法落成 obligations/requirements 结构的"规则"不是 profile 内容，是 informative 指导。
3. conformance 类要求（实现工具行为）必须附着于 mechanism capability 或独立标注为 implementation conformance 条款，不得伪装成项目侧 requirement。

## 7. forward/backward compatibility

<!-- normativity: normative -->

v1 教训：coverage schema 全部 `additionalProperties: false`，而版本规则声称「MINOR 新增可选字段不破坏 consumer」——机器层面自相矛盾（旧 validator 遇到新字段即失败）。v2 的兼容规则必须机器自洽：

### 7.1 producer 纪律（MINOR 允许什么）

MINOR 只允许以下变更：

1. 新增 obligation、predicate（非破坏）、capability；
2. 新增 requirement 类型标签；
3. 向任何 `extensions` map 增加命名空间键；
4. 文案澄清不改语义（亦可 PATCH）。

MINOR **不得**在 closed 位置新增字段（contract/profile/coverage 的核心定义字段集是闭集）。新可选信息只能经 `extensions` 或新增数组元素进入。

### 7.2 consumer 规则

| 遇到的情况 | 行为 |
|---|---|
| JSON 不可解析、必填字段缺失、已知字段类型错误 | fail closed |
| `extensions` 内的未知键 | **must-ignore**：忽略并原样透传，不得报错；键必须形如 `<owner>.<name>` |
| 未知 requirement 类型（MINOR 新增） | 该 requirement 按 unknown 处理 → 阻塞对应 completion，不解析失败 |
| `applies_when` 引用未注册谓词 | fail closed（继承 v1） |
| unsupported MAJOR | fail closed，不得静默兼容 |
| 同 version 不同 hash | fail closed，要求人工处理 |
| MAJOR 受支持的 version 变化 | 重新枚举并更新 coverage 的 version/hash；不代表内容被自动批准 |

### 7.3 schema 表达

v2 各 JSON Schema 对核心定义字段使用 closed validation（`additionalProperties: false`），对 `extensions` map 使用开放 validation。两者的边界在 schema 注释与 test vectors 中固定，不允许实现自行解释。

## 8. coverage artifact v2 与 consumer conformance

<!-- normativity: normative -->

### 8.1 骨架

```json
{
  "artifact_type": "agents-md-governance.coverage",
  "schema_version": "2.0.0",
  "generated_at": "<RFC3339>",
  "protocol": {
    "major": 2,
    "selected_by": "explicit_input|decision_log|coverage_pin|default_prefer_v2",
    "pin_ref": "<pin 证据引用：decision_log 位置或 coverage 来源；无 pin 证据时省略>"
  },
  "companion": {
    "name": "agents-md-authoring",
    "status": "available|unavailable|ambiguous|incompatible",
    "contract_version": "2.0.0",
    "contract_sha256": "<hex>"
  },
  "profiles": [
    {
      "id": "<profile-id>",
      "version": "<semver>",
      "sha256": "<hex>",
      "spec_sha256": "<hex>",
      "status": "enabled|unavailable|incompatible",
      "opt_in_source": "explicit_input|decision_log|reconfirmed_prompt"
    }
  ],
  "mappings": {
    "<capability>": {
      "value": "<映射目标>",
      "source": "core_default|profile_default|project_custom",
      "evidence": "<可选——定制理由或决策引用>"
    }
  },
  "predicates": {
    "<core predicate>": { "value": "true|false|unknown", "source": "...", "evidence": "..." },
    "<profile-id>:<predicate>": { "value": "...", "source": "...", "evidence": "..." }
  },
  "obligations": [
    {
      "id": "<core 或 profile obligation id>",
      "scope": "core|<profile-id>",
      "applicability": "applicable|not_applicable|unknown",
      "status": "covered|missing|waived|not_applicable|unknown",
      "evidence": [ { "type": "...", "value": "...", "note": "..." } ],
      "waiver": { "approved_by": "...", "evidence": "...", "revisit_when": "..." }
    }
  ],
  "completion": {
    "core": { "status": "complete|blocked|incomplete", "blocking_reasons": [] },
    "profiles": { "<profile-id>": { "status": "complete|blocked|incomplete", "blocking_reasons": [] } }
  },
  "project_specific_extensions": [],
  "extensions": {}
}
```

与 v1 的关键差异：

1. completion 分维度：core 与每个启用 profile 独立报告；profile blocked 不必然阻塞 core complete（除非 profile 的 narrow 对象本身是 core obligation 且证据矛盾）。
2. `mappings` 是一等字段——mapping 是 v2 的核心机器语义，不能只存在自然语言里。
3. `profiles` 数组携带完整 provenance（id/version/hash/spec hash/opt-in 来源）。
4. `protocol` 对象显式记录本次消费所用协议主版本、选择来源（`selected_by`）与 pin 证据引用（`pin_ref`），双栈期可追溯。
5. obligation 的唯一键是 `(scope, id)` 二元组：profile obligation id 只在 profile 内唯一（裸 id），consumer 必须以 scope+id 联合键索引，禁止跨 scope 合并。
6. completion 三态定义（自包含，不回读 v1）：`complete` = 全部 applicable 且 level 为 core/conditional 的 obligations 为 covered/waived；`blocked` = 任一 applicable obligation（不限 level）的 applicability=unknown 或 status=unknown（unknown 阻塞 completion，fail-safe 继承 v1 诚实语义）；`incomplete` = 无 unknown 但存在 missing 的 applicable core/conditional obligation。**recommended 级 obligation 的 missing 不参与三态计算**——它只在该 obligation 行内报告（继承 v1「缺失记录但不阻塞」语义）；recommended 的 unknown 仍阻塞，因为 unknown 是诚实性问题而非严格度问题。waived 必须有 waiver 证据三元组，否则按 missing 计。

### 8.2 consumer 定义与 conformance 要求

**v2 consumer** 指任何**产出 machine-readable coverage artifact**（无论是否保存入库）**或向第三方声称按本 contract 完成治理覆盖**的 agent/工具。为对齐指导而逐项阅读 contract 并据此编写文档——即使向用户呈现了逐项判断——只要未产出 coverage artifact 也未声称 conformance，就**不是** consumer 行为；这避免与 companion 自用场景（SKILL.md 要求治理项判断与 contract 一致）自相矛盾。

1. v2 consumer conformance 要求以 machine-readable coverage artifact 为**必需互操作格式**：声称逐项覆盖就必须能产出该 artifact。
2. 目标项目是否长期保存 artifact 是项目选择（layer 4 自由）；consumer 在生成 Review Packet 后可以按项目决策不入库。不保存不影响 consumer 身份判定——身份由产出行为和声称决定，不由保存决定。
3. 直接使用本 companion skill 手工编写/维护 AGENTS.md、且不产出 coverage artifact 的场景**不是 consumer 行为**，无 coverage 义务。这保留小项目轻量使用路径。
4. v1 的诚实语义全部继承：unknown 不得当 false；waived 必须有批准证据；not_applicable 必须客观不适用；companion 非 available 不得声称 complete。
5. evaluator/validators/test vectors 仍只验证协议原语、结构一致性与三态逻辑；业务证据真实性归 consumer、项目检查工具与人工审核。

## 9. normativity 标记体系

<!-- normativity: normative -->

v1 反向防漂移把 Markdown 任意反引号路径 token 机械上卷为协议义务（F3）。v2 用显式标记替代推断：

### 9.1 标记语法

```markdown
## 3.2 小节标题

<!-- normativity: normative -->

正文……
```

1. 标记是 HTML 注释，取值闭集：`normative` / `recommended` / `informative` / `example`。
2. 标记置于小节标题**之后、正文之前的第一个非空行**，作用于该标题小节（含更深子级）。小节性质以最近生效的标记为准：子小节无自己的标记时继承父小节标记；同级后续小节无标记时**不继承**，回落到文件级默认值。
3. 文件级默认值可用 `<!-- normativity-default: <值> -->` 在首个标题前声明；**未声明时默认 `informative`**——未标记内容永远不能产生义务（fail-safe 方向）。文件首部（首个标题前的题头/警示块）始终按文件级默认值处理。
4. fenced code block（``` 围栏）内的标记文本只是示例，不参与解析；机器实现必须先剔除 fenced code 再扫描。
5. `example` 区内的路径、脚本名、布局样例仅是示例；`informative` 区是解释与背景；`recommended` 区表达推荐级期望；只有 `normative` 区能承载 core/conditional 义务的语义正文。

### 9.2 机器规则

1. contract/profile 中 obligation 的 `spec_ref` 锚点必须解析到 `normative` 标记小节；recommended 级 obligation 可解析到 `recommended` 或 `normative` 小节。解析不到或落入 informative/example → artifact 一致性校验失败。
2. 反向防漂移 checker 只比对 normative 小节的义务清单与 machine artifact，不再扫描任意反引号 token。
3. prose 与 manifest 的配对由 `spec_document.sha256` 固定（第 6.2 节）；prose 修改不同步更新 manifest 即失步。
4. 历史内容迁移时必须逐节显式分类；禁止把存量内容静默全部标记 normative。

### 9.3 设计文档自身的状态标记

v2 设计期文档使用首行 `<!-- artifact-status: design-not-active -->` 注释与题头警示块标记未激活状态。它们是 **Phase 2a 设计评审期**的临时装置。CR-0038 实施阶段落稿 artifact 的**同一提交**中执行以下机械转换（范围仅此三项，逐字执行，不留裁量）：

1. 移除两份 spec prose（本文件与 profile spec）的首行标记；
2. 把本文件题头警示块**整体替换**为以下状态中性文本（逐字）：

   ```text
   > **生效状态**：本文件是 contract v2 的语义权威（spec prose）。生效状态不由本文声明，而由 machine artifact 的位置表达：artifact 位于 `<skill-root>/contract/v2/` 即 active；artifact 未落稿或仍处仓库根 `contract-draft/` 即未生效，此时本文件内容不得作为现行义务执行。
   ```

3. 把 profile spec 题头警示块**整体替换**为以下状态中性文本（逐字）：

   ```text
   > **可供 opt-in 状态**：本文件是 profile `git-identity-governance` 的语义权威（spec prose）。该状态由 `profiles/git-identity-governance/profile.json` 是否落稿表达：落稿即可供项目显式 opt-in；opt-in 前本 profile 对任何项目零义务。profile 没有独立 activation 生命周期——opt-in 证据链本身就是门禁（见 v2 设计第 2.2 节）。
   ```

   中性文本的设计要求：在 draft 与 active 两个阶段**都为真**，且不包含任何会随生命周期翻转的断言——生命周期事实只由位置表达（第 2.2 节），prose 正文从此不含 lifecycle 自陈述。两份 prose 的正文（权威边界表等）在设计阶段已写为阶段中性，转换不得触碰。

转换之外的两条约束（不属于转换动作，同上一并生效）：

- 转换后 prose/artifact 字节冻结；activation 不再触碰字节，hash 证据链因此真实成立。
- 迁移设计文档不是任何 artifact 的 spec_document、不被 hash 配对，其题头状态文本不受字节冻结约束，在 activation 时按普通文档维护更新——这是它与前两份 prose 的刻意区别对待。

任何引用设计文档的文本必须与状态一致，不得把未生效内容描述为现行义务。

## 10. v2 core 义务集（初始提案）

<!-- normativity: normative -->

v2.0 core obligations 初始集合。**下表与其后的逐条语义正文即完整设计内容**——批准后 CR-0038 实施阶段只做键名落稿与 schema 表达，不再发生实质规范写作；每条 obligation 的 `spec_ref` 锚定其对应的 `### 10.N` 小节——小节继承第 10 节的 normative 标记（第 9.1 节继承规则），anchor 按第 4.1 节 slug 规则计算（如 `core.agent-entry-document` → `#101-coreagent-entry-document`）；多条 obligation 共享一个 section anchor 亦为合法形态，但 v2 core 选择逐条小节以获得精确锚定。

| id | level | applies_when | requirements 骨架 |
|---|---|---|---|
| `core.agent-entry-document` | core | 无 | capability_mapping `agent_entry_document` |
| `core.change-control` | core | 无 | capability_mapping `decision_log`；decision「已批准基线的实质变化有显式人工批准证据」 |
| `core.git-collaboration` | conditional | `uses_git` | decision「身份机制、push/merge 授权边界、远端传输政策的显式决策」 |
| `core.single-authority` | core | 无 | decision「事实分类与唯一权威归属」；human_review「同一事实无多点失步复制」 |
| `core.license` | conditional | `public_or_distributed` | capability_mapping `license_file`；decision「许可证选择与批准证据」；human_review「license 文件与包元数据（如存在）中的许可证声明一致；若存在 README，其声明亦须一致」 |
| `core.secrets-hygiene` | core | 无 | human_review「仓库不提交 token/密钥/凭据/真实私有配置」 |
| `core.constraint-integrity` | conditional | `uses_agents_constraints` | decision「约束区 mutation 授权标准」；human_review「分层/嵌套规则只窄化不豁免」 |
| `core.external-fact-freshness` | core | 无 | human_review「外部可变事实不冻结为仓库内"当前值"；现场查询入口明确」 |

逐条语义正文（obligation 的语义权威，consumer 据此判断 covered/missing/waived 边界）：

### 10.1 `core.agent-entry-document`

项目必须存在唯一确定的 agent 入口文档。covered：capability `agent_entry_document` 有有效 mapping 且映射目标存在。missing：mapping 缺失或目标不存在。本 obligation 不评判入口文档内容质量——那是 informative 编写指导与各 profile 的事；core 只保证"agent 有门可进"。waived 几乎不应出现：无入口文档的项目实质上未接入本协议。

### 10.2 `core.change-control`

已批准基线（scope 由项目自己的治理文档声明，至少包含约束 agent 行为的红线与已批准的设计决策）的实质变化必须有显式人工批准证据，且证据可在 decision_log 定位。covered：`decision_log` 有有效 mapping，且 decision 证据存在——评估时点 recent 的基线变更样本中能找出对应批准记录；新项目无历史变更时，"基线本身的初始批准"即满足。missing：decision_log 未映射，或抽样的基线变更无批准证据。unknown 的常见形态：decision_log 位置映射了但无法判断哪些变更算"实质"——该判断归属人工，consumer 不得自行放宽为 covered。waived：项目声明无变更控制需求（如一次性玩具项目），须用户批准并留 revisit_when。

### 10.3 `core.git-collaboration`

使用 git 的项目必须对三件事有显式决策：作者身份机制、push/merge 授权边界（谁可推、推哪、何时需批准）、远端传输政策。covered：decision_log 中存在覆盖三项的决策记录（可分条）。missing：任一项无记录——"我们一直这么做"的口头惯例不算决策。本 obligation 不规定决策内容（SSH-first、身份机制枚举等高标准归 profile），只规定"必须有决策"。

### 10.4 `core.single-authority`

每条项目事实只有一个权威来源；其他位置引用而非复制。covered：decision 证据（事实分类与权威归属的声明）存在，且 human_review 抽样未发现同一事实多点失步复制。missing：同一事实存在两个以上**权威地位不明**的维护点（两处都像是权威、或内容已失步）。判定线是权威归属的唯一性而非文本重复本身——明确标注"引用/副本，以 X 为准"的复制不构成双权威，记 covered；既无权威指向又各自独立维护的重复，即使暂未失步也记 missing（失步只是时间问题）。本条是升级项（v1 recommended+conditional → core 无条件），理由见本节末第 4 条。

### 10.5 `core.license`

公开或分发的项目必须存在许可证文件且有许可证选择的显式决策。covered：capability `license_file` mapping 有效且目标存在；decision 证据（选择哪个许可证、为何、谁批准）存在；human_review 确认声明一致性。missing：无许可证文件，或文件存在但无选择决策（"模板自带"不是决策）。not_applicable：`public_or_distributed` 为 false 的项目。声明一致性核对的对象是"存在的声明"——无 README 的项目不因缺 README 而 missing，只核对包元数据与实际存在的声明位置。

### 10.6 `core.secrets-hygiene`

仓库不得提交 token、密钥、凭据、真实私有配置或本机隐私路径。covered：human_review（通常借助扫描工具，工具是手段不是证据本身）未发现已提交的 secret 材料，且项目有防止提交的处置声明。missing：发现已提交的真实凭据——无论是否已撤销，撤销是补救不是 covered。本条不规定扫描工具与频率（实现归 tool 层与 profile）。

### 10.7 `core.constraint-integrity`

使用 agent 约束机制（AGENTS.md 约束区或等价物）的项目：约束区的任何 mutation 必须有明确授权（用户点名或已批准变更记录），且分层/嵌套规则只能窄化不能豁免上层约束。covered：decision 证据（mutation 授权标准——什么构成授权）存在；human_review 抽样未发现无授权 mutation 或豁免式窄化。missing：授权标准本身不存在（"agent 自己把握"即 missing）。not_applicable：`uses_agents_constraints` 为 false——谓词正确把义务圈在使用者范围内，不惩罚无约束区的项目。

### 10.8 `core.external-fact-freshness`

外部可变事实（CI 状态、依赖版本、平台状态、上游文档）不得冻结为仓库内的"当前值"陈述；评估时必须能从现场查询入口重新获取。covered：human_review 确认仓库文档无"当前 CI 绿/最新版本 X"式冻结陈述，且查询入口（命令、链接、系统）明确。missing：文档把易变事实写成当下断言且无"以现场查询为准"的限定。本条的弱化记录：v1 的 external_query「CI 结果必须现场查询」降为 human_review 原则——因为 unconditional core 中无 CI 项目无外部系统可查，具体 CI 查询义务归 `ci-cd-policy` 类 profile。

设计原则：

1. 全部 core requirements 无字面路径死绑；路径诉求全部经 capability 表达。
2. 初始集合以「agent 协作治理的不可让渡底线」为入选标准；高标准方法论细则全部出 core（处置矩阵见迁移设计文档）。
3. predicate 与 obligation 的膨胀控制：新增 core obligation/predicate/capability 需要 CR 逐项论证「为什么 opt-in profile 无法承载」。
4. 级别变化如实披露：相对 v1，`core.single-authority`（v1 recommended+conditional → core 无条件）、`core.secrets-hygiene`（conditional → 无条件）、`core.external-fact-freshness`（conditional → 无条件）是**收紧升级**——升级理由：三者本就是 AGENTS 模板核心不变量（一条事实一个权威来源、不提交 secrets、不虚构事实状态），方法论真实姿态从来是无条件的，v1 的 recommended/conditional 反而是层泄漏时期的低估。`core.git-collaboration` 保持 conditional 不变。全部净变化逐项标注于迁移设计文档矩阵，批准前必须阅读该列。

## 11. 实施边界（本设计不做什么）

<!-- normativity: informative -->

1. 本文件不定义 `core.json` 的最终字节、schema 文件全文或 evaluator 代码——这些是 CR-0038 实施阶段的交付，但不得偏离第 2/3/6/8 节骨架。
2. 本文件不激活任何 artifact；active 协议仍是 v1.x。
3. v1 15 项治理项的逐项去向、consumer 迁移步骤、provided_assets 跨阶段处置见 `references/governance-v1-v2-migration.md`。
4. 首个 Profile 的规则正文见 `references/profiles/git-identity-governance.md`。
