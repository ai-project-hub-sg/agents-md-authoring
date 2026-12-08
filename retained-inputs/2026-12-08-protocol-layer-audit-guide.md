# 协议边界审计报告配套解读

- 性质：临时产物（inbox）
- 状态：待归档
- 创建时间：2026-12-08T10:48:00+08:00
- 最近复核时间：2026-12-08T10:48:00+08:00
- 复核截止：2026-12-10T10:48:00+08:00
- 来源/委托：用户表示未完全读懂协议边界审计报告，要求配套解释专有名词、推荐收益和推荐理由
- 吸收目标：待定（配合 `2026-12-08-protocol-layer-audit.md` 阅读；当前不是权威文档）
- 归档原因：该解读是理解后续协议分层决策所需的关键输入，可能与审计报告一起被后续 CR 或 review 反复引用
- 拟归档路径：retained-inputs/2026-12-08-protocol-layer-audit-guide.md
- 归档时间：2026-12-08T16:54:22+08:00
- 归档授权证据：用户指示（2026-12-08）：将调研分支三个文件放入永久保存的保存文件夹进行保存

配套报告：[协议边界专项审计与外部调研报告](2026-12-08-protocol-layer-audit.md)

## 0. 先给你一句话版本

这份审计报告真正想说的是：

> 现在这个项目把“所有项目都应该遵守的底线”“你个人/某些项目很喜欢的高标准做法”“用 Python 脚本怎么具体检查”混在了一起。结果原本是“教别人怎么写好 AGENTS.md”的指导协议，慢慢变成了一个又大又重的治理操作系统。报告建议：底线保留，偏好变成显式可选套餐，脚本工具拆出去独立演进。

这不是说细节没价值，也不是说以后不做机器检查。恰恰相反，报告认为这些细节很多都很有价值，但应该放在正确的位置：

- 普遍底线：留在核心协议；
- 强意见偏好：做成命名 profile，让项目显式选择；
- 具体脚本：放到 companion implementation skills/tools；
- 某个项目实际怎么选：写进那个项目自己的 AGENTS.md 和配置。

## 1. 用一个比喻理解整份报告

可以把它类比成“电源插座标准”：

| 层级 | 类比 | 在本项目中的对应物 |
|---|---|---|
| 核心协议 | 插座必须有安全规格、电压标准、防误插规则 | 事实要有权威来源、批准要可追溯、unknown 不能当 false、秘密不能入库 |
| profile | 家庭装修套餐、医院装修套餐、实验室装修套餐 | 中文 commit 套餐、SSH-first 套餐、严格分支门禁套餐、CR tracking 套餐 |
| implementation | 具体品牌插座、施工工具、检测仪器 | Python checker、Git hooks、prepush 脚本、安装器 |
| 项目实例 | 某个具体房子的实际布线和开关位置 | 下游项目自己的 AGENTS.md、docs、scripts、CI 配置 |

现在的问题是：项目把“插座安全标准”“某类医院的装修套餐”“某个品牌的施工工具说明书”写到了同一本规范里，而且有时还把“推荐工具型号”写成了“必须使用的工具型号”。

## 2. 报告到底发现了什么问题

报告不是说项目“写得太多”这么简单，而是发现了三类东西被混层：

### 2.1 第一类：真正应该普遍的底线

例如：

- 一个事实应该有明确权威来源；
- 不能把“政策写了”当成“实际配置了”；
- 不能把“文件存在”当成“用户批准了”；
- 不知道就是 unknown，不能当成 false；
- 高风险操作要显式授权。

这些规则跨项目基本都成立，应该留在核心协议。

### 2.2 第二类：有价值但不是所有项目都必须接受的偏好

例如：

- commit 必须中文；
- commit 首行 72 显示列；
- 优先 SSH，不优先 HTTPS；
- 只要还有 base 为 main 的 open PR，就阻塞新 feature；
- 使用 CR 编号和 tracking issue；
- 使用 `CONSTRAINTS:BEGIN/END` 标记和特定 mutation checker。

这些规则可能非常适合你和你的项目群，但不能默认全世界所有项目都应该这样。报告建议把它们做成“可选 profile”。

### 2.3 第三类：具体实现工具和脚本

例如：

