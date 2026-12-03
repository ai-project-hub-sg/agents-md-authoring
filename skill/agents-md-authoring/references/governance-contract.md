# Governance Contract 语义与消费规则

`governance-contract.json` 是本 skill 提供给 companion/consumer skill 的机器可读治理契约。它解决的问题是：其他 skill 不应再硬编码第二份治理清单，而是逐项枚举 contract items 来生成目标项目的治理覆盖。

## 权威边界

| 内容 | 权威来源 |
|---|---|
| 治理项稳定 ID、标题、必备级别、适用条件、证据类型、资产清单 | `governance-contract.json` |
| 人类可理解的解释、裁剪原则、缺失后果、政策正文 | `references/required-files.md` |
| 契约语义、版本兼容、消费者行为 | 本文 |

两者冲突时，agent 不得自行选择一个为准；必须标记冲突并走变更控制。`scripts/validate_governance_contract.py` 对两边做双向防漂移检查：contract 的 `target_path` 必须出现在 required-files.md 中（契约不得发明政策）；required-files.md 中的路径 token 必须被 contract 覆盖（人类文档新增治理文件时契约必须跟进）。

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
- `scripts`：可复制检查脚本；复制进目标项目后必须项目化（路径、分支名、豁免）。

## 版本兼容规则

| 变化 | 版本级别 | 消费者预期 |
|---|---|---|
| 文案澄清、补充 reference，不改变语义 | PATCH | 不需要改编排逻辑 |
| 新增治理项、新增非破坏 predicate、新增可选字段 | MINOR | 应自动进入消费者覆盖矩阵 |
| 删除/重命名 item id、predicate 或必填字段；改变 schema/级别语义 | MAJOR | 消费者必须显式升级，不得静默兼容 |

## 消费者行为要求

1. 逐项枚举 contract items；不允许用硬编码清单替代，也不允许只挑“眼熟”的项。
2. 项目事实只分为：仓库证据、用户明确回答、未知。未知不得当成 false。
3. `not applicable` 是客观不适用（applies_when 为 false）；`waived` 是适用但用户明确批准暂缓。两者不得混用，waived 必须有批准证据。
4. 遇到未知 predicate、无法解析的 schema、或不支持的 MAJOR 版本时，必须 fail closed：报告 companion contract incompatible/unknown，不得静默跳过对应治理项。
5. companion 缺失、contract 缺失、hash/version 不兼容，或存在影响判断的 unknown 时，不得声称治理生成完成。
6. 记录 companion 来源时只写逻辑名称（`agents-md-authoring`）、contract version 和 contract 文件的 canonical hash（SHA-256）；**不得把本机绝对路径写入目标项目文档**。
7. 项目特有扩展只能放在 project-specific extension 区，不得替代或修改 contract item 的语义。

## 发现机制

consumer 通过 skill 逻辑名定位 companion：在宿主 agent 的技能库中查找 `agents-md-authoring` skill，契约文件固定位于 skill 根目录的 `governance-contract.json`。找不到 skill、找不到契约文件、或契约版本不兼容时按 fail closed 处理。跨 Devin/Codex/Claude 等不同宿主的具体查找方式属于消费者和宿主环境问题，本契约不假设任一宿主目录布局。
