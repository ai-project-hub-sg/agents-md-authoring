# Profile 设计：git-identity-governance（git 作者身份与身份漂移治理）

> **可供 opt-in 状态**：本文件是 profile `git-identity-governance` 的语义权威（spec prose）。该状态由 `profiles/git-identity-governance/profile.json` 是否落稿表达：落稿即可供项目显式 opt-in；opt-in 前本 profile 对任何项目零义务。profile 没有独立 activation 生命周期——opt-in 证据链本身就是门禁（见 v2 设计第 2.2 节）。

## 权威边界与素材来源

| 内容 | 权威来源 |
|---|---|
| 四层对象、Profile 框架、capability/mapping、coverage 语义、生产者不变量 | `references/governance-contract-v2.md` |
| 本 Profile 的规则正文（身份治理） | 本文件 |
| v1 协议中的身份初始化规则（其现行效力以 v1 文件自身声明为准） | `references/git-identity-and-remote-transport.md` |

素材自包含声明：本文件是 CR-0036（superseded，仅存要点摘要）五轮评审设计与 author-drift-guard issue #1（协议规范移交）的**权威重述**。设计要点在仓内此前无完整文本，本文件使之自包含；原始出处仅作历史证据，不再作为理解本设计的必要输入。

## 1. Profile 元数据（设计值）

<!-- normativity: informative -->

| 字段 | 设计值 |
|---|---|
| id | `git-identity-governance` |
| description | git 作者身份与身份漂移治理：身份机制选举、取值零硬编码、漂移的人为确认门。使用 git 且需要防止身份在不知情下被推送到远端的的项目 opt-in（多设备/多协作者场景尤其适用） |
| 初始 version | `1.0.0`（落稿时定；activation 是纯位置移动、不改 artifact/prose 字节，故 version 必须在落稿时即定） |
| compatible_core_majors | `[2]` |
| narrows | `core.git-collaboration` |
| predicates | `git-identity-governance:multi_contributor` |
| 引入 capabilities | `git-identity-governance:identity_drift_enforcement`（kind: mechanism） |
| spec_document | 本文件（落稿时计算 sha256 写入 manifest；prose 字节自此冻结，activation 不重算） |

## 2. 范围与非目标

<!-- normativity: normative -->

本 Profile 治理对象是 **git author identity 与身份漂移**：提交作者身份的确权机制、漂移检测、扫描语义与人为确认门。

明确不在范围内：

1. **AI 署名**（Co-Authored-By / Generated with 等 trailer 或署名文本）：是相邻但独立的治理域。是否未来合并为统一 attribution profile 是后续 Profile 设计问题；本 Profile 不吞并、不预断。理由：身份漂移与署名泄漏的触发点、扫描对象（author 字段 vs message 文本）、处置语义（人为确认 vs stripping 政策）都不同，强行合并会重复 v1 谓词/治理域膨胀错误。
2. **commit message 格式**（语言/列宽/结构）：归未来 commit-message 类 profile。
3. **远端传输方式**（SSH-first/token 边界）：归未来 git-transport 类 profile；本 Profile 只引用其存在。
4. **实现仓库的代码结构**：author-drift-guard 等 implementation companion 的技术路线、hook/skill 分层、发布节奏归各仓库自主变更控制。本 Profile 只定义协议语义与 conforming implementation 的最低行为要求。

## 3. 核心概念

<!-- normativity: normative -->

1. **acting identity（行为身份）**：本机当前创作提交使用的 `user.name`/`user.email`。其**唯一权威是 git config**——任何文档（协议、模板、目标项目文档、约束区）不得把 acting identity 的具体取值写为「正确值」。这就是 CR-0036 的「取值零硬编码」原则的准确含义。协议/模板/profile 作者侧的取值禁令是生产者不变量，归 `governance-contract-v2.md` 第 6.5 节，不是项目义务。
2. **allowed roster（允许身份名单）**：项目认可的其他合法作者身份集合（协作设备、协作者、bot）。roster 是 **layer-4 项目实例数据**——它只能存在于项目文档中，因为 git config 无法表达「本机之外谁是合法作者」。roster 不违反取值零硬编码：该原则约束的是 acting identity 的权威归属与协议/模板层文档，roster 是项目对自己实例事实的声明。
3. **last-push baseline（本机上次推送身份）**：远端跟踪引用 reflog 中 `update by push` 记录可还原上次本机 push 引入的提交作者。它是独立于当前 config 的漂移检测基准——防止「config 被改后新身份自动合法化」。

三者的治理地位不同：acting identity 权威在 git config；roster 权威在项目声明的单一位置；baseline 权威在 git 历史事实（reflog/远端 ref），不需要任何状态文件。