- `check_commit_messages.py`
- `check_git_policy.py`
- `check_branch_ownership.py`
- `check_main_pr_gate.py`
- `check_doc_lifecycle.py`
- `check_prepush.py`

它们是实现手段，不是协议本身。一个项目完全可以用别的脚本、别语言、CI 服务或人工流程实现同样的语义义务。

## 3. 最关键的三个例子

### 例子 A：决策记录

核心协议应该说：

> 项目的重要决策必须有可追溯的权威记录。

这关心的是“有没有可追溯记录”。

但现在 contract 更接近在说：

> 必须存在 `docs/DECISIONS.md` 这个文件。

这就把一种很好的实现方式变成了硬编码路径。小项目如果把决策记录放在 `README.md`、`docs/GOVERNANCE.md` 或 issue 系统里，语义上可能也满足“可追溯”，但机器会因为路径不对而判不合规。

报告的建议：核心协议检查“决策有权威归属”；`docs/DECISIONS.md` 可以作为推荐 profile 的默认实现。

### 例子 B：远端传输

核心协议应该说：

> Git 远端传输和凭据使用必须显式、可审计，不得静默 fallback，不得泄露 secret。

但现在更接近在说：

> 默认应该 SSH-first，还要检查 OpenSSH Host alias。

SSH-first 对你很重要、很合理，但它是传输偏好，不是普遍底线。有人可能在企业环境里使用托管 HTTPS credential helper，同样可以做得安全、显式、可审计。

报告的建议：核心协议保留“显式、安全、不泄露”；SSH-first 做成 `git-transport-ssh-first` profile。

### 例子 C：AGENTS 约束区 guard

核心协议应该说：

> 如果一个文件里的规则约束 agent 自己，那么修改这些规则必须有明确授权和可审计证据。

但现在 contract 要求目标项目存在：

> `scripts/check_agents_mutation.py`

问题是这个脚本本来只是参考实现。把它变成 required evidence，就相当于说“样例工具本身成了法律要求”。

报告的建议：协议规定“必须有授权与 tripwire”；具体用哪个 checker 属于实现层。

## 4. 专有名词详细解释

## 4.1 协议（protocol）

**实际意义**：协议是一套“大家如何理解彼此、如何判断是否满足要求”的约定。它应该回答“什么意思”和“最低义务是什么”，而不是回答“你用哪个脚本、哪个文件名、哪个按钮”。

**在本项目中的作用**：核心协议应该定义什么是高质量 AGENTS 治理，例如事实归属、批准证据、版本兼容、coverage 语义。

**为什么重要**：协议越稳定、越小，越多项目能采用；协议里塞进太多实现细节后，项目会因为细节不适配而整体拒绝它。

## 4.2 实现（implementation）

**实际意义**：实现是把协议落地的具体方式，例如 Python 脚本、Git hook、CI job、人工 review checklist。

**在本项目中的作用**：`scripts/` 里大多数 checker 都是实现。

**为什么重要**：实现可以快速迭代、修 bug、适配平台；如果它和协议绑定太紧，协议会被实现的复杂度拖住。

## 4.3 参考实现（reference implementation）

**实际意义**：参考实现是“给你一个可运行的例子，证明协议可以实现”，不是“你必须照抄”。

**成熟例子**：Agent Skills 的 `skills-ref` 明确说 demonstration purposes only, not production。

**在本项目中的作用**：本项目 scripts 最适合先明确降级/标记为参考实现，再逐步拆出去。

**为什么重要**：如果参考实现被误当成强制实现，下游项目会失去替代实现自由，协议也会膨胀。

## 4.4 核心协议（core protocol）

**实际意义**：所有声称遵循该体系的项目都应满足的最低语义义务。

**例**：

- 事实必须有权威归属；
- unknown 不得当 false；
- waived 必须有授权证据；
- 高风险自约束修改必须显式授权。

**为什么推荐最小化**：核心越小，越稳定、越容易理解、越容易跨项目采用。核心越大，越容易把局部偏好误伤为“不合规”。

## 4.5 启发式（heuristic）

**实际意义**：启发式是“通常有效、但允许结合场景判断”的经验规则，不是绝对定律。

**例**：根 AGENTS 应该克制，最好不要太长。这是好经验，但具体 100 行、200 行还是 300 行取决于宿主预算、项目复杂度和任务类型。

