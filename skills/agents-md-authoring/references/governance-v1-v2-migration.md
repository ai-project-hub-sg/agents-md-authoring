<!-- artifact-status: design-not-active -->

# Governance Contract v1→v2 迁移设计

> ⚠️ **状态：design-not-active**。本文件是 CR-0038 的迁移设计草案，供 review。
> 它不描述已发生的迁移：active 协议仍是 v1.x（`governance-contract.json` + `references/governance-contract.md`），
> 本文不接入 `SKILL.md` 按需路由。v2 activation 前，本文所有步骤都只是设计。

## 权威边界

| 内容 | 权威来源 |
|---|---|
| v2 四层对象、schema 骨架、capability/mapping、Profile 框架、normativity、兼容规则 | `references/governance-contract-v2.md` |
| 本文件：v1→v2 处置矩阵、并存/切换/回滚、consumer 迁移、provided_assets 跨阶段处置 | 本文件 |
| 身份治理 Profile 规则正文 | `references/profiles/git-identity-governance.md` |

## 1. 迁移总原则

<!-- normativity: normative -->

1. **additive only**：v2 artifact 的引入不得覆盖、重命名或删除 v1 active artifact（`governance-contract.json` 及 v1 scripts/references）；v1 在兼容窗口内保持完全可用。
2. **consumer 验证平行化**（2026-12-23 修订，依据 D-0043）：consumer validation 是与 activation 平行推进的验证轨道，不再构成 active 切换的阻塞性前置；activation 后发现的协议缺陷经外部 issue 报告、fix 分支与 spec PATCH 版本向前修正。v1 退役（Phase 4）不属于本 CR 范围，不由 Phase 2/3 预批准。（原文「consumer 先行：任何 active 切换以至少一个 consumer 完成 v2 支持并验证为前置」被本修订取代；Phase 4 前置条件不在本修订范围内，届时按变更控制评估。）
3. **双栈可辨**：coverage artifact 显式记录 `protocol.major`；禁止把 v1 artifact 静默当 v2 消费或反向。
4. **回滚方向安全**：v2 activation 后若发现阻断缺陷，consumer 可回退 v1 消费路径，因为 v1 artifact 始终未被破坏。
5. **无大爆炸**：Phase 2（设计/实施 v2 artifact）、Phase 3（业务脚本迁往工具仓）、Phase 4（v1 退役）顺序执行，不合并。

## 2. v1.6.0 十五治理项处置矩阵

<!-- normativity: normative -->

处置类别含义：

- **core**：进入 v2 core obligations（语义重构后，非 1:1 平移）；
- **profile**：进入命名 Profile（pilot 或后续候选），opt-in 生效；
- **tool**：成为 implementation tool 职责，不再是协议义务本体；
- **adjacent-spec**：归属于相邻生态规范（如 Agent Skills 布局标准），协议最多引用；
- **informative**：降为启发式/编写指导，不产生机器义务。

