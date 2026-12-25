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
| `docs/PROJECT_STATUS.md` | 状态使用规则、长期人工控制基线、未决事项、事故记录、外部可变事实索引、验证证据入口 | 易变状态污染 AGENTS 或彻底丢失；外部实时状态/过渡执行状态被写成过期静态文本 |
| `docs/DECISIONS.md` | 决策、批准证据、替代方案、回滚约束 | “谁批准的、批准了什么”无法回答 |

小项目可合并部分内容，但不能没有归属。例如很小的 skill 项目也可保留轻量 `docs/PROJECT_STATUS.md` 和 `docs/DECISIONS.md`。

## B. Git 协作必备（只要会提交/推送就需要）

| 文件 | 作用 | 缺失后的典型问题 |
|---|---|---|
| `docs/GIT_GOVERNANCE.md` | 作者身份显式确认、AI 署名、push/merge 权限、主分支保护、远端传输（SSH-first/HTTP 例外）与凭据边界 | 首次提交才临时确定身份；push 前才发现署名/作者问题；误推 main；HTTPS fallback/token-in-URL；远端状态不明 |
| `docs/COMMIT_MESSAGES.md` | commit type、语言、正文结构、验证记录、机器检查 | `update/fix/misc` 无信息量，后续无法回看 |

`AGENTS.md` 顶部只放这两个文档的关键硬约束摘要；细节不要复制到根文件。`scripts/check_git_policy.py` 是推荐复制的机器检查，用于验证 remote transport、SSH alias、token-in-URL 和可选 repo-local identity。`scripts/check_commit_messages.py` 是推荐复制的 commit message 机器检查；低价值格式错误应尽量在 commit 创建前（commit-msg hook 或 checked-commit 流程）失败，pre-push 是第二层，CI 是最终权威。

## C. 多文档或长期项目强烈推荐

| 文件 | 作用 | 何时需要 |
|---|---|---|
| `docs/INFORMATION_AUTHORITY.md` | 定义“事实/政策/状态/决策”的唯一权威位置 | 文档超过 5 份，或已经出现同一事实多处复制 |
| `docs/authority-registry.json` | 机器可读 registry，供脚本扫描 stale phrase/归属 | 需要 CI 强制文档一致性 |
| `scripts/check_doc_authority.py` | 检查文档地图完整性、过期短语、权威归属 | 多分支并行或长期维护 |
| `scripts/check_doc_lifecycle.py` | 检查 CR/决策编号唯一定义、状态枚举合法、测试编号不重复 | 使用 CR/决策记录或编号化测试计划的项目 |

## D. 条件必备

### UI/产品项目

| 文件/目录 | 作用 |
|---|---|
| `docs/WIREFRAMES.md` 或等价粗图基线 | 低保真结构与页面范围 |
| `docs/DESIGN_SPEC.md` 或高保真基线 | 视觉、组件、响应式、状态 |
| `docs/PRODUCT_BASELINE.md` | Demo/产品基线，页面/需求/测试映射 |
| `docs/REVIEW_GUIDE.md` 或 `design/**/walkthrough.html` | 面向人工审核的逐项讲解、术语解释、边界情况和接受/拒绝后果 |
| `docs/changes/CR-*.md` | 已批准基线实质变化的变更控制 |

采用 CR 协议的项目可使用 `assets/CR.template.md` 作为新 CR 起点。CR 是“对已批准基线的实质变更提案与记录”；feature 可以是 CR，commit type 与 CR 类型是正交维度。第一版类型枚举为 `feature/fix/process/docs/refactor/incident-followup`。新 CR 必须显式写明下游传播影响；无影响也写“无下游传播影响”。CR 记录设计、范围、替代方案和验证计划，不维护 PR/CI/issue 实时状态；实施计划可使用普通列表表达阶段，但不得用 checkbox 充当进度板。批准证据唯一权威是 DECISIONS，CR 通过 `关联决策` 链接，不复制完整批准原文。格式硬检查必须项目化启用（如 `--cr-format-start`），不得把上游编号阈值当作所有下游默认。

如果采用三阶段人工审核（粗图→高保真→Demo），AGENTS 只写原则和入口；当前批准状态写 PROJECT_STATUS/DECISIONS。审核材料不能只给图和术语；必须让非专业用户理解自己正在批准什么，必要时应提供 walkthrough、场景示例和接受/拒绝后果。

### CI/CD、发布、部署

| 文件 | 作用 |
|---|---|
| `docs/CI_CD.md` | CI 触发、必需检查、PR/push 分工、远端保护要求 |
| `VERSION` | 当前开发目标版本号（SemVer），release 时与 tag 一致 |
| `docs/VERSIONING.md` | VERSION、tag、release、pre-release 策略 |
| `CHANGELOG.md` | 已批准的用户可见变化记录 |
| `docs/DEPLOYMENT.md` | 部署环境、迁移、回滚、运行参数 |
| `scripts/check_version.py` | 版本/tag/changelog 一致性机器检查 |