**为什么重要**：把启发式写成硬规则，会导致项目为了满足形式而牺牲实质；把启发式完全删掉，又会丢失经验。正确做法是标成启发式或 recommended practice。

## 4.6 profile

**实际意义**：profile 是一组命名、可版本化、显式选择的规则套餐。它可以比核心协议更严格，但不能和核心协议矛盾。

**例**：

- `commit-zh-conventional`：中文 commit、72 列、`验证：` section；
- `git-transport-ssh-first`：SSH-first、OpenSSH alias 检查；
- `branch-strict-integration`：严格 open PR gate；
- `cr-execution-tracking`：CR 编号、tracking issue、Refs。

**与启发式的区别**：启发式是建议；profile 是项目明确选择后可以机器检查的约束套餐。

**为什么推荐**：它既保留了高标准和机器可检查性，又避免把偏好伪装成普遍协议。项目知道自己选择了什么，consumer 也知道该按什么检查。

## 4.7 normative / recommended / informative / example

这些是规范性层级：

- **normative**：如果你声称符合协议，就必须遵守；
- **recommended**：默认推荐，除非有合理理由偏离；
- **informative**：解释背景和语义，本身不构成义务；
- **example**：例子，只是帮助理解，不是要求；
- **profile**：额外可选规则包。

**为什么重要**：现在项目里“说明性例子”和“规范性要求”边界不清。没有这些标签，文档里写一个例子，机器可能就把它当成硬要求。

## 4.8 governance contract

**实际意义**：机器可读的治理契约。它告诉 consumer：有哪些治理项、何时适用、需要什么证据、版本是多少。

**作用**：让 companion skill 不用读完整自然语言文档，也能枚举和评估治理要求。

**问题**：现在 contract 里大量证据是 exact path，导致它更像“固定文件布局检查器”，而不是“语义治理协议”。

## 4.9 evidence（证据）

**实际意义**：证明某项治理义务被满足的材料或事实。

**例**：

- 决策记录是批准证据；
- CI 查询结果是外部状态证据；
- 某个文件存在只能证明文件存在，不能自动证明内容正确或已批准。

**为什么重要**：报告反复强调“文件存在不代表政策生效”。证据类型必须表达真实语义，不能只看路径。

## 4.10 target_path

**实际意义**：contract 里一种证据类型，表示“目标项目中应存在某个路径”。

**问题**：它表达的是文件位置，不是语义能力。比如 `docs/DECISIONS.md` 存在不代表决策真的可追溯；反过来没有这个文件也不代表决策没有归属。

**报告建议**：`target_path` 不应放在 core evidence 的中心位置；它最多属于某个 profile 或项目 mapping 的默认检查方式。

## 4.11 capability / obligation

**capability**：一种能力，例如“项目能追溯重要决策”。

**obligation**：一种义务，例如“重要决策必须能追溯”。

报告建议 contract v2 多表达这种语义能力/义务，而不是只问文件路径。

**好处**：

- 小项目可以合并文档；
- 大项目可以拆分文档；
- 不同工具可以实现同一能力；
- 机器仍然可以检查，只是检查对象从“路径”升级为“映射+证据”。

## 4.12 mapping（映射）

**实际意义**：把语义义务映射到项目具体实现。

例如：

- 义务：决策有权威位置；
- 项目映射：本项目的决策权威是 `docs/DECISIONS.md`；
- 另一个项目映射：决策权威是 `docs/governance/decisions/` 或 issue label 系统。

**为什么重要**：这让协议既保持统一语义，又允许项目实现差异。

## 4.13 coverage artifact

**实际意义**：consumer 生成的一份机器可读“覆盖报告卡”：每个治理项是 covered、missing、unknown、waived 还是 not applicable，证据是什么。

**作用**：把“我觉得差不多符合”变成明确、可审计的状态。

**重要边界**：coverage 只能诚实报告，不能自动证明现实世界一定如此。它仍然依赖 consumer 采集事实。

## 4.14 predicate（谓词）

**实际意义**：判断某个治理项是否适用的问题，例如“这个项目是否分发 agent skill？”“是否使用 CI？”“是否多领域？”。