| # | v1 治理项 | 去向 | 具体处置 | 净变化（级别/证据） |
|---|---|---|---|---|
| 1 | `core.docs-skeleton` | **core（重构）+ informative** | 拆为 `core.agent-entry-document`（capability `agent_entry_document`，默认 `AGENTS.md`）、`core.single-authority`、`core.change-control`；七文件标准骨架降为 informative 编写指导，未来可由 docs-standard 类 profile 承载 | **丢弃**：`README.md` 路径证据（判据见 v2 设计 §4.1 后果判据）；**降级**：七文件骨架义务 → informative；**形式变化**：target_path → capability，语义持平 |
| 2 | `git.commit-governance` | **core（瘦身后）+ 多 profile** | core 保留 `core.git-collaboration`（仅 decision 证据：身份机制/push 授权/传输政策）；中文 commit/72 列/`验证：` 细则 → 未来 `commit-message-zh-strict` profile；身份治理 → pilot profile `git-identity-governance`；SSH-first 传输细则 → 未来 `git-transport-ssh-first` profile；`docs/GIT_GOVERNANCE.md`/`docs/COMMIT_MESSAGES.md` 路径 → 各 profile 的默认 mapping，不再是 core 证据 | **降级**：两个路径证据移出 core（仅 opt-in profile 后恢复约束）；decision 证据语义持平 |
| 3 | `info.single-authority` | **core（语义）+ profile（机制）** | 「每条事实唯一权威」进入 `core.single-authority`；registry 机械设施（`INFORMATION_AUTHORITY.md`/`authority-registry.json` 路径与格式）→ 未来 `docs-authority-registry` profile | **升级**：recommended+conditional → core 无条件。理由：它本就是 AGENTS 模板核心不变量第 2 条，v1 的 recommended 是低估。**降级**：registry 机械设施 → profile |
| 4 | `agents.constraint-mutation-guard` | **core + tool** | 语义义务进入 `core.constraint-integrity`（mutation 授权标准 + 只窄化不变量）；`check_agents_mutation.py` → implementation tool，永不再是证据 | 语义持平（decision 证据保留）；脚本证据在 v1 已随 CR-0037 退出，矩阵仅追认 |
| 5 | `agents.domain-rules` | **core（不变量）+ profile（模式）** | 「分层规则只窄化不豁免」并入 `core.constraint-integrity`；`docs/agent-rules/` 布局与模板 → 未来 `agents-domain-rules` profile | **降级**：`docs/agent-rules/` 路径证据移出 core；不变量部分持平 |
| 6 | `ci.quality-policy` | **core（原则）+ profile（细则）** | 「外部可变事实现场查询」进入 `core.external-fact-freshness`；CI 政策文档细则与 `docs/CI_CD.md` 路径 → 未来 `ci-cd-policy` profile；`check_project_status.py`/`check_external_status.py` → tools | **升级**：conditional → core 无条件（原则适用于一切项目）；**弱化**：`external_query`「CI 结果必须现场查询」→ human_review「不冻结当前值、入口明确」——弱化理由：external_query 语义在 unconditional core 中无法成立（无 CI 项目无外部系统可查），原则性要求由 human_review 承担，具体 CI 查询义务归 `ci-cd-policy` profile |
| 7 | `release.versioning` | **profile** | VERSION/CHANGELOG/VERSIONING.md 是高标准发布方法论，非普遍核心 → 未来 `release-versioning-semver` profile；`check_version.py` → tool | **降级**：整体移出 core，仅 opt-in 后生效 |
| 8 | `runtime.install-source` | **profile** | copy/link 一等语义与显式决策要求 → 未来 `runtime-install-source` profile（受众限于 installed-runtime-asset 项目） | **降级**：整体移出 core |
| 9 | `skill.repo-layout` | **adjacent-spec + tool** | 复数 `skills/` 布局是 Agent Skills 生态事实标准，归相邻生态规范；`check_skill_repo_layout.py` 为实现 tool；可选未来 profile 做薄包装引用生态规范 | **降级**：协议义务 → 相邻规范+tool 执行；选择不采用该生态布局的项目不再被协议判错 |
| 10 | `branch.parallel-governance` | **profile** | ownership/freshness/open-main-PR 门禁是重型高标准 → 未来 `branch-parallel-governance` profile；脚本 → tools | **降级**：整体移出 core |
| 11 | `license.distribution` | **core（重构）** | 进入 `core.license`：capability `license_file`（core 默认 `LICENSE`/`COPYING` any_of，overridable）+ decision 证据 + human_review「license 文件与包元数据（如存在）声明一致；若存在 README 亦须一致」；许可证选择是分布式项目的不可让渡底线 | 语义持平：一致性 human_review 保留；target_path → capability 形式变化 |
| 12 | `security.secrets-hygiene` | **core（不变量）+ profile + tool** | 「不提交 secrets」不变量进入 `core.secrets-hygiene`；`SECURITY.md`/`THREAT_MODEL.md` 路径 → 未来 `security-threat-model` profile；`check_secrets.py` → tool | **升级**：conditional(`security_sensitive`) → core 无条件，且「不提交 secrets」作为义务本身是**新增**（v1 只有路径证据，无此义务陈述）。理由：它是模板核心不变量第 4 条，适用面本就无条件。**丢弃**：`.gitignore` 机器证据（存在性检查价值低，secrets 扫描归 tool） |
| 13 | `ui.review-materials` | **profile** | WIREFRAMES/DESIGN_SPEC/PRODUCT_BASELINE/REVIEW_GUIDE 材料集是 UI 项目高标准 → 未来 `ui-review-materials` profile；语义底座已由 `core.change-control` 覆盖 | **降级**：材料集整体移出 core；批准证据语义由 change-control 兜住 |
| 14 | `deploy.deployment` | **profile** | 部署边界文档 → 未来 `ci-cd-policy` 或独立 deployment profile（实施时定归属） | **降级**：整体移出 core |
| 15 | `docs.lifecycle-consistency` | **profile + tool** | CR/D/T 编号一致性机械设施 → 未来 `docs-lifecycle-consistency` profile；`check_doc_lifecycle.py` → tool；`docs/DECISIONS.md` 不再作为 core 路径证据（`decision_log` capability 由项目显式映射或 profile 默认补全） | **降级**：编号一致性机械设施移出 core；**替代**：`docs/DECISIONS.md` 路径 → `decision_log` capability（语义等价但更一般） |

