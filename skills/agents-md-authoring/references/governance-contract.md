# Governance Contract 语义与消费规则

`governance-contract.json` 是本 skill 提供给 companion/consumer skill 的 **v1 legacy** 机器可读治理契约。它解决的问题是：选择 v1 消费路径的 skill 不应再硬编码第二份治理清单，而是逐项枚举 contract items 来生成目标项目的治理覆盖。

> ℹ️ **contract v2 已激活（兼容窗口）**：v2 core artifact 位于 `contract/v2/core.json`，语义权威为 `references/governance-contract-v2.md`；首个 Profile `git-identity-governance` 位于 `profiles/git-identity-governance/`。v1（本文 + `governance-contract.json`）在兼容窗口内仍保持 active，退役属于 Phase 4、尚未发生。
>
> consumer 的 protocol major 选择、失败语义与迁移路径以 `references/governance-contract-v2.md` 和 `references/governance-v1-v2-migration.md` 为准；本文继续作为 v1 语义权威，不再单独声明“唯一 active 协议”。

## 权威边界

| 内容 | 权威来源 |
|---|---|
| 治理项稳定 ID、标题、必备级别、适用条件、证据类型、资产清单 | `governance-contract.json` |
| 人类可理解的解释、裁剪原则、缺失后果、政策正文 | `references/required-files.md` |
| 契约语义、版本兼容、消费者行为、canonical hash、定位与 coverage artifact 协议 | 本文 |

两者冲突时，agent 不得自行选择一个为准；必须标记冲突并走变更控制。`scripts/validate_governance_contract.py` 对两边做双向防漂移检查：contract 的 `target_path` 必须出现在 required-files.md 中（契约不得发明政策）；required-files.md 中的路径 token 必须被 contract 覆盖（人类文档新增治理文件时契约必须跟进）。

## 与 JSONLogic/CEL/Allstar 的关系

governance contract 的治理对象是文档、批准证据、项目治理覆盖和 consumer 编排；它不是运行时授权、服务配置、基础设施政策或仓库设置持续执行器。因此本 contract 不直接采用 JSONLogic、CEL、OPA/Rego 或 Allstar。

当前自研求值范围刻意保持很小：`any/all/not`、三态 `true/false/unknown`、unknown blocks completion、版本/hash 兼容和逐项枚举。它不是通用表达式语言，也不应演化成通用 policy engine。

JSONLogic/CEL 可以表达更复杂规则，但表达式求值只是本 contract 的一小部分。它们不能直接提供 unknown blocks completion、companion 定位、canonical hash、coverage artifact、waived/not-applicable 等治理语义；直接引入会把语义映射、版本兼容和依赖管理复杂度转移给每个 consumer。OPA/Rego/Kyverno 更适合运行时配置、基础设施或平台政策，不适合作为本 contract 的默认依赖，也不替代本仓库零依赖检查脚本。

OpenSSF Allstar 代表另一种模式：org/repo 级安全政策持续执行器，可以持续检测违规、开 issue 或自动回改设置。它可作为未来跨仓库 fleet-level 治理的参考，但当前单仓库/skill contract 不引入这种运行模式，也不自动修改仓库设置。

重新评估成熟方案的条件：谓词组合复杂度显著增长；跨语言 consumer 确实需要共享表达式实现；治理对象扩展到运行时配置、仓库设置或基础设施；或出现持续 fleet-level 检测/修复需求。触发这些条件时应另建 CR，而不是静默扩大 evaluator 语义。

## Schema

### 顶层字段

- `contract_version`：SemVer，描述**机器接口**兼容性。它与 skill 项目的发布版本号（根 `VERSION`）是两个独立版本，不得混用。
- `levels`：必备级别定义。
- `predicates`：谓词注册表。`applies_when` 只允许引用这里注册的谓词。
- `items`：治理项数组。

### 必备级别