**为什么重要**：不是所有规则都适用于所有项目。谓词让条件治理项可以自动打开或关闭。

**风险**：新增谓词会影响 consumer。若 consumer 不知道怎么回答，就会出现 unknown/blocked。因此协议不能无限扩张谓词和治理项。

## 4.15 unknown / waived / not applicable

这三个词很容易混：

- **unknown**：不知道，证据不足；
- **waived**：规则本来适用，但有明确授权暂时豁免；
- **not applicable**：规则根本不适用。

**为什么重要**：unknown 不能当 false，waived 不能当不适用。否则 consumer 会通过措辞误报真实状态。

## 4.16 fail-closed

**实际意义**：不确定时按不安全/不完成处理，而不是默认放行。

**例**：contract hash 不匹配、关键谓词 unknown、证据缺失时，completion 应该 blocked，而不是“也许没事”。

**为什么重要**：治理系统的价值就在于高风险处不静默放行。报告并不是要取消 fail-closed，而是要让它作用于真正的协议义务，而不是作用于实现细节。

## 4.17 conformance / conformance tests

**conformance**：一个实现是否真的符合协议。

**conformance tests**：验证协议解析器/评估器行为的固定测试，不验证某个下游项目“风格好不好”。

**报告建议**：contract evaluator、test vectors、coverage schema/validator 应留在协议仓库，因为它们验证的是协议语义本身。

## 4.18 evaluator / validator

- **evaluator**：根据 contract + coverage 计算结果的程序；
- **validator**：检查 artifact 结构、字段、内部一致性是否合法的程序。

区别：validator 通常不验证现实世界；它只验证你写的报告是否格式正确、逻辑一致。

## 4.19 progressive disclosure（渐进披露）

**实际意义**：不要一开始把所有细节都塞进上下文。先加载最小入口，只有触发特定任务时才读取详细规则。

**为什么重要**：agent 上下文是稀缺资源。报告引用的研究显示，上下文文件平均增加超过 20% 推理成本，且未普遍提升任务成功率。

**在本项目中的意义**：AGENTS.md 和 SKILL.md 应该像目录和入口，而不是把全部操作手册复制进去。

## 4.20 单一权威来源（single source of authority）

**实际意义**：同一事实只在一个地方维护，其他地方引用或生成，不手工复制第二份。

**例**：commit 规范只能有一个权威文件；checker 和模板应与它同步，而不是各自写一套稍微不同的规则。

**收益**：减少漂移。报告里 principles 编号重复、Git 身份机制文档与本地配置不一致，都是多点维护/写死细节导致漂移的例子。

## 4.21 政策/配置/结果分离

- **政策**：我们希望怎样，例如“push 前必须通过检查”；
- **配置**：实际怎样设置，例如 hook 是否安装、CI 是否启用；
- **结果**：某次实际运行是否通过。

**为什么重要**：写了政策不代表配置了，配置了不代表这次运行成功。三者混在一起会导致虚假安全感。

## 4.22 mutation guard / self-referential rule

**mutation guard**：防止 agent 静默修改“约束 agent 自身行为的规则”的机制。

**self-referential rule**：规则的对象包含规则自己，例如 AGENTS 约束区规定 agent 不能随意改 AGENTS。

**为什么重要**：普通代码修改和“修改约束本身”的风险级别不同。后者如果不加授权，agent 可能通过改规则让自己原本违规的行为变合法。

## 4.23 tripwire

**实际意义**：绊线/警报器。它不能证明绝对安全，但能在高风险变化发生时阻止静默通过。

**例**：`check_agents_mutation.py` 就是一种 tripwire。它是好工具，但不等于唯一实现。

## 4.24 dogfooding

**实际意义**：自己用自己的产品/规则。

**在本项目中的作用**：本仓库用自己的 AGENTS 治理规则管理自己，能发现真实问题。

**报告中的含义**：dogfooding 有价值，但本仓库自己的特殊实例不能自动变成所有下游项目的普遍规则。

## 4.25 consumer / producer / companion skill

- **producer**：定义协议/contract 的项目，本项目就是 producer；
- **consumer**：读取并执行 contract 的项目，例如 `ai-project-discovery`；
- **companion skill**：配合主协议工作的独立 skill，负责某类实现或行为。

