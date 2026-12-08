# 协议边界专项审计与外部调研报告

- 性质：临时产物（inbox）
- 状态：待归档
- 创建时间：2026-12-08T10:46:22+08:00
- 最近复核时间：2026-12-08T10:46:22+08:00
- 复核截止：2026-12-10T10:46:22+08:00
- 来源/委托：用户要求对 agents-md-authoring 做协议/实现边界专项审计与外部调研
- 吸收目标：待定（可能进入后续协议分层 CR；当前不是权威文档）
- 归档原因：专项审计与外部调研证据会被后续协议分层决策和配套解读反复引用，且跨工作区审阅有保留价值
- 拟归档路径：retained-inputs/2026-12-08-protocol-layer-audit.md
- 归档时间：2026-12-08T16:54:22+08:00
- 归档授权证据：用户指示（2026-12-08）：将调研分支三个文件放入永久保存的保存文件夹进行保存

> 落点更正：本 inbox 副本是正确的临时工作副本。此前把报告放入 `docs/audits/` 是误分类；`docs/` 是长期权威文档区，而本报告尚未经过保留或权威化授权。

- 日期：2026-12-08
- 分支：`docs/protocol-layer-audit`
- 审计对象：`main` / `d2aeb23` 时的仓库内容
- 报告性质：专项审计与调研报告；不是批准决策，不修改 skill 行为，不替代 CR/DECISIONS
- 触发问题：本项目是否应从“细节很多的指导型 skill”转向“本项目定义协议，具体实现由一组 skills/tools 承担”

## 1. 结论摘要

1. **用户指出的方向成立，而且已经不仅是风格问题，而是架构问题。** 当前仓库同时承担四种角色：协议/方法论、强意见治理 profile、参考实现工具箱、本仓库自我 dogfooding 工程。四者没有稳定的规范性边界，导致实现细节不断被提升为准协议。
2. **更合理的目标不是“删除细节”，而是把细节重新分层。** 细节可以保留，但必须标明它是：核心协议义务、可选 profile、参考实现、项目自身实例，还是外部 companion skill 的职责。问题不在于“写得细”，而在于“细的东西被默认为普遍约束”。
3. **推荐方向：核心协议最小化 + 可选 profiles + companion implementation skills。** 这与 EditorConfig、LSP、MCP、Conventional Commits/commitlint、devcontainers 等成熟模式一致。核心协议只定义语义义务、证据模型、版本/兼容规则和 fail-closed 行为；具体文件名、commit 语言、SSH-first、分支门禁强度、CR 编号、约束区标记等应成为可选择的 profile 或实现。
4. **不建议大爆炸式立即拆除。** 当前已有 `governance-contract.json` consumer 方向、35 个 CR、21 个脚本和大量测试。正确路径是先建立协议边界与分类，再做 contract v2 设计，最后按低风险边界逐步抽出实现。否则会把“分层问题”变成“兼容性事故”。
5. **contract v1.5.0 是细节上卷的最大放大器。** 它把大量具体路径写成 `target_path` 证据，并且 `validate_governance_contract.py` 会把 `required-files.md` 中出现的路径 token 反向要求纳入 contract。结果是：人类解释文档中的实现例子也会机械地变成准协议义务。

## 2. 审计范围与方法

审计范围：

- `skills/agents-md-authoring/SKILL.md`
- `skills/agents-md-authoring/references/`
- `skills/agents-md-authoring/assets/`
- `skills/agents-md-authoring/scripts/`
- `skills/agents-md-authoring/governance-contract.json`
- 本仓库 `docs/` 中与项目定位、架构、Git 治理、决策和变更控制相关的文件

方法：

1. 盘点协议性原则、项目特定偏好、模板实现、脚本实现和协议 conformance 工具的分布。
2. 对照项目自身 PRD 非目标：“不强制所有项目使用同一重型流程”。
3. 对照外部成熟格式/协议项目的分层方式。
4. 区分事实、推断和建议；本报告不实施任何重构。

## 3. 复杂度增长与内部张力

### 3.1 量化信号

截至审计基线：