| 级别 | 语义 |
|---|---|
| `core` | 无条件必备；不得有 `applies_when`。缺失即治理不完整，只有用户显式裁剪决策才能豁免。 |
| `conditional` | `applies_when` 为 true 时必备；为 false 时记 `not applicable`；任何相关谓词 unknown 时不得声称完成。 |
| `recommended` | 强烈推荐；缺失必须显式记录为裁剪/暂缓决策，不能沉默省略。 |

### applies_when 组合语义

显式组合，禁止用含糊数组表达 AND/OR：

- `{"any": [...]}`：任一子节点为 true 即 true。
- `{"all": [...]}`：全部子节点为 true 才 true。
- `{"not": <node>}`：子节点取反。
- 叶子是字符串谓词名，必须已在 `predicates` 注册。

求值规则：谓词值只能是 `true` / `false` / `unknown` 三态。`unknown` 按三态逻辑传播（`any` 中有 true 则 true，否则有 unknown 则 unknown；`all` 中有 false 则 false，否则有 unknown 则 unknown）。注册表中每个谓词的 `unknown` 策略是 `blocks_completion`：存在影响判断的 unknown 时，消费者不得声称治理生成完成。

### required_evidence 证据类型

| 类型 | 含义 | 检查方式 |
|---|---|---|
| `target_path` | 目标项目中应存在的路径；`value` 单路径或 `any_of` 多选一；`<domain>`/`*` 为模式路径 | 机器可检查（必要非充分） |
| `decision` | 目标项目决策记录中应存在的决策/批准证据 | agent 阅读判断 |
| `external_query` | 外部可变事实，必须现场查询产生它的系统，不得用仓库内静态文本充当实时状态 | 现场查询 |
| `human_review` | 需要人工核对的一致性/质量事项 | 人工审核 |

证据是**必要非充分**条件：路径存在不证明内容合格，但路径缺失通常直接说明治理不完整。

### provided_assets

本 skill 提供的资产，路径相对于 skill 根目录：

- `references`：深入原则/政策解释。
- `templates`：可复制模板，实例化时必须替换为项目事实。
- `scripts`：分两层——协议一致性工具（`evaluate_governance_contract.py`、`validate_governance_contract.py`、`validate_governance_coverage.py` 与 test vectors，是协议语义的参考判定，consumer 应原样采用）与业务检查参考实现（其余脚本，可复制进目标项目；复制后必须项目化（路径、分支名、豁免），用自写脚本或 CI 服务等价实现同样满足治理要求）。

## canonical hash

contract 的 canonical hash 定义为：`governance-contract.json` 文件**原始字节**的 SHA-256，输出为小写 64 位十六进制。

规则：

1. 必须以二进制方式读取文件；不得以文本模式解码、转码、规范化换行或重排 key 后再计算。
2. UTF-8 字节、换行、空白、缩进和 key 顺序都属于 artifact identity。格式化变化会产生不同 hash。
3. hash 用于 provenance/漂移检测，回答“consumer 当时消费的是哪一份确切 artifact”；它不用于判断两个 JSON 文档是否语义等价。
4. `contract_version` 用于兼容性判断；hash 不替代版本号。同一 `contract_version` 出现不同 hash 时，说明 artifact 被改动、 producer 版本纪律失效或传输/复制过程异常，consumer 必须 fail closed 并要求明确处理。
5. 版本发生变化但 MAJOR 受支持时，consumer 可以重新枚举并更新 coverage artifact 中的 version/hash；这不是自动批准内容变化，而是协议兼容性判断。

标准库 Python 示例：

```python
import hashlib
from pathlib import Path

digest = hashlib.sha256(Path("governance-contract.json").read_bytes()).hexdigest()
```

本仓库通过 `.gitattributes` 将 `.json` 固定为 LF。v1.x 不采用 JSON Canonicalization Scheme 或自定义 canonical serialization；这避免把跨语言数字/Unicode 序列化细节变成新的实现分裂源。

## 版本兼容规则