**为什么重要**：producer 每加一个治理项或谓词，consumer 都可能要升级。因此协议不能随意膨胀，否则 consumer 永远追不上。

## 4.26 orchestrator（编排器）

**实际意义**：负责按顺序调用其他检查的工具，本身不应该拥有全部政策细节。

**例**：`check_prepush.py` 可以是编排器；真正检查 commit、分支、secrets 的实现应由各自工具提供。

**成熟类比**：pre-commit 框架负责编排 hooks，具体检查由外部 hook repo 提供。

## 4.27 hook / prepush

- **hook**：Git 在特定事件自动触发的脚本；
- **prepush**：push 前本地质量门禁。

**作用**：把问题拦截在本地，避免 push 后 CI 失败。

**报告的态度**：保留这个价值，但把编排器和具体政策实现解耦。

## 4.28 exact-path coupling（精确路径耦合）

**实际意义**：把规则绑定到固定文件路径或脚本路径。

**坏处**：

- 小项目合并文档会被误判；
- 使用不同工具的项目无法合规；
- 文档举例可能被机器升级为要求；
- contract 不断膨胀。

## 4.29 reverse drift（反向漂移/反向防漂移）

本项目当前为了防止 contract 和 required-files 说明失步，会从 required-files 中提取路径 token，反向要求 contract 覆盖。

**原本意图**：好的，防止文档和机器契约不一致。

**副作用**：文档里只要举一个路径例子，机器就可能要求它进入 contract，例子被误升级为规范。

## 4.30 namespace（命名空间）

**实际意义**：给工具特定或项目特定扩展划一个隔离区域，避免污染核心协议。

**成熟例子**：devcontainers 用 `customizations.<tool>` 放工具特定属性。

**本项目可借鉴**：profile 或 implementation-specific 字段应该进入独立 namespace，而不是挤进 core items。

## 4.31 capability negotiation（能力协商）

**实际意义**：双方先声明自己支持什么，再按共同支持的能力协作。LSP 是典型例子。

**本项目可借鉴**：consumer 和 contract 可以声明支持哪些 evidence type、profile、扩展，而不是默认所有实现都支持全部治理项。

## 4.32 opt-in（显式选择加入）

**实际意义**：项目明确说“我选择这个 profile”，然后才承担它的更严格检查。

**好处**：严格性和自由度可以同时存在。严格不再靠默认强迫，而靠清晰选择。

## 4.33 MAJOR / MINOR

这是版本兼容语义：

- **MAJOR**：破坏性变更，老 consumer 可能不能正确理解；
- **MINOR**：向后兼容的新增能力；
- **PATCH**：修复，不改变语义。

报告建议 contract v2 是 MAJOR，因为 required evidence 从“路径/实现”转成“能力/映射”属于语义重设计，不是小修。

## 4.34 forward compatibility（向前兼容）

**实际意义**：老实现遇到新版本里的未知可选字段时，不应立刻崩溃；能忽略就忽略，必须理解的未知语义才 fail closed。

**成熟例子**：EditorConfig core 会接受并报告未知 key，plugin 忽略不支持的 key。

## 4.35 big-bang migration（大爆炸迁移）

**实际意义**：一次性拆掉旧系统、换上新系统。

**风险**：consumer 还没有适配、测试还没迁完、安装路径和引用都会断。报告反对这种方式，主张分阶段迁移。

## 5. 报告为什么这么推荐：逐项解释收益

## 5.1 为什么核心协议要最小化

**收益**：

1. 更容易被不同规模项目接受；
2. 减少“形式上不合规但语义上合理”的误伤；
3. 降低 consumer 升级成本；
4. 让真正重要的底线更突出；
5. 降低默认上下文成本。

**代价**：开箱即用的强约束会减少。

**为什么仍值得**：减少的是“默认强迫”，不是减少能力。需要严格的人可以选择严格 profile。

## 5.2 为什么要引入 profiles

**收益**：

1. 你的高标准不会丢；
2. 高标准可以机器检查；
3. 下游项目能清楚知道自己选了什么；
4. 不同项目可以选不同严格程度；
5. profile 可以独立版本化，不污染 core。

**类比**：Conventional Commits 是轻量规范；commitlint 的 config-conventional 是更严格、可覆盖的意见化配置。这个模式已经成熟。