- git 历史约 101 个提交、`docs/changes/` 下 35 个 CR、116 个 tracked files，总行数约 18,222。
- 首个提交约 2,137 行；当前仅 `skills/agents-md-authoring/` 就约 8,713 行。
- skill 内分布：`SKILL.md` 217 行、references 2,782 行、assets 712 行、scripts 4,393 行、`governance-contract.json` 609 行。
- `scripts/` 4,393 行，配套 `tests/` 2,377 行，合计约 6,770 行。这已经接近一个独立工具产品的体量，而不是轻量协议附属物。
- `governance-contract.json` v1.5.0 有 15 个治理项；`required_evidence` 中 `target_path` 出现 33 次，展开 `any_of` 后对应 36 个具体路径候选。

这些数字本身不是罪状；治理实验本来就会增长。但它们说明仓库重心已经从“指导协议”滑向“实现型治理平台”。

### 3.2 根 AGENTS 不是主要问题

本仓库根 `AGENTS.md` 约 99 行，仍在自身提出的启发式预算内。真正的问题不是根文件变厚，而是：

- skill 的规范层没有区分“普遍义务”和“本 profile 的实现选择”；
- contract 把路径和脚本实现机器化为准强制要求；
- 实施脚本、模板和 companion 逻辑不断把局部经验上升为默认治理项。

## 4. 关键审计发现

### F1（高）：核心文档骨架把一种实现布局误当成核心协议

`governance-contract.json` 的 `core.docs-skeleton` 要求以下精确路径作为证据：`AGENTS.md`、`README.md`、`docs/PRD.md`、`docs/ARCHITECTURE.md`、`docs/DEVELOPMENT.md`、`docs/TEST_PLAN.md`、`docs/PROJECT_DISCOVERY.md`、`docs/PROJECT_STATUS.md`、`docs/DECISIONS.md`。

但 `references/required-files.md` 同时承认“小项目可合并部分内容，但不能没有归属”。这两者在语义上冲突：

- 如果小项目把 PRD/ARCHITECTURE/TEST_PLAN 合并成一个文档，它可能满足“事实有归属”的协议义务；
- 但它会缺少 contract 要求的精确路径，机器覆盖判断仍是不完整。

这说明 contract 目前表达的是“推荐目录实现”，不是“核心协议义务”。核心义务应是：项目目标、结构、开发验证、状态、决策等事实必须有唯一权威归属；具体放在哪几个文件里应由项目或 profile 决定。

### F2（高）：参考实现脚本被写成了 required evidence，是最明显的层泄漏

`agents.constraint-mutation-guard` 要求目标项目存在 `scripts/check_agents_mutation.py`；同一 item 的 notes 又说它是“复制进目标项目的参考实现；目标项目可按实际调整路径与豁免”。

这句话自相矛盾：

- 如果它是参考实现，目标项目应可以用别的脚本、CI 服务、hook 或人工门禁实现同一义务；
- 如果精确路径是 required evidence，它就不再是参考实现，而是强制分发物。

正确协议表达应是：“约束区 mutation 必须有可审计授权机制和尽量机器化 tripwire”；脚本路径只能属于某个参考 profile 的默认实现。

### F3（高）：contract/required-files 双向防漂移机制会把例子机械上卷为协议

`validate_governance_contract.py` 的反向防漂移逻辑会从 `required-files.md` 的反引号中提取疑似路径 token，并要求这些 token 被 contract 的证据或资产覆盖。

这个设计原本是为了防止 contract 与人类解释漂移，但副作用严重：人类文档里一个示例路径、参考脚本名或模板路径，只要写法符合 token 规则，就会被机器解释为需要 contract 覆盖的治理对象。它缺少 EditorConfig 式“normative/informative”分离，也缺少“示例不等于义务”的语义标记。

因此，当前机制鼓励两种坏结果：

1. 文档作者不敢写具体例子，降低可理解性；
2. 或具体例子被不断纳入 contract，协议越来越重。

### F4（高）：多项用户/项目偏好被编码成默认普遍规则

以下内容是有价值的经验，但本质上都是可选 profile，不应作为所有目标项目的默认义务：