注意：政策文件存在不代表远端 CI/分支保护已经配置；必须用 STATUS/DECISIONS 区分。CI 运行结果、远端 SHA 等外部可变事实的权威是 CI 系统/平台本身，仓库内只保留查询入口和带时间戳的历史观察，不写“当前值”。

### 运行时安装来源

适用于产物会被安装到 agent runtime/技能库等运行环境并被实时消费的项目（`installed_runtime_asset`）：

| 事项 | 要求 |
|---|---|
| 显式安装决策 | 安装方式（copy/link）与来源必须是显式记录的决策，写入 `docs/DECISIONS.md` 或等效决策记录；不允许"不知道怎么就装上了"的隐式状态 |
| copy 语义 | 冻结快照+独立副本：runtime 消费快照，更新需重新安装；多份安装互不影响，每个项目/runtime 可有自己的版本，独立演进、独立回退。适合多项目需要独立 skill 版本的场景 |
| link 语义 | 即时生效+共享同源：runtime 实时消费源目录当前状态（含未提交中间状态）；多处安装指向同一源，一处修改全部同步生效（一改全改）。适合多个 runtime 需要 skill 同步修改、活跃开发需要即时反馈的场景 |
| 语义匹配 | 两种方式无优劣之分，但必须与项目的维护现实匹配并被决策者理解：活跃开发且改动须即时生效的场景适合 link；要求 runtime 内容固定、可确定、可回退的场景适合 copy。若选择 link，源目录必须有明确的更新契约（例如跟随 main 并在 merge 后同步）；不得用 frozen/detached worktree 把 link 伪装成固定版本 |

缺失后的典型问题：没人知道 runtime 实际消费的是哪一份内容；本想冻结却意外 live，或本想即时生效却困惑于"改了为什么不生效"；排查 skill 行为异常时无法确定审计对象；多机器间安装状态完全不可考。

注意：安装器/工具只负责按用户指定执行 copy 或 link；**链接源指向哪里是用户的决策，工具不应把"必须指向某类来源"编码进去**——那是责任耦合。项目可以为自己的 runtime 选择更严格的来源政策（例如只允许 link 指向主 `main` 工作树并要求 merge 后同步），但那是项目级决策，不是工具的普遍规则。

### skill 源仓库布局

适用于产出并分发一个或多个 agent skill（含 SKILL.md 的技能目录）作为产物的项目（`ships_agent_skills`）。仅在项目内使用 runtime 技能位置（如 `.devin/skills/`）消费 skill 的项目不适用——那些位置由各 runtime 规定，不在本节范围。

| 事项 | 要求 |
|---|---|
| 容器命名 | 分发侧每个 `SKILL.md` 的祖父目录必须命名为复数 `skills`，即路径形态 `<任意前缀>/skills/<name>/SKILL.md`；单技能仓库同样使用 `skills/<name>/SKILL.md`，不得使用单数 `skill/` 或自定义容器名 |
| 容器位置 | 单仓库单 skill、仓库根即发行单元时容器位于仓库顶层（`skills/<name>/`）；monorepo/plugin 集合中容器位于各发行单元根下（如 `plugins/<p>/skills/<name>/`），两者都合规 |
| root-is-skill | 仓库根级 `SKILL.md`（仓库根即技能目录、可直接 clone 为技能目录的模式）按不合规处理：它虽支持手动 clone 安装，但与 bare skills 仓库、plugin、跨 agent 安装器等标准消费路径不兼容；刻意选择该模式的项目必须使用 checker 的显式豁免参数并记录决策，不得静默偏离 |
| 机器检查 | `scripts/check_skill_repo_layout.py` 扫描分发侧 `SKILL.md` 布局：单数容器、自定义容器名、根级 `SKILL.md` 均以退出码 1 失败；项目化接入时可显式传入 `--allow-root-is-skill`，该参数只豁免仓库根级 `SKILL.md`，不豁免单数/自定义容器；复制进项目后按实际边界项目化（排除项、豁免与决策记录） |

生态依据：runtime 发现路径全部是复数（`.devin/skills/`、`.agents/skills/`、`.claude/skills/`、`~/.codex/skills/` 等）；bare skills 仓库消费约定（如无 manifest 的 `devin plugins install owner/repo`）扫描 `skills/<name>/SKILL.md`；跨 agent 安装器与 plugin 规范同样期望复数 `skills/` 容器。单数或自定义容器名的仓库无法被任何标准路径发现，只能靠手工复制安装。