## 4. obligations（manifest-ready）

<!-- normativity: normative -->

本 Profile 的义务以下表为准，可直接实例化为 manifest obligations。level 含义沿用 core 三档；applies_when 中未加前缀的谓词为 core 谓词，加前缀的为 profile 谓词。全部 obligations 只在项目 opt-in 本 Profile 且 `core.git-collaboration` applicable（uses_git 为 true）时适用。

| id | level | applies_when | requirements |
|---|---|---|---|
| `identity-mechanism-election` | conditional | `uses_git` | decision「身份机制选举：repo-local config（一等默认）/ 逐提交 `-c`（条件合法）/ 等价机制（显式例外），含选择理由」 |
| `identity-value-hygiene` | conditional | `uses_git` | human_review「项目约束区/治理文档不把 acting identity 取值写为规范值；约束块内 `允许身份：` roster 行之外不得出现 email 形 token——存在即结构违规，无论是否与当前 config 一致」 |
| `identity-drift-enforcement` | conditional | `uses_git` | capability_mapping `git-identity-governance:identity_drift_enforcement`；decision「漂移执法机制的选举与载体」；human_review「所映射机制满足第 6 节 conformance 条款」 |
| `allowed-roster-governance` | conditional | `git-identity-governance:multi_contributor` | decision「roster 单一机器可解析权威位置的声明」；human_review「roster 增删有独立确认事件留痕；已抹除/拒绝的身份细节未写入任何入库内容」 |
| `drift-confirmation-recording` | conditional | `uses_git` | decision「漂移确认事件（如发生）的记录位置与格式的**事先**声明」 |

说明：

1. `git-identity-governance:identity_drift_enforcement` 是本 Profile 引入的 mechanism 类 capability（无默认 mapping；命名空间规则见 v2 设计第 6.1 节）。项目可映射 author-drift-guard hook、CI 检查、等价自写机制或显式人工流程；conformance 条款（第 6 节）是对该机制语义行为的最低要求，不要求特定实现。`identity-value-hygiene` 的机器检测由同一 mechanism 承载——两条 obligation 共享一个 capability mapping，项目不需要为同一机制决策两次。
2. `identity-value-hygiene` 的检测规则是结构性的，其严格性有意为之：roster 行以固定前缀 `允许身份：` 辨识（或项目声明的等价 roster 格式前缀），此外约束块内任何 email 形 token 即违规——「值恰好与 config 一致」不是豁免理由，因为它仍是文档对取值权威的篡夺。**作用域与唯一逃逸路径**：规则只作用于**约束区**（CONSTRAINTS 区块）而非全文档——约束区是身份声明造成实际治理伤害的位置，也是 agent 行为红线的专属位置；安全联系人等合法邮箱本不应出现在约束区，确有合法需求的项目**唯一**逃逸路径是把该内容移出约束区——不存在 decision_log 记录即可豁免的例外，因为结构规则的价值正在于无例外可机器判定。roster 格式须为行式可解析，项目采用非 `允许身份：` 前缀的等价格式时须在 decision_log 声明前缀与位置，机制无法解析所声明格式本身即结构违规。机器实现该检查的载体是第 6 节的 mechanism；human_review 是 consumer 侧的兜底证据。
3. `drift-confirmation-recording` 是**事先义务**而非事件义务：covered 条件是事先声明存在（事件未发生也 covered）；事件发生时的实际记录行为由第 6.3 节 conformance 条款约束机制（确认结果必须可记录到该事先声明的位置）。这样避免"无事件项目如何 covered"的 vacuous 适用性问题。
4. 初稿曾设「首次提交显式确认」独立 obligation，现不再是本 Profile 的独立 obligation：其语义底座在 v2 core `core.git-collaboration` 的 decision 证据中，v1 reference 细则文本的归属迁移见迁移设计文档第 7.3 节。
5. 机制选举语义：repo-local config 为一等默认；逐提交 `-c` 在 (a) 运行环境禁止修改任何 git config 或 (b) 用户明确拒绝持久化时为一等合法，在正常环境中仅为 repo-local 尚未写入时的过渡操作；其他等价机制须在 decision_log 记录机制内容、理由与批准证据。这统一了 CR-0037「过渡操作」定性与 v1 reference「环境禁止时必须 `-c`」的表述张力。

## 5. 谓词

<!-- normativity: normative -->

| 谓词 | 类型 | unknown 策略 | 问题 |
|---|---|---|---|
| `git-identity-governance:multi_contributor` | boolean | blocks_completion（仅本 profile 维度） | 项目是否预期存在多个合法作者身份（多设备/多协作者/bot）？ |