| 领域 | 当前细节 | 审计判断 |
|---|---|---|
| commit message | 中文摘要/正文、完整首行 72 显示列、正文最低 30 个非空白字符、必填 `验证：` section | 可成为 `commit-zh-conventional` profile；核心协议只应要求 commit 规则显式、可回看、可验证 |
| 远端传输 | SSH-first、OpenSSH alias 检查、HTTP(S) 例外 | 可成为 `git-transport-ssh-first` profile；核心协议只应要求传输/凭据选择显式、不得静默 fallback、不得泄露 secret |
| 分支并行 | 任何其他 base 为 main 的 open PR 都阻塞 feature 工作 | 可成为 `branch-strict-integration` profile；核心协议只应要求并行集成分叉时有明确 freshness/冲突/授权政策 |
| 约束区 | `CONSTRAINTS:BEGIN/END` 标记、D/CR 证据和 `check_agents_mutation.py` | 可成为 `constraint-zone-guard` profile；核心协议只应要求自约束文本的高风险 mutation 有明确授权 |
| CR/execution tracking | CR 编号、tracking issue 前缀、`Refs:` 组合引用、closeout 语义 | 可成为 `cr-tracking` profile；核心协议只应要求变更批准证据与中断恢复归属 |
| 运行时安装 | copy/link 语义、main worktree 锚定 | 可成为 runtime installation profile；核心协议只应要求 runtime 消费来源显式可知 |
| skill 布局 | 分发侧 `skills/<name>/SKILL.md` | 更接近 skill packaging spec/profile；不应混入 AGENTS 编写核心协议 |

这些规则对本用户/本生态可能仍然正确，但“正确经验”不等于“普遍协议”。

### F5（中高）：skill 吸收了过多相邻治理域

当前 contract 或 references 覆盖：UI 审核材料、运行时安装、release/versioning、branch integration、license、secrets、skill repo layout、CR 编号、PR tracking、Git transport、commit 编码等。这些领域都真实发生过分歧，但它们已经超出“如何写好 AGENTS.md”这个核心问题。

结果是 skill 变成“治理操作系统”而不是“AGENTS 编写协议”。这会带来三类成本：

1. 协议消费者必须理解大量与本项目无关的域；
2. 每增加一个真实事故，就倾向新增一个治理项/脚本/测试，形成不可逆膨胀；
3. companion skill 难以判断哪些是协议语义，哪些只是作者个人项目群的经验偏好。

### F6（中高）：实现体量已经适合独立演进，而非嵌在协议仓库中

`scripts/` 当前包含 commit、git policy、branch ownership、open PR gate、doc lifecycle、PR tracking、external status、project status、prepush、secrets、links、version、skill layout 等 21 个 Python 文件。它们的行为测试已经非常重。

这些实现有价值，但它们的演进速度、兼容性风险、平台差异和测试矩阵与“协议语义”不同。继续放在同一仓库会造成：

- 协议版本被实现 bug 牵着走；
- consumer 把参考脚本误当成协议强制行为；
- 本仓库 CI 主要验证工具箱，而不是协议 conformance。

### F7（中）：自我 dogfooding 已出现小漂移，说明“细节写死”难以维护

审计中确认以下实例：

- `assets/AGENTS.template.md` 仍鼓励把具体贡献者身份取值写进 AGENTS 约束区；这与“约束区承载稳定协议而非易变取值”的方向冲突。
- `docs/GIT_GOVERNANCE.md` 仍描述“当前不写入仓库本地 config，而是每次提交命令显式传入”；审计时本地仓库实际已有 repo-local `user.name/user.email` 配置。文档与现实已漂移。
- `references/principles.md` 中编号出现两个 `## 11`，最后“根文件长度预算与上下文成本”应为后续编号。这是小规模但典型的维护漂移。

这些不是要大修的具体任务，而是证明：越把易变取值和实现细节写进规范层，越容易失步。

### F8（中）：progressive disclosure 方向是对的，但“必读参考”仍会把细节拉回主上下文