矩阵使用规则：

1. 「未来 profile」是本设计的去向登记，不是批量立项承诺；每个 profile 的实施届时逐个评审。
2. v2 core 初始义务集与谓词集以 `governance-contract-v2.md` 第 5/10 节为准；本矩阵只解释 v1 项的去向映射，不构成第二份 core 清单。
3. 若实施中发现某 v1 项无法按本矩阵安置，停止并回到用户 review，不得静默改道。

### 2.1 v1 谓词处置

| v1 谓词 | v2 去向 |
|---|---|
| `uses_git`、`public_or_distributed`、`uses_agents_constraints` | 留在 core（各服务一条 core obligation） |
| `long_lived_project`、`multi_doc` | 随 docs/registry/lifecycle 类 profile 迁移 |
| `installed_runtime_asset`、`library_cli_or_skill` | 随 release/runtime 类 profile 迁移 |
| `ships_agent_skills` | 随 skill 分发类 profile/相邻规范集成迁移 |
| `has_ui`、`uses_ci_or_release`、`has_deployment`、`multi_branch_parallel`、`multi_domain`、`security_sensitive` | 随各自域 profile 迁移 |

core 谓词从 14 收敛到 3，即 F5（谓词爆炸半径）的根因修复证据：未来某域新增谓词只影响 opt-in 该 profile 的项目。

## 3. 并存与切换时序

<!-- normativity: normative -->

```text
Phase 2a（本 CR，设计）        v1 active；v2 设计文档 design-not-active
Phase 2b（v2 implementation，CR-0038 实施阶段）
                              v1 active；core.json/schema/evaluator 落稿于仓库根
                              contract-draft/v2/（skill-root 分发树之外，不分发不发现）；
                              prose 首行 artifact-status 标记在落稿同一提交中移除，
                              此后 artifact 与 prose 字节冻结；consumer 开始双栈开发
Phase 2c（consumer 迁移验证）   v1 active；ai-project-discovery 双栈可用；
                              dogfooding 经显式路径输入指向 contract-draft/v2/ 产生 v2 coverage 证据
Phase 2d（v2 activation）      artifact 从 contract-draft/v2/ 移入 <skill-root>/contract/v2/
                              ——仅此一步位置移动，不改任何字节，draft 期 hash 证据真实传递；
                              v1 仍 active——进入兼容窗口
Phase 3（工具仓迁移）          v1 仍 active；业务脚本双存在（见第 5 节）
Phase 4（v1 退役）             前置：consumer 迁移完成 + dogfooding 证据 +
                              每个 v1 项要么有可用等价 profile、要么有用户显式接受
                              覆盖降级的决策记录；不属于本 CR 范围
```