`multi_contributor` 判定细则（问题文本的语义域边界，与表格同为 normative）：

1. **语义域**：本谓词询问「项目自身 authoring 预期出现的合法身份字符串」的数量——即项目运营者以自己的身份直接 authoring（commit/push/merge）时可能使用的身份字符串集合；不是 git 历史中出现过的全部作者。
2. **review 路径身份不计入**：外部贡献者与第三方 bot（如 dependabot）的提交经 PR review 信任路径进入，不在本谓词语义域内；roster 不枚举他们，其出现也不需要 roster 确认事件。
3. **运营者平台侧 authoring 计入**：项目运营者使用平台 merge/squash/rebase 按钮产生的提交，作者为运营者的平台身份字符串——与本地 git 身份属同一人的多个合法身份字符串，正是本谓词要捕获的形态，应计入并纳入 roster。
4. **bot 计入规则**：仅当 bot 以项目身份直接 authoring（如自动化不经 review 直接提交到分支）时计入；经 PR review 路径进入的 bot 提交不计入。

设计克制说明：初版只引入一个谓词。机制选举不依赖谓词——它是所有 uses_git 项目的义务；roster 治理是唯一条件义务。未来新增谓词须论证无法由现有证据表达。

## 6. `git-identity-governance:identity_drift_enforcement` conformance 条款

<!-- normativity: normative -->

任何被项目映射到该 capability（本节简称 `identity_drift_enforcement`，全称为 `git-identity-governance:identity_drift_enforcement`）的机制，必须满足以下语义行为。这些条款约束的是**机制**（无论何种实现），不是项目侧额外义务；项目侧义务只有第 4 节表中的 mapping+decision+human_review。

### 6.1 扫描触发与范围

1. 触发对象：任何会向远端仓库推送提交的 git push（不限 remote 名、分支、tag、-u、首次推送、强推）。纯本地操作不触发；只删远端 ref 不推提交不触发。
2. 扫描范围 = 本次 push 给目标远端**新引入**的提交，语义参照 `git rev-list <待推引用> --not --remotes=<远端>`（具体实现归实现仓库）。
3. 平台 merge commit（服务端集成点产物）经 fetch 已存在于远端 ref，不是任何 push 新引入的内容，**天然出范围——不需要豁免条款**。本地 merge 是本地创作，正常受检。
4. 只查 author 不查 committer：rebase/cherry-pick/amend 天然改写 committer，查它会大量误报。
5. 残余边界：全新远端首发、本地长期未 fetch 导致 ref 视图陈旧时，远端已有提交可能被误判为新引入——降级为一次人为确认，方向安全。

### 6.2 漂移判定基准

1. 合法作者集合 = 当前 git config 身份 ∪ allowed roster。
2. 独立基准：**last-push baseline**。新引入提交的作者与本机上次 push 引入提交的作者不一致时，即使前者在合法集合内，也提示差异——它回答的是「上次推的人是不是这次推的人」，防御 config 被无意/有意改写后基准失效。
3. baseline 来自 reflog `update by push` 记录还原的上次 push 提交作者，不是 reflog 身份行（那是 ref 更新者 config，不等同提交作者）；实现细节归实现仓库验证。
4. 无可用记录时（首次推送、reflog 过期/gc）：本轮只提示不拦截。

### 6.3 两类检查门：结构矛盾硬报错，身份漂移人为确认

| 情形 | 机制行为 |
|---|---|
| 约束块内 roster 行之外存在 email 形 token（acting identity 取值嵌入） | **硬报错**——结构违规，与 config 是否一致无关 |
| 声明机制为 repo-local 但 repo config 不存在 user.*（且未声明过渡态） | **硬报错** |
| roster 存在多个权威位置或格式不可解析 | **硬报错** |
| 新引入提交作者不在合法集合内 | **暂停 + 人为确认**——可能是合法协作/换设备/代提交，机制不得独断 |
| 新引入作者与 last-push baseline 不一致但在合法集合内 | **提示 + 人为确认**（有意变更放行留痕；误改改正重推） |
| 首次推送/无 reflog | 仅提示，不拦截 |

人为确认的处置闭集：放行并留痕 / 加入 roster 后放行 / 统一改写后重推（历史改写，须确认远端是否已含该历史）/ 本次不推。确认结果与理由必须可被记录到 project decision_log——对应项目侧 obligation `drift-confirmation-recording`。

### 6.4 防回泄

已抹除/拒绝的身份细节不得写入任何会被提交的内容：检出详情只在对话中呈现，入库文本只写数量与处置结果。仅当用户选择「加入 roster」时该身份才可写入 roster 行。