Agent Skills 规范建议主 `SKILL.md` 保持较小，详细内容按需读取。当前 `SKILL.md` 本身 217 行并未失控，但它开头列出大量“必读参考”，并且 workflow 把 commit、Git、branch、CI、contract、脚本细节都揉在同一主流程中。实际效果是：即便文件物理分离，agent 仍倾向于把大量实现细节当作每次任务的默认上下文。

问题不在于引用存在，而在于没有按任务/角色分层：协议作者、companion consumer、目标项目 agent、脚本实现者需要的细节不同。

## 5. 哪些内容应留在核心协议

建议核心协议只保留“跨项目普遍成立、且不规定唯一实现”的义务：

1. **事实分类与权威归属**：项目事实、稳定约束、易变状态、政策、配置、运行结果、批准证据必须能区分，并指定权威位置。
2. **稳定与可变分离**：外部实时状态和过渡执行状态不得伪装成仓库内长期事实；需要时现场查询。
3. **单一权威来源**：同一事实不得多点手工同步；重复副本必须链接、生成或机器同步。
4. **政策/配置/结果分离**：不能把写了政策当作已配置，也不能把文件存在当作已验证/已批准。
5. **批准与豁免可追溯**：批准对象、范围、证据、替代方案和回滚边界必须能追踪； waived 与 not applicable 不得混用。
6. **高风险自约束 mutation 需要显式授权**：agent 不得用模糊指令静默改写约束自身的规则。具体标记、diff 方式和 checker 是实现。
7. **秘密与授权边界**：不得提交秘密；push/merge/release/远端设置等高风险操作必须显式授权。具体传输方式由项目决策。
8. **机器可读 coverage 与版本兼容语义**：consumer 应能逐项说明覆盖、unknown、waived、not applicable；unknown 不得被当成 false；版本/hash 漂移必须显式处理。
9. **规范性标记**：协议必须区分 normative、recommended、informative/example/profile，防止示例被当成义务。

这些义务不要求 `docs/PRD.md` 必须叫这个名字，也不要求 commit 必须中文，不要求 SSH-first，不要求某个脚本路径存在。

## 6. 哪些内容应改为启发式、profile 或实现

| 当前对象 | 建议新层级 | 理由 |
|---|---|---|
| 9 份核心 docs 精确文件名 | `docs-skeleton-standard` profile | 文件名是实现布局；核心义务是事实归属 |
| 中文 commit、72 列、30 字符、`验证：` | `commit-zh-conventional` profile + checker | 强用户偏好，非普遍协议 |
| SSH-first/OpenSSH alias 检查 | `git-transport-ssh-first` profile + checker | 网络/平台偏好；核心是显式传输和凭据边界 |
| open-main-PR gate、ownership registry、integration queue | `branch-strict-integration` profile + tools | 严格并行策略，适合部分项目，非所有项目 |
| CONSTRAINTS 标记和 mutation checker | `constraint-zone-guard` profile + reference implementation | 是一种有效机制，不是唯一机制 |
| CR 模板、tracking issue、`Refs:` 组合引用 | `cr-execution-tracking` profile + tools | 适合高变更控制项目；小项目可裁剪 |
| PROJECT_STATUS 精确 section/checker | `status-liveness` profile + checker | 活状态原则可入核心，精确格式属实现 |
| runtime copy/link/main worktree | `runtime-installation` profile | 只适用于 installed runtime asset，且项目决策差异大 |
| skill 源仓库布局检查 | skill packaging profile/spec | 属于 skill 分发生态，不属于 AGENTS 编写核心 |
| markdown links/secrets/version 检查脚本 | repo hygiene implementation tools | 通用工具，不是协议本身 |
| UI 审核材料 | product review profile | 只适用于 UI/产品项目，且与 AGENTS authoring 是相邻域 |

## 7. 外部成熟项目怎么做

### 7.1 AGENTS.md 官方格式

来源：<https://agents.md/>

要点：

- AGENTS.md 是“simple, open format”，本质上只是标准 Markdown；FAQ 明确没有 required fields。
- 它定义的是放置位置和生态共识：给 agent 一个可预测的入口；嵌套时最近的文件优先，用户显式指令最高。
- 官方站点列出很多可写内容，但不把任何内容结构强制为 schema。