## 5.3 为什么实现要拆到 companion skills/tools

**收益**：

1. 脚本可以独立修 bug、发版本、做平台适配；
2. 协议仓库不再被工具测试矩阵拖重；
3. consumer 可以替换实现，而不必 fork 协议；
4. 未来可以按领域继续拆分；
5. 更容易判断哪些变更影响协议、哪些只是工具修复。

**代价**：仓库/版本协调成本增加。

**为什么建议先一个 companion**：一开始就一脚本一 skill 会碎片化，维护成本更高。先抽一个工具包验证边界，之后再按真实压力拆。

## 5.4 为什么用 capability/mapping 替代 exact path

**收益**：

1. 小项目可以合并文件；
2. 大项目可以拆分文件；
3. 不同技术栈可以用不同实现；
4. 协议表达的是“是否真的满足语义”，不是“是否长得像本项目”；
5. 机器检查仍可存在，只是检查更聪明的证据。

**例子**：不要求必须有 `docs/DECISIONS.md`，而要求“决策有权威位置”。项目再映射到自己实际位置。

## 5.5 为什么要标 normative/informative/example

**收益**：

1. 文档可以写丰富例子，不怕例子变法律；
2. 机器校验只扫真正规范性条目；
3. 读者能快速区分“必须”“建议”“只是例子”；
4. 减少 contract 被动膨胀。

**收益本质**：既保留可读性，又保留机器严谨性。

## 5.6 为什么 conformance 工具要留在协议仓库

因为 conformance 工具验证的是协议本身是否被正确解析和评估，类似 EditorConfig core tests。它们不是某个项目的具体 hook，也不是 commit 风格检查器。

**保留对象**：

- contract evaluator；
- test vectors；
- coverage schema/example/validator；
- contract 自身一致性 validator。

**外移对象**：commit checker、branch gate、doc lifecycle checker、prepush policy implementation 等。

## 5.7 为什么不建议大爆炸式拆除

**原因**：

1. 当前已有 contract consumer 方向；
2. 21 个脚本和大量测试不是说搬就能搬；
3. 直接拆碎会造成版本、安装、文档、CI 同步事故；
4. 用户真正需要的是边界清晰，不是单纯文件移动。

**推荐做法**：先标记和分类，再设计 contract v2，再抽实现，再 deprecate v1。

## 6. 报告中的 F1-F8 用大白话解释

| 编号 | 报告在说什么 | 大白话 | 为什么值得关心 |
|---|---|---|---|
| F1 | 核心文档骨架过度精确 | “有决策记录”被写成了“必须有某个固定文件” | 小项目合理合并文件也会被误判 |
| F2 | 参考脚本成了 required evidence | 示例工具被当成法律要求 | 下游不能自由替换实现 |
| F3 | 反向防漂移把例子里卷 | 文档里举个路径例子，机器就要求 contract 管起来 | 文档作者不敢写例子，协议越来越胖 |
| F4 | 个人/项目偏好变成默认规则 | 你的高标准被当成全世界默认标准 | 高标准应保留，但要显式 opt-in |
| F5 | skill 吸收太多相邻领域 | 从“怎么写 AGENTS”变成“治理操作系统” | 学习和维护成本都升高 |
| F6 | 实现体量已经像独立产品 | 脚本和测试足够大，应该独立演进 | 协议和工具的迭代速度不同 |
| F7 | 自己 dogfooding 已出现漂移 | 自己写死的细节已经开始和现实不一致 | 证明写死细节维护成本高 |
| F8 | 文件分离不等于上下文节省 | 虽然细节在别的文件，但主流程仍要求经常读 | agent 仍会被大量细节占上下文 |

## 7. 外部项目到底提供了什么证据