| 变化 | 版本级别 | 消费者预期 |
|---|---|---|
| 文案澄清、补充 reference，不改变语义 | PATCH | 不需要改编排逻辑 |
| 新增治理项、新增非破坏 predicate、新增可选字段、新增可选 consumer-facing 工具或推荐 artifact | MINOR | 应自动进入消费者覆盖矩阵；新增工具/artifact 不强制旧 consumer 迁移 |
| 删除/重命名 item id、predicate 或必填字段；改变 schema/级别语义；把推荐 artifact 改为强制 | MAJOR | 消费者必须显式升级，不得静默兼容 |

## 消费者行为要求

1. 逐项枚举 contract items；不允许用硬编码清单替代，也不允许只挑“眼熟”的项。
2. 项目事实只分为：仓库证据、用户明确回答、未知。未知不得当成 false。
3. `not applicable` 是客观不适用（applies_when 为 false）；`waived` 是适用但用户明确批准暂缓。两者不得混用，waived 必须有批准证据。
4. 遇到未知 predicate、无法解析的 schema、或不支持的 MAJOR 版本时，必须 fail closed：报告 companion contract incompatible/unknown，不得静默跳过对应治理项。
5. companion 缺失、contract 缺失、hash/version 不兼容，或存在影响判断的 unknown 时，不得声称治理生成完成。
6. 记录 companion 来源时只写逻辑名称（`agents-md-authoring`）、contract version 和 contract 文件的 canonical hash（SHA-256）；**不得把本机绝对路径写入目标项目文档**。
7. 项目特有扩展只能放在 project-specific extension 区，不得替代或修改 contract item 的语义。
8. consumer 推荐使用 machine-readable coverage artifact（见下文）作为逐项覆盖证据；Markdown Review Packet 可以由它生成或引用它。v1.x 不强制定义输出格式，但 consumer 若声称逐项覆盖，就必须能说明每项证据。

## reference evaluator 与 test vectors

`scripts/evaluate_governance_contract.py` 是零第三方依赖的参考求值器。它只实现协议原语，不是完整 consumer：

- 读取/解析 contract；
- 计算 canonical hash；
- 校验 consumer 显式声明支持的 MAJOR 版本；
- 求值 `applies_when` 的 `any/all/not` 三态逻辑；
- 逐项枚举 contract items；
- 对未知 predicate、schema 错误或 unsupported MAJOR fail closed。

它**不**扫描目标仓库、不判断证据质量、不生成目标项目治理文档；这些仍属于各 consumer。

facts 输入是 JSON object：key 为 contract 注册谓词，值为 JSON 布尔 `true`/`false` 或字符串 `"unknown"`。未提供的注册谓词按 unknown 处理；输入中出现未注册谓词必须 fail closed，因为这通常是拼写错误或 contract 版本不匹配。

示例：

```json
{
  "uses_git": true,
  "has_ui": false,
  "multi_doc": "unknown"
}
```

输出是机器可读 JSON，顶层字段为：

| 字段 | 含义 |
|---|---|
| `contract` | 逻辑名、contract version、canonical hash、consumer supported major、compatibility |
| `predicates` | 每个注册谓词的求值输入值与来源（provided/missing） |
| `items` | 逐项 item id、title、requirement、applicability、unknown_predicates |
| `evaluation` | `complete` 或 `blocked`；unknown item 与 blocking reasons |

退出语义：输入/contract/版本无法求值时非零；求值成功但存在事实 unknown 时仍可零退并输出 `evaluation.status=blocked`，调用方可用 `--strict` 把 blocked 变成非零。

`references/governance-contract-test-vectors.json` 是语言无关测试向量，覆盖 canonical hash、`any/all/not` 嵌套、三态传播、unknown blocks completion、unknown predicate fail-closed、unsupported MAJOR fail-closed、MINOR 新 item 自动枚举，以及 waived/not applicable/unknown 的 coverage 语义边界。consumer 用任何语言实现时都应能按这些向量自检。

## coverage artifact

推荐的 machine-readable coverage artifact 由三份文件定义：