启示：AGENTS.md 本身是“载体/入口”，不是治理系统。若本项目要定义协议，应定义“如何治理项目指令与证据”的语义，而不是把某一种项目治理操作系统塞回 AGENTS.md。

### 7.2 Agent Skills specification

来源：<https://agentskills.io/specification>、<https://github.com/agentskills/agentskills/tree/main/skills-ref>

要点：

- 只强制 skill 目录至少包含 `SKILL.md`，frontmatter 中 `name`/`description` 等少数字段有硬约束；body 没有格式限制。
- `scripts/`、`references/`、`assets/` 都是可选组织约定。
- 明确 progressive disclosure：metadata 常载、instructions 触发时加载、resources 按需加载。
- `skills-ref` 是 reference library，并明确“demonstration purposes only, not production”。

启示：成熟格式会把“格式规范”和“参考实现/客户端实现”分开，并且明确参考实现不是生产强制标准。本项目的 scripts 也应这样标记，不能让参考实现变成 required evidence。

### 7.3 Model Context Protocol（MCP）

来源：<https://modelcontextprotocol.io/docs/draft/learn/architecture>

要点：

- MCP 明确拆分 Specification、SDKs、Development Tools、Reference Server Implementations。
- 它声明自己只关注 context exchange protocol，不规定 AI 应用如何使用 LLM 或管理上下文。
- 数据层/传输层分离，server 只提供聚焦能力，复杂 orchestration 留给 host。

启示：本项目也需要类似 scope statement：协议定义治理语义和 consumer 交互，不规定每个项目如何实施 Git、commit、branch、UI 审核。实现工具应作为独立 SDK/server/tooling 层演进。

### 7.4 EditorConfig

来源：<https://spec.editorconfig.org/>

要点：

- 规范明确区分 file、core、plugin、editor 四类角色。
- core 只解析并提供 key-value；plugin 决定如何把值应用到具体 editor。
- core/plugin conformance 分别由独立 test repositories 验证。
- core 必须接受并报告未知 key，plugin 忽略不支持的 key，从而支持向前兼容。

启示：这是“协议 + 解析核心 + 平台实现 + conformance tests”的成熟范式。本项目可借鉴：contract evaluator 类似 core，implementation skills 类似 plugins，coverage artifact 类似交换格式；未知扩展不应直接 fail，除非是未知必填语义或版本不兼容。

### 7.5 Language Server Protocol（LSP）

来源：<https://microsoft.github.io/language-server-protocol/specifications/lsp/3.19/specification/>、<https://microsoft.github.io/language-server-protocol/overviews/lsp/overview/>

要点：

- LSP 用 capabilities 表达 client/server 各自支持哪些能力，而不是假设所有实现支持全部功能。
- 具体如何把 server 集成进某个开发工具，协议留给 tool implementor。

启示：本项目 contract 应从“精确路径存在”升级为“能力/义务与映射”：目标项目可以用任意文件、脚本或平台机制满足 capability，只要 coverage 能说明映射和证据。

### 7.6 Conventional Commits 与 commitlint

来源：<https://www.conventionalcommits.org/en/v1.0.0/>、<https://github.com/conventional-changelog/commitlint/blob/master/%40commitlint/config-conventional/README.md>

要点：

- Conventional Commits 本身是轻量规范：type/scope/description/body/footer，只规定少量核心语义。
- `@commitlint/config-conventional` 明确承认自己“beyond the specification”：它额外限制 type enum、长度、大小写等；这些规则是 narrowing，不是 spec 本身，用户可以 override。

启示：这是最贴近本项目 commit 治理的成熟模式。中文正文、72 显示列、30 字正文、`验证：` section 都可以存在，但应作为命名 profile 明确“收窄协议”，不能伪装成所有项目的核心义务。

### 7.7 devcontainers

来源：<https://github.com/devcontainers/spec>、<https://github.com/devcontainers/spec/blob/main/docs/specs/supporting-tools.md>

要点：

- spec repository 与 reference implementation CLI 分离。
- 工具特定属性放入 `customizations.<tool>` 命名空间，而不是污染核心 schema。