| 项目 | 它怎么做 | 对本项目的启示 |
|---|---|---|
| AGENTS.md 官方 | 文件格式很轻，没有 required fields | AGENTS 是入口/载体，不应变成完整治理系统 |
| Agent Skills | 只强制 SKILL.md 少数字段，资源目录可选；参考库声明 demo only | 规范和参考实现要分开 |
| MCP | spec、SDK、tools、reference servers 分开；不规定应用内部怎么做 | 本项目也应明确 scope，不管所有项目内部治理 |
| EditorConfig | file/core/plugin/editor 分层，conformance tests 独立 | contract evaluator 类似 core，checker 类似 plugin |
| LSP | 用 capabilities 表达支持能力 | contract 应表达能力和映射，而不是假设所有项目同一种布局 |
| Conventional Commits/commitlint | 规范很轻，严格规则在 config profile | 中文 commit/72 列可以保留，但应命名成 profile |
| devcontainers | 核心 schema + customizations namespace | 项目/工具特定规则应进扩展命名空间 |
| pre-commit | 编排框架与具体 hook 实现分离 | prepush 应做编排器，不拥有全部政策实现 |

一句话概括：成熟项目普遍不是“少写规则”，而是“把规则的层级说清楚”。

## 8. 如果按报告建议做，下游项目会长什么样

一个下游项目的 AGENTS.md 可能只写：

```markdown
本项目采用 agents-md governance core v2。
本项目额外启用 profiles：
- commit-zh-conventional v1
- git-transport-ssh-first v1
- branch-strict-integration v1

事实权威入口：
- 项目目标：docs/PRD.md
- 决策：docs/DECISIONS.md
- 状态：docs/PROJECT_STATUS.md

实现工具：
- commit 检查来自 agents-md-governance-tools
- prepush 编排配置见 .governance/prepush.json
```

这样有几个好处：

1. 读 AGENTS 的人立刻知道项目选了什么严格套餐；
2. 不需要把 72 列、SSH alias、open PR gate 的全部细节复制进 AGENTS；
3. agent 只有在做 commit/push/branch 任务时才加载对应 profile；
4. 如果项目以后换 checker，不需要改核心协议；
5. 如果项目不想用 SSH-first，可以不选那个 profile，而不是被默认判定“不合规”。

## 9. 报告没有说什么

很重要，报告**没有**说以下事情：

1. **没有说 AGENTS.md 没用。** 它只说不要把所有东西塞进去。
2. **没有说机器检查没用。** 它主张把机器检查放到正确层级。
3. **没有说中文 commit、SSH-first、CR tracking 是错的。** 它只说这些是强意见 profile，不是普遍协议。
4. **没有说 scripts 应该立刻删除。** 它主张先标记/分层，再逐步拆。
5. **没有说本仓库现有严格流程要马上废弃。** 本仓库可以继续选择最严格 profile 来 dogfood。
6. **没有批准任何重构。** 它只是审计意见和建议，真正实施仍需 CR 和用户批准。

## 10. 推荐阅读顺序

如果不想一次读完 397 行报告，可以按这个顺序：

1. 报告第 1 节：结论摘要；
2. 第 4 节：F1-F8 关键发现；
3. 第 5 节：哪些应该留在核心协议；
4. 第 6 节：哪些应改为 profile/实现；
5. 第 8 节：四层目标架构；
6. 第 11 节：分阶段迁移路径；
7. 第 12 节：需要你决策的问题；
8. 最后再回头读第 7 节外部项目对照和第 9 节 contract v2 设计细节。

## 11. 你接下来真正需要决定的其实不是“要不要细节”

真正的决策是：

1. **是否承认目前混层是问题？** 报告认为证据已经比较充分。
2. **是否接受四层模型？** 也就是核心协议、profiles、实现工具、项目实例。
3. **高标准偏好是否保留为严格 profile？** 报告建议保留，而不是删除。
4. **实现先拆成一个 companion 还是多个 companion？** 报告建议先一个，避免碎片化。
5. **contract v2 是否值得做 MAJOR 重设计？** 报告认为值得，因为 exact-path-as-core 是根本设计问题。

## 12. 最简单的心智模型

以后看到任何一条规则，可以问四个问题：

1. **这是所有项目都必须满足的语义底线吗？** 是，放 core protocol。
2. **这是某类项目/某个用户偏好下的严格套餐吗？** 是，放 profile。
3. **这是用脚本/hook/CI 具体实现的方法吗？** 是，放 implementation skill/tool。
4. **这是某个项目实际选择和配置吗？** 是，放目标项目自己的 AGENTS/docs/config。

如果一条规则回答不出属于哪层，就先不要把它塞进核心协议。

这就是整份审计报告的核心思想。