- `references/governance-coverage.schema.json`：JSON Schema，描述基础结构。
- `references/governance-coverage.example.json`：可通过 validator 的完整示例。
- `scripts/validate_governance_coverage.py`：零第三方依赖参考 validator，检查 schema 之外的关键一致性。

artifact 顶层固定包含：

| 字段 | 含义 |
|---|---|
| `artifact_type` | 固定为 `agents-md-authoring.governance-coverage` |
| `schema_version` | coverage artifact schema 版本，独立于 contract version |
| `companion` | 逻辑名、定位状态、contract version、canonical hash |
| `predicates` | 各注册谓词的 true/false/unknown、来源和证据/原因 |
| `items` | contract items 的逐项覆盖结果 |
| `completion` | `complete` / `blocked` / `incomplete` 与 blocking reasons |
| `project_specific_extensions` | 项目特有扩展；不得冒充 contract item |

`items` 中每个 contract item 必须恰好出现一次；不得缺失、重复或把额外 row 混进来。状态语义：

| 状态 | 含义 | 必填约束 |
|---|---|---|
| `covered` | 适用且已有覆盖 | 至少一条 evidence |
| `missing` | 适用但未覆盖且没有批准豁免 | completion 不得为 complete |
| `waived` | 适用但用户明确批准暂缓 | `waiver.approved_by` 与 `waiver.evidence` |
| `not_applicable` | `applies_when` 客观为 false | `not_applicable_reason` |
| `unknown` | 适用性或证据状态未知 | `unknown_reason`；completion 不得为 complete |

completion 语义：

- `complete`：companion available，所有适用项均已 covered 或有有效 waived；不存在影响判断的 unknown 或未豁免 missing。
- `blocked`：companion 缺失/冲突/不兼容，或存在影响判断的 unknown，无法完成治理判断。
- `incomplete`：可以判断适用性，但至少一个适用项 missing 或未获豁免。

coverage JSON 在 contract v1.x 中是推荐格式，不是强制运行时依赖。目标项目可以只把 artifact 作为审核证据保存，也可以在生成 Review Packet 后丢弃；但 consumer 若声称“已逐项覆盖 contract items”，就应能提供等价机器证据。若未来把该格式改为强制，必须作为 contract MAJOR 变更。

## companion 定位最低协议

consumer 通过 skill 逻辑名定位 companion：在宿主 agent 的技能库中查找 `agents-md-authoring` skill，契约文件固定位于 skill 根目录的 `governance-contract.json`。跨 Devin/Codex/Claude 等不同宿主的具体查找方式属于消费者和宿主环境问题，本契约不假设任一宿主目录布局；但最低语义如下：

1. consumer 或宿主必须提供至少一种显式定位输入：用户/调用方给定 skill root 或 contract 文件路径、宿主选择结果，或等价机制。显式路径只作运行时输入，不得写入目标项目文档。
2. 如果使用环境变量，保留名称为：
   - `AGENTS_MD_AUTHORING_HOME`：skill 根目录；
   - `AGENTS_MD_AUTHORING_CONTRACT`：contract 文件路径。
   显式调用参数优先于环境变量，环境变量优先于宿主默认查找。
3. 找不到 companion、找不到 contract、contract 不可解析、schema 无法识别或 MAJOR 不受支持时，必须 fail closed。
4. 找到多个候选时不得静默选择；必须由用户/调用方显式指定一个候选，否则 fail closed。
5. 禁止使用复制/内置的旧 contract 作为静默 fallback；任何 vendored 副本都必须被视为新的显式 artifact，重新计算 version/hash 并按同样规则审核。
6. 目标项目文档只记录逻辑名、contract version、canonical hash，不记录本机绝对路径、环境变量值或宿主私有目录。
7. 重新运行时，如果 version/hash 与既有 coverage artifact 不同，consumer 必须重新枚举并明确更新 artifact；同一 version 但 hash 不同必须 fail closed，不得当作无害格式化差异静默接受。