启示：本项目也需要 profile/extension namespace。项目特定或工具特定规则应进入明确命名空间，不能挤进 core items。

### 7.8 pre-commit

来源：<https://pre-commit.com/>

要点：

- pre-commit 是 hook 编排框架；具体检查由外部 hook repositories 提供，项目通过 config 选择。
- repo-local hooks 是例外路径，不是默认分发模式。

启示：`check_prepush.py` 可以保留为编排器，但不应把所有政策实现都固化在协议仓库。成熟模式是编排器与检查实现解耦。

### 7.9 AGENTS.md 上下文成本研究

来源：<https://arxiv.org/abs/2602.11988>

要点：ETH Zurich 研究未发现 repository-level context files 普遍提升任务成功率，且平均增加超过 20% 推理成本；指令会被较好遵循，但仓库概览类内容帮助有限。

启示：协议应减少默认必读内容，把详细规则转为按需加载的 profile/reference。越多“可能有用的细节”进入默认上下文，越可能增加成本而没有收益。

## 8. 推荐目标架构

```text
第 0 层  AGENTS.md 格式/生态（外部事实）
        只提供可预测入口与加载共识；本项目不拥有这一层。

第 1 层  agents-md governance protocol（本项目应收窄成的核心）
        语义义务、事实分类、证据类型、coverage、版本兼容、fail-closed、
        conformance evaluator/test vectors。不规定唯一文件名/脚本/语言/分支策略。

第 2 层  named governance profiles（可选、可版本化）
        docs-skeleton-standard、commit-zh-conventional、git-transport-ssh-first、
        branch-strict-integration、constraint-zone-guard、cr-execution-tracking 等。
        profile 可以收窄 core，但不得与 core 冲突；项目显式 opt-in。

第 3 层  implementation skills/tools（ companion skills 或独立仓库 ）
        commit checker、git policy checker、branch gates、doc lifecycle checker、
        prepush orchestrator、secrets/links/version/skill-layout checkers、hooks。

第 4 层  目标项目自身 AGENTS/docs/config/scripts
        项目根据事实选择 profile、记录批准、配置实际实现。
```

对用户设想的修正：不是简单“本项目做协议，skills 做实现”二分，而是更精确的四层——**协议、profiles、实现、项目实例**。如果只二分，很多强意见经验仍会无处安放，最后又会挤回协议层。

## 9. contract v2 的方向性建议

以下是设计建议，不是已批准方案：

1. **core items 只表达语义 capability/obligation。** 例如“决策证据有权威位置”，而不是“必须存在 `docs/DECISIONS.md`”。
2. **引入 profiles。** 每个 profile 独立命名、版本化、hash 化；coverage 记录项目 opt-in 了哪些 profiles。profile 可以提供默认路径映射和资产。
3. **target_path 只在 profile/project mapping 层生效。** core 不因目标项目没有 `docs/PRD.md` 而失败；core 只问“项目目标/范围/非目标是否有权威归属”。
4. **给每条规则增加 normativity。** 至少区分 `normative` / `recommended` / `informative` / `example` / `profile`。双向防漂移只应扫描 normative 条目，不应扫描例子。
5. **保留 conformance 工具在协议仓库。** `evaluate_governance_contract.py`、test vectors、coverage schema/validator 类似 EditorConfig core tests，应该留下；项目扫描器/检查器应外移或降级为参考实现。
6. **向前兼容策略显式化。** 对未知可选字段/扩展 namespace，consumer 应能忽略或记录；对未知必填语义、未知谓词和 MAJOR 不兼容仍 fail closed。
7. **v2 应是 MAJOR 变更。** 因为 required evidence 语义从路径/实现转向能力/映射，这不是 v1.x 可兼容修补。

## 10. 拆除/外移候选与建议粒度

### 10.1 应保留在协议仓库

- `governance-contract.json`（重设计后）
- `references/governance-contract.md`
- `scripts/evaluate_governance_contract.py`
- `references/governance-contract-test-vectors.json`
- `references/governance-coverage.schema.json` / example / validator
- `validate_governance_contract.py`（但防漂移规则需改成只认 normative 条目）
- 最小化的 principles/protocol 文档