## 7. opt-in 声明与 coverage 表达

<!-- normativity: normative -->

1. 项目 opt-in 本 Profile 是显式决策，记录在 decision_log；consumer 在 coverage `profiles` 数组机器登记（含 id/version/hash/spec_sha256/opt_in_source）。opt-in 证据优先级按 v2 设计第 6.3 节：当次显式输入 > decision_log 决策 > 持久化 coverage 再确认提示。
2. 本 Profile 的 obligations 在 coverage 中以 `scope: "git-identity-governance"` 分行报告；completion 独立于 core 维度（v2 设计第 8 节）。
3. 本 Profile 不提供 core capability 的默认 mapping（初版无补全）；`decision_log` 等 capability 的映射仍按 core 规则由项目或其他 profile 解决。

## 8. narrowing 陈述

<!-- normativity: normative -->

本 Profile 窄化 `core.git-collaboration`：

- core 要求「身份机制、push/merge 授权边界、远端传输政策的显式决策」；本 Profile 把其中身份机制细化为第 4 节 obligations 与第 6 节 conformance 条款。
- 窄化方向合法性的自查：不放宽 core 的任何 decision 证据要求；不允许 unknown 冒充 false；不免除批准证据；不替换任何 core capability 默认值。

## 9. 与现行实现/资产的矛盾处置（设计决议）

<!-- normativity: normative -->

以下三处是设计定案，activation 时按此执行；本 CR 只定案不实施。

### D1 `允许身份：` 机制存废

现存 author-drift-guard 的 hook 解析 AGENTS.md 中 `允许身份：<name <email>>` 行，属 roster 的一种格式。**处置：存而不动**——它不违反取值零硬编码（roster 是 layer-4 项目数据，见第 3 节）；其单一权威/机器可解析/留痕三性质是否满足 `allowed-roster-governance` 由该仓库自主评估演进。Profile 不要求它迁移，也不把它定为唯一合法格式；`identity-value-hygiene` 的结构性检测以「roster 行前缀可辨识」为前提，项目采用其他 roster 格式时须在 decision_log 声明其前缀/位置。

### D2 `assets/AGENTS.template.md` 约束区身份取值占位

现行模板第 7 行以取值形占位把 acting identity 写进约束区——违反取值零硬编码，且是 CR-0036 终审点名的漂移源（文档与 config 失步时自相矛盾）。**处置：activation 依赖项**——v2 activation 前模板约束区必须改造为机制+指针形式，形态示意（非最终文本）：

```markdown
> ⚠️ **贡献者身份约定**（Author Identity Policy）：身份机制=<repo-local config|其他机制>；
> 取值权威为 git config，本文不复制取值；允许身份名单（如有）权威位置见 <项目声明位置>。
> 详细记录、检查流程和变更日志见 GIT_GOVERNANCE（链接指向项目的 docs/GIT_GOVERNANCE.md）。
```

模板改造影响下游实例化项目，属 activation 阶段的明确范围，需在该阶段同次变更中单独呈现 diff。

### D3 本仓库自身约束区

本仓库 AGENTS.md 约束区当前嵌有本地作者身份取值（具体取值见本仓 AGENTS.md 约束区，本文不复制）。**处置：dogfooding 时改造**——触发器绑定：本仓库首次 opt-in 本 Profile 的决策（不晚于 v2 activation）时，约束区同步迁移为机制+指针形式；约束区变更按既有规则须当次明确授权，本 CR 不预授权。

## 10. implementation 边界

<!-- normativity: normative -->

1. conforming implementation 的最低行为要求即第 6 节 conformance 条款（含 6.4 防回泄）。hook/skill/CI 等载体选择、枚举措辞、交互细节归实现仓库。
2. author-drift-guard issue #1 的移交内容（新引入扫描语义 + last-push baseline）已被第 6.1/6.2 节吸收为协议层规范；该仓库是否/何时适配归其自主变更控制，本 Profile 的 activation 不以其适配为前置。
3. ai-signature-guard 与本 Profile 无依赖关系；未来 attribution 合并问题在各仓库与协议层另行评审。

## 11. 未决问题（设计内明示）

<!-- normativity: informative -->

1. roster 的机器位置是否需要协议级推荐默认（如项目治理文档专节）以提升 consumer 可发现性？初版不定，待首个 implementation 适配证据。
2. `git-identity-governance` 与未来 `git-transport-ssh-first`/`commit-message-zh-strict` 是否共用 umbrella `git-governance` 命名空间？待第二个 profile 设计时定。
3. AI 署名与 author identity 的 attribution 合并问题——见第 2 节，刻意保持 open。