1. Phase 2b/2c/2d 的划分是设计指导，实际执行的工作打包可以合并或进一步拆分。（2026-12-23 修订，依据 D-0043：）「consumer 验证先于 activation」顺序解除——consumer validation 改为与 activation 平行推进的验证轨道，不再构成 activation 前置；activation 后发现的协议缺陷按 issue → fix 分支 → spec PATCH 版本向前修正。「activation 先于 v1 任何削弱」顺序保留，不可颠倒。
2. activation 的权威定义在 v2 设计第 2.2 节（仅此一处，本节不重述）：artifact 位置移动是唯一 artifact 变更；SKILL.md 路由接入与 `governance-contract.md` 边界小节改写是伴随的仓库文档 wiring，在 activation 同次变更中呈现 diff 但不属 artifact 变更。激活前任何文档不得把 v2 描述为现行义务。
3. **activation 对存量项目的影响如实披露（修正上轮高估）**：v1 coverage artifact **没有 `protocol` 字段**——存量 v1 项目的 pin 只能靠发现协议的 `companion.contract_version` 主版本回退推导，且前提是该项目的 v1 coverage **确实被持久化保存**（v1 允许不保存）。因此 activation 后：(a) 保存了 v1 coverage 的项目自动 pin 到 1，升级是显式决策；(b) 未保存 v1 coverage 的项目无 pin 证据，默认按 v2 评估，须一次性完成 `decision_log` capability 映射等接入动作——这个一次性成本是 activation 的真实代价，consumer 迁移指南必须以醒目方式告知；(c) 项目级 pin 的最可靠形态是 decision_log 中的显式协议版本决策，迁移指南应引导存量项目在 activation 前写入该决策而非依赖 coverage 残留。

## 4. consumer 迁移路径（以 ai-project-discovery 为首个验证对象）

<!-- normativity: normative -->

ai-project-discovery 当前 v1 依赖点（现场核查事实）：

| 依赖点 | 位置/形态 | v2 迁移要求 |
|---|---|---|
| `SUPPORTED_CONTRACT_MAJOR = 1` | `scripts/governance_contract.py` 常量 | 改为支持集合 `{1, 2}` 或双栈分派；v2 消费路径与 v1 并存 |
| companion 定位 | 按 v1 最低协议在宿主技能库找 `agents-md-authoring`，读 `<skill-root>/governance-contract.json` | 按 v2 设计第 2.2 节完整优先级实现：显式输入 > decision_log 协议决策 > 持久化 coverage 推导（`protocol.major`，缺失时回退 `companion.contract_version` 主版本）> 默认 prefer-v2；coverage 必须记录 `selected_by`/`pin_ref` |
| v1 evaluator/validator 调用 | 动态调用 `<skill-root>/scripts/evaluate_governance_contract.py` 与 `validate_governance_coverage.py` | v2 路径改为 `contract/v2/` 下工具；双栈期按所消费 artifact 的 major 分派 |
| coverage schema v1 | 生成/校验 schema_version 1.x artifact | v2 生成 schema_version 2.x artifact（骨架见 v2 设计第 8.1 节），含 `protocol.major`、`mappings`、`profiles` |
| 动态枚举 items | 逐项枚举 contract items 生成覆盖矩阵 | v2 改为枚举 obligations + capabilities + 启用 profiles；`decision_log` 等无默认 capability 必须向用户询问映射 |
| 渲染逻辑 | 由 coverage 生成 Markdown Review Packet | 渲染源升级为 v2 artifact；core/profile 分维度 completion 分别呈现 |

迁移步骤设计：

1. consumer 仓库自建 CR，先加 v2 发现与解析（只读），不动 v1 路径。
2. 实现 v2 三态求值与 capability/mapping 处理，用 `contract/v2/test-vectors.json` 自检。
3. 双栈运行：同项目分别产出 v1/v2 coverage，人工比对差异清单。
4. dogfooding：在真实项目（含本仓库自身）完成至少一轮 v2 覆盖生成与人工审核。
5.（2026-12-23 修订，依据 D-0043：）以上证据清单仍作为 consumer validation 验收口径继续收集，但不再构成 activation 前置；activation 后发现的协议缺陷经 fix 分支与 spec PATCH 版本向前修正。activation 后 consumer 按发现协议优先级消费（无 pin 证据时默认 v2），v1 pin 与显式回退入口保留。

约束：consumer 仓库的实现节奏与技术路线归该仓库自主变更控制；本设计只定义协议侧接口与验证证据要求，不规定其代码结构。

## 5. provided_assets 跨阶段处置

<!-- normativity: normative -->

v1 现实：`provided_assets.scripts` 逐条登记本仓 scripts 相对路径，且 `validate_governance_contract.py` 校验这些文件在本仓存在。Phase 3 要把业务脚本迁往 `agents-md-governance-tools`。不处理会产生两类断裂：v1 校验器在脚本物理搬走后全部失败；v2 profile 若照抄路径引用则重蹈死绑。