这些属于协议语义和 conformance，不是项目实施细节。

### 10.2 应优先外移或明确降级为参考实现

| 候选 | 建议归属 |
|---|---|
| `check_commit_messages.py` | commit profile implementation |
| `check_git_policy.py` | git transport/identity profile implementation |
| `check_branch_ownership.py` / `check_main_pr_gate.py` | branch integration implementation |
| `check_doc_lifecycle.py` / `check_pr_tracking.py` | CR/docs lifecycle implementation |
| `check_project_status.py` / `check_external_status.py` / `report_project_status.py` | status/liveness implementation |
| `check_prepush.py` | 本地/CI quality gate orchestrator，依赖具体 profile |
| `check_markdown_links.py` / `check_secrets.py` / `check_version.py` | repo hygiene/release utilities |
| `check_skill_repo_layout.py` | skill packaging implementation |
| `install.ps1` / `install.sh` | 分发/安装 tooling，不属于协议语义 |

### 10.3 不建议过度拆碎

不建议一开始就“一脚本一 skill”。更稳妥的第一步是抽出一个 `agents-md-governance-tools` companion（或少数几个领域 tools skills），先验证边界、版本、测试和安装方式，再按真实使用压力拆分。

已经存在的 `author-drift-guard` 和 `ai-signature-guard` 是正确方向的先例：它们把行为层 + hook 层的特定实现独立出来。本项目不应反向吸收它们的职责。

## 11. 建议迁移路径

### Phase 0：本次审计（当前）

只形成报告和分支，不修改 skill 行为，不批准新协议。

### Phase 1：协议边界修正 CR（建议优先）

在不外移实现的前提下，先做低风险边界修正：

1. 标记当前 scripts/assets 为 reference/informative，除非明确被某个 profile 选用。
2. 修正 contract 中脚本路径作为 required evidence 的矛盾。
3. 解决“小项目可合并文件”与 core exact paths 的冲突。
4. 修正已发现的本仓库漂移（身份机制描述、principles 编号等）。
5. 收窄 `SKILL.md` 主流程，把具体实现选择移到 profile 文档。

### Phase 2：contract v2 设计 CR

设计 core capability + profiles + mapping/evidence 模型，评估对 `ai-project-discovery` consumer 的迁移影响。此步必须先有兼容/迁移策略，再实施。

### Phase 3：实现拆分 CR

先抽一个 companion tools skill/repo，迁移最清晰的实现与测试；协议仓库只保留 conformance 工具和最小示例。完成 dogfood 后再评估是否继续拆成多个领域 skills。

### Phase 4：v1 生命周期管理

明确 contract v1.5.x 的维护/弃用窗口；consumer 未迁移前不得突然删除兼容入口。所有破坏性行为走 MAJOR 版本和迁移文档。

## 12. 需要用户决策的问题

1. **目标形态是否接受为“核心协议 + profiles + implementation companions”？** 本报告认为这比单纯“协议/实现二分”更完整。
2. **实现拆分的初始粒度**：先一个 `agents-md-governance-tools` companion，还是直接拆多个领域 skills？本报告倾向先一个，避免碎片化。
3. **contract 演进策略**：是否接受 v2 MAJOR 重新设计 core evidence 语义？本报告认为必要，因为 exact-path-as-core 是根设计问题；但应给 v1 consumer 迁移窗口。

## 13. 审计意见

**结论性意见：应按用户指出的方向调整，但不应把“启发式化”理解为放弃机器可检查性。**

正确做法是：

- 核心协议继续强硬，但只管语义不变量；
- 具体策略变成显式 opt-in profile，仍可机器检查；
- 实现工具独立演进，仍可提供高置信门禁；
- 目标项目 AGENTS.md 只记录本项目选择了哪些协议/profile/实现，以及事实/批准/状态的权威入口。

这比当前“所有经验默认上卷为普遍治理项”的模式更符合成熟协议生态，也更符合本项目自己的核心原则：根文件克制、事实单一权威、按项目规模裁剪、机器化但不虚构。