缺失后的典型问题：skill 仓库无法被 plugin/bare-repo/安装器生态直接消费；使用者只能手工复制，安装来源和版本不可考；多 skill 仓库布局各异，审计和迁移成本逐项目增加。整改时注意：link 模式安装指向旧路径的会立即失效，必须重新安装；git hook、CI workflow、测试字面量中的路径引用要与更名原子更新，hook 类"找不到脚本就跳过"的便利设计会造成门禁静默失效。

机器边界：checker 只判定"容器命名"这一机械事实和明确的反模式；`--allow-root-is-skill` 只是把刻意选择 root-is-skill 的项目从默认 fail 中显式豁免，checker 不验证该豁免是否确有决策证据，证据记录仍属项目治理责任。发行单元边界是否合理、`skills/` 嵌套位置是否恰当等语义判断保留人工/项目化空间。

### AGENTS 约束治理与分层

| 文件 | 作用 |
|---|---|
| `docs/agent-rules/<domain>.md` | 逻辑领域规则文件；只能收紧根约束；多领域/多模块项目推荐（默认领域机制）。可选 `applies-to` frontmatter 只作机器可判定适用范围元数据，不改变默认加载语义 |
| `scripts/check_agents_mutation.py` | AGENTS*.md 约束区变更必须附 DECISIONS D-xxxx 证据；guard 自身修改视同 mutation |

约束区标记（`<!-- CONSTRAINTS:BEGIN/END -->`）写入 `AGENTS.md` 模板；无标记的既有文件按全文件约束面保守处理。细节见 `references/agents-mutation-guard.md`。

### 多分支并行开发

| 文件 | 作用 |
|---|---|
| `docs/BRANCHING.md` | 分支生命周期、合并策略、清理规则、集成窗口 |
| `docs/branch-ownership.json` | 文件/目录 write/change ownership 登记，防止多个分支冲突；CODEOWNERS 只表达 review ownership，可作为 GitHub review 门禁的可选补充，不替代本 registry |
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


## execution tracking（条件最佳实践）

对 CR proposal、跨会话、多 PR、多阶段、多 worktree/branch/repo、高手工操作或大型重构/迁移工作，推荐使用 `[tracking] ` 前缀 issue 承接执行意图、中断交接和 closeout；CR 文件可记录稳定 `执行追踪：#N` 字段。单 CR 默认一个 issue；同源、同批复审且初始执行边界一致的一组 CR 可共享 slug umbrella issue，生命周期分叉时再迁移。它只是执行追踪锚点，不替代 DECISIONS 的批准证据，也不应用来手工镜像 PR/CI 实时状态。小 typo、单 PR、单会话低中断成本改动可不建。

采用这套 CR/execution tracking 协议的项目，可选用 `scripts/check_pr_tracking.py` 作为 PR 侧参考实现：它只核对显式 CR 引用、PR tracking 声明和 GitHub issue 状态之间的窄范围矛盾；无显式 CR 引用时 no-op。它不是所有下游项目的必备检查，不加入通用 pre-push/commit-msg 默认链，也不检查或约束下游 commit message 格式。接入前必须项目化 CR 路径、声明格式、豁免语义和 merge 政策。


### 临时输入与保留输入（可选）

采用严格临时材料政策的项目可使用根 `inbox/` 作为纯本地、永不入库的临时输入区，并使用根 `retained-inputs/` 存放少数经用户明确授权、需要进入 git 历史或跨工作区依赖的重要输入材料。二者都不是权威文档目录；政策应归项目自己的 INFORMATION_AUTHORITY 或等效权威文档。`scripts/check_doc_lifecycle.py` 只在显式传入 `--inbox-dir` / `--retained-inputs-dir` 时启用对应 metadata、no-track、48 小时复核或保留输入检查；未配置时不改变通用行为。复制 `check_prepush.py` 的项目必须自行决定是否项目化这些参数，不得把上游目录选择当作默认强制。

## 检查工具边界（推荐说明）

项目使用本仓库参考脚本时，应明确其定位：`check_secrets.py` 是零依赖、高置信度、教学/参考实现，不替代专业 secrets 扫描器；生产敏感或高合规项目应评估 gitleaks/detect-secrets。`check_markdown_links.py` 主要检查本地链接存在性；需要外链、anchor 或大规模异步检查的项目可评估 lychee。workflow 复杂项目可评估 actionlint。它们是可选升级路径，不应变成本 skill 的强制依赖。

scripts 自身 stdout/stderr 输出契约是 UTF-8 + replacement，面向 CI log、coding agent capture 和 UTF-8 终端；脚本不会执行 `chcp` 或修改用户环境。入口脚本在 `main()` 内调用同目录内部 `_console_output.py`；复制 scripts 时应复制所需同目录依赖，或显式项目化为等效实现。legacy CP936 console 的直接渲染能力属于终端配置边界，不改变 checker 判定语义。