规则：

1. **v1 兼容窗口内业务脚本物理留在本仓**。Phase 3 的迁移方式是「复制到工具仓 + 本仓副本冻结」双存在：工具仓成为开发 home，本仓副本只保留冻结快照并标注不再演进；脚本在本仓的物理移除只能发生在 Phase 4 v1 退役。
2. 双存在期间业务脚本的实质修改只在工具仓进行；本仓副本的安全级修复例外需当次决策记录。
3. **v2 资产模型改为逻辑描述符**：core/profile 的 `assets.tools` 用 `id + kind + availability + reference_location` 表达（v2 设计第 6.1 节），不验证文件存在于消费者本仓；资产是援助不是证据，tool 缺失不构成 obligation 失败。
4. `references`/`templates` 类资产仍随 companion 分发，可继续用仓内相对路径；它们的物理存在性由 companion 自身质量检查保证，不进入 consumer conformance 判定。
5. v1 `provided_assets` 在兼容窗口内不再新增条目；v1 侧只做缺陷修复，不做资产扩建。

## 6. coverage 迁移与保留

<!-- normativity: normative -->

1. 双栈期项目可以同时持有 v1/v2 两份 coverage artifact，或只持有其一；v2 artifact 的 `protocol.major` 显式消除歧义，v1 artifact 无该字段、由 `companion.contract_version` 主版本识别（发现协议回退链见 v2 设计第 2.2 节）。
2. v1 artifact 不升级为 v2：v2 coverage 由 consumer 按 v2 协议重新生成，不做机械格式转换（mapping/profile 维度无法从 v1 数据推出）。
3. 项目既有 v1 coverage 在切换后作为历史审核证据保留或废弃，归项目决策；consumer 不得把它当 v2 证据引用。
4. waived/not_applicable/unknown 的既有批准证据在 v2 重新生成时应由人工复核迁移，不自动继承——豁免的适用范围可能因处置矩阵改变。

## 7. companion 自身（本仓库）迁移注意

<!-- normativity: normative -->

1. `assets/AGENTS.template.md` 现行约束区模板把作者身份取值以 `<name> <<email>>` 形占位写入约束区（第 7 行）。pilot profile 确立「取值零硬编码 + 机制/指针式约束块」后，模板须在 v2 activation 前完成改造或明确迁移路径；该改造是 activation 的依赖项，另见 profile 设计文档第 9 节。本 CR 只登记依赖，不改模板。
2. 本仓库自身 AGENTS.md 约束区当前嵌有本地作者身份取值。本仓库 opt-in pilot profile（dogfooding）时，约束区须按 profile 改造为机制+指针形式——约束区变更须按既有规则单独明确授权，不在 Phase 2 任何 CR 中预授权。
3. `references/git-identity-and-remote-transport.md` 中属 profile 层的高标准细则（身份机制枚举、漂移处置），在 profile 激活后从该 reference 降级为指向 profile 的引用，避免双权威；核心初始化规则（首次提交显式确认身份）留 core 语义。具体文本迁移在 activation 阶段实施。
4. `SKILL.md` 在 activation 前不得新增任何指向 v2 设计文档的路由入口；activation 阶段才接入路由。activation 时还须同步修正两处正文（否则变成假陈述）：(a) 「`scripts/` 分两层：协议一致性工具（`evaluate/validate_governance_*`……）」——v2 协议工具位于 `contract/v2/` 而非 scripts/；(b) 「v1.x 中它是推荐而非强制格式」（coverage）——v2 对 consumer 已升级为必需互操作格式。两处修改在 activation 同次变更中呈现 diff。

## 8. 回滚与失败处置

<!-- normativity: normative -->

1. Phase 2a/2b 全部产物是文档与新文件，`git revert` 即可回滚，不影响 v1。
2. v2 activation 后回滚：consumer 切回 v1 消费路径即可（v1 artifact 从未被破坏）；artifact 位置回退（移回 `contract-draft/v2/`）。
3. 任何阶段发现 v1/v2 语义冲突且无法在本设计框架内解释：停止推进，标记冲突，回到用户 review。
