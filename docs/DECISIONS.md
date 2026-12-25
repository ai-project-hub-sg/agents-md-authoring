# 决策与批准记录

## 决策记录

### D-0001：创建 agents-md-authoring 作为独立 skill 源仓库

- 日期：2026-11-27
- 状态：approved
- 决定：在 `E:\github\agents-md-authoring` 建立本地 git 仓库，仓库与 skill 同名。
- 背景/问题：用户要求把六个项目中反复出现的 AGENTS.md 治理经验沉淀成可复用技能。
- 替代方案：写入既有 project-discovery skill；或只做一篇文档。前者会扩大既有 skill 范围，后者缺少可执行流程和模板。
- 批准证据：用户明确要求“在 E:\github 起一个 git 仓库来做这个项目”。
- 影响：形成独立仓库和文档治理体系。
- 回滚/变更条件：用户不接受名称或仓库形态时，可改名或迁移。

### D-0002：commit message 默认中文摘要和中文正文，type 保持英文

- 日期：2026-11-27
- 状态：approved
- 决定：本仓库和 skill 推荐规范采用中文摘要/正文、英文 type、必填 `验证：` 行。
- 背景/问题：用户指出现有 commit 描述信息过少、缺少规范，并要求后续 commit 使用中文。
- 替代方案：全英文 Conventional Commits；但不符合用户中文回看需求。全中文 type 不利于工具解析。
- 批准证据：用户明确要求“后续的commit提交使用中文，添加约束”。
- 影响：`COMMIT_MESSAGES`、检查脚本、模板均以该决策为默认。
- 回滚/变更条件：用户明确要求兼容其他语言或项目另有规范。

### D-0003：首版不提供自动安装器

- 日期：2026-11-27
- 状态：superseded
- 决定：首版只提供 skill 源目录与手动复制/链接说明，暂缓 install.ps1/install.sh。
- 背景/问题：自动安装器涉及目标目录规范、Windows junction、PowerShell 5.1 编码和覆盖策略，需单独设计验证。
- 替代方案：复制 author/ai-signature-guard 的安装模式；但当前授权范围主要是 AGENTS 编写指导 skill。
- 批准证据：无；该 proposed 决策未成为最终批准，已由 D-0012 中用户批准实现 copy/link 安装器的决策取代。
- 影响：仅作为早期范围假设的历史记录保留；现行安装器决策以 D-0012 为准。
- 回滚/变更条件：不再回滚到“无安装器”状态；如需改变安装器，按新 CR/决策处理。


### D-0004：将 gh-token-broker 下午复盘暴露的缺口纳入 skill 基线

- 日期：2026-11-27
- 状态：approved
- 决定：按 CR-0001 补充 open-main-PR gate、feature freshness、分支 ownership 参考实现、license 条件必备项和可理解审核材料要求。
- 背景/问题：首版只覆盖分支治理原则，未覆盖“存在目标 main 的未合并 PR 时 feature 继续开发”这一实际击穿场景；license 和审核讲解材料也缺少明确归属。
- 替代方案：只在 common-pitfalls 追加提醒。该方案无法提供模板和机器检查，仍会在后续项目重复遗漏。
- 批准证据：用户阅读覆盖性审计后回复“确认”。
- 影响：新增 reference、模板、检查脚本和本仓库治理记录；skill 行为范围扩大但仍是条件适用。
- 回滚/变更条件：如发现 open-main-PR gate 对某类项目过度保守，可为用户显式批准的例外建立分类，但默认不按 PR 内容自行豁免。

### D-0005：采用窄范围 AGENTS 约束 mutation guard 替代泛化 control-plane 审核

- 日期：2026-11-27
- 状态：approved
- 决定：人工审核面收敛为 `AGENTS*.md` 约束区；约束区任何变更（含新增）需明确点名/批准提案/最小 diff 确认；新约束只能经用户批准的上升提案写入；领域分层默认采用 `docs/agent-rules/`，嵌套 AGENTS.md 仅作双条件回退；以 `check_agents_mutation.py` 作为 tripwire。
- 背景/问题：gh-token-broker 发生 agent 误读"修正"静默重写 AGENTS.md 既有约定事件；此前 agent 还曾把自选保守默认固化为用户政策。最初的泛化 control-plane 审核方案被用户否决——审核面超过人的注意力等于没有审核。
- 替代方案：泛化 control-plane 文件清单 + 全量 DECISIONS 证据要求（被否决）；纯口头规则无 tripwire（无法防止静默修改）。
- 批准证据：用户提出"只审 AGENTS.md、沉淀上升、领域分层"三方向后回复"确认"；领域分层采用 `docs/agent-rules/` 而非嵌套 AGENTS.md 的合并模型经用户确认。
- 影响：新增 reference、模板、guard 脚本与测试；本仓库自身 AGENTS.md 同步启用分区标记作为示范。
- 回滚/变更条件：若 tripwire 误报率过高，可收窄到"仅删除/改写行算 mutation"，但约束区新增的放宽类条款风险需在 DECISIONS 中显式记录。

### D-0006：本地仓库显式身份与 SSH-first 远端传输

- 日期：2026-11-28
- 状态：approved
- 决定：
  1. 用户让 agent 创建本地 git 仓库时，agent 必须在首次提交前要求用户显式给出本仓库使用的具体 `user.name` 和 `user.email`；不得只凭“使用某账号”这类别名推断，也不得静默继承全局/系统 git 身份。
  2. 身份可以在运行环境允许且用户同意时写入仓库本地 config（`git config user.name/user.email`），或在每次提交命令中显式传入；不得修改全局 git config。若运行环境禁止修改 git config，必须采用逐提交显式传入。
  3. 设置远端时，Git clone/fetch/pull/push 默认优先使用 SSH。配置前必须检查 OpenSSH config 及 `Include` 文件中的可用 `Host` alias；存在用户指定或确认的合适 alias 时使用 `git@<alias>:owner/repo.git`，否则使用标准 `git@github.com:owner/repo.git` 的前提是用户确认 SSH key/agent 可用。
  4. 找不到可用 SSH 配置时，不得静默 fallback 到 HTTPS Git remote；必须暂停询问用户先配置 SSH，或明确批准该仓库的 HTTPS 例外并记录范围/原因。
  5. HTTP(S) remote URL 不得嵌入 token、密码或敏感 userinfo；凭据应使用 credential helper、环境变量或平台工具。
  6. GitHub PR、API、release 等非 Git transport 操作在操作本身已获授权时可以使用 token + HTTPS；这与 push/pull/fetch/clone 的 SSH-first 规则分开，不构成执行 PR/API/远端操作的授权。
  7. 检查 SSH config 时不得读取、复制或提交私钥内容；最多记录 alias 名称、是否存在和高层用途，不记录本机密钥路径等隐私细节。
- 背景/问题：用户指出国内访问 GitHub 时 HTTP(S) Git push/pull 容易出问题，因此远端应优先 SSH；同时 agent 创建仓库时不能只依赖全局 git identity。PR 类操作通过 token + HTTPS API 没有同样问题。
- 替代方案：继续使用 HTTPS Git remote 作为默认；或把 HTTPS 绝对禁止。前者不符合用户网络和稳定性要求，后者忽略了用户明确批准的例外空间。
- 批准证据：用户本轮明确要求“如果用户让agents创建的本地git仓库时，应该让用户显示指明使用那个username和email……设置远端时……优先使用ssh……查config……不建议使用http push和pull。但是pr之类的操作可以用token加https去操作”。
- 影响：skill 行为、GIT_GOVERNANCE 模板、共性问题和参考脚本需要纳入该规则；本仓库自身 GIT_GOVERNANCE 同步更新。
- 回滚/变更条件：如用户网络环境或远端平台策略变化，可通过新 CR 调整 SSH-first 默认值；任何 HTTPS 例外必须按仓库明确记录。

### D-0007：将远端当前状态移出 AGENTS 约束区

- 日期：2026-11-29
- 状态：approved
- 决定：把 `AGENTS.md` 约束区中的“当前为本地初始仓库阶段，尚未配置远端；是否创建/推送远端需用户另行授权”替换为“push 远端需当次明确授权；远端当前状态见 GIT_GOVERNANCE 和 PROJECT_STATUS”。
- 背景/问题：首次 SSH push 后原句已成为错误状态；且“约束区禁止写当前状态”的规则要求把远端事实归还 `GIT_GOVERNANCE` / `PROJECT_STATUS`。
- 替代方案：继续在 AGENTS.md 中更新远端当前状态；这会让每次远端变化都变成约束区 mutation，违背稳定/易变分离原则。或直接删除整句；保留稳定 push 授权约束更清晰。
- 批准证据：用户看到最小 diff 后回复“1.批准修改”。
- 影响：`AGENTS.md` 只保留稳定授权边界；远端实际状态由 `GIT_GOVERNANCE` 和 `PROJECT_STATUS` 维护。
- 回滚/变更条件：如需恢复任何包含“当前”状态的写法，必须另经约束区 mutation 授权；不建议恢复。

### D-0008：建立 GitHub Actions quality CI，并批准 CI-only checkout HTTP(S) 例外

- 日期：2026-11-29
- 状态：approved
- 决定：
  1. 新增 `.github/workflows/quality.yml`，在 push 到 `main`、PR 和手动触发时执行基础质量检查。
  2. CI 覆盖 Python 编译、Markdown links、模板实例化、secrets、authority registry、git policy、reference tests、commit messages、diff whitespace；可解析 diff base 时运行 AGENTS mutation guard。
  3. GitHub Actions `actions/checkout` 使用平台 token + HTTPS 做 runner 内只读 Git fetch；这是本仓库显式批准的 CI-only 例外。它不改变本地/agent Git clone/fetch/pull/push 的 SSH-first 默认，不授权 HTTP(S) push/pull，也不要求把 SSH 私钥放入 CI。
  4. CI 中运行 `check_git_policy.py` 时显式使用 `--allow-https-remote origin` 表示该限定例外；token/userinfo-in-URL 仍禁止。
- 背景/问题：远端已创建并完成首次 push，但仓库没有 workflow，无法验证 CI。标准 `actions/checkout` 不使用 SSH；配置 deploy key/secret 会引入额外远端 secrets 设置和密钥管理成本。
- 替代方案：配置 deploy key/SSH secret 后让 CI checkout 也走 SSH；更一致但需要额外密钥与远端设置授权。或不建 CI；不符合用户要求。
- 批准证据：用户回复“2.建立ci”；对 checkout 传输方式明确选择“批准 CI-only 例外”。
- 影响：仓库获得首个真实 CI workflow；push 后需要以 GitHub Actions 实际运行结果验证，不得在运行前宣称 CI 通过。
- 回滚/变更条件：如未来配置 deploy key，可移除 CI-only HTTP(S) 例外；如用户撤回例外，应停用或重写 checkout 方式。

### D-0009：建立机器可读 governance contract 作为 companion 依赖接口

- 日期：2026-12-03
- 状态：approved
- 决定：
  1. 新增 `skills/agents-md-authoring/governance-contract.json` 作为 companion/consumer skill 可消费的机器可读治理契约；消费者逐项枚举，不得硬编码第二份治理清单。
  2. contract 拥有机器枚举事实（治理项 ID、必备级别、适用条件、证据类型、资产清单）；`references/required-files.md` 继续拥有人类解释、裁剪原则与失败后果；冲突时标记并走变更控制，不得自行选择。
  3. 必备级别定义为 `core`（无条件必备、无 applies_when）、`conditional`（applies_when true 时必备）、`recommended`（缺失须显式记录裁剪/暂缓）。
  4. `applies_when` 使用显式 `any`/`all`/`not` 组合；谓词必须在注册表登记；谓词三态求值，unknown 一律 `blocks_completion`。
  5. 证据类型分离：`target_path`（机器可检查）、`decision`（批准证据）、`external_query`（必须现场查询的外部事实）、`human_review`（人工核对）。
  6. contract version 独立 SemVer 演进，与项目版本号不混用；未知谓词/不兼容 MAJOR 版本 fail closed。
  7. 新增 `validate_governance_contract.py`：结构校验 + 与 required-files.md 双向防漂移；漂移时 CI 失败而不是 agent 自行解释。
  8. “运行时安装来源稳定性”作为显式新增的条件必备项（`runtime.install-source`）同时写入 contract 与 required-files.md。
- 背景/问题：`ai-project-discovery` 把本 skill 作为治理层 companion 时被迫手写治理覆盖矩阵，形成第二份会失步的治理清单；版本治理遗漏类问题会以其他形式复发。
- 替代方案：保持自然语言文档 + 消费者硬编码清单（会失步，已被实际遗漏证明）；把 required-files.md 完整搬进 JSON（变成不可维护的半结构化散文）。
- 批准证据：用户指示“本项目可以扩展为其他技能的依赖”并回复“批准三个cr”。
- 影响：本项目从“给人/agent 阅读的治理指导”扩展为“可被其他 skill 依赖的治理契约提供者”；contract 需维护兼容性；其他项目（如 ai-project-discovery）的 consumer 修改由各项目自行实施，不在本仓库范围。
- 回滚/变更条件：删除 contract、校验脚本和说明即可回滚；schema/级别语义的破坏性问题变更须 MAJOR 升级并通知消费者。

### D-0010：补齐本仓库自身版本与运行时安装源治理基线

- 日期：2026-12-03
- 状态：approved
- 决定：
  1. 新增根 `VERSION`（初始 `0.1.0-dev`）、`docs/VERSIONING.md`、`CHANGELOG.md`；release tag 使用 `vX.Y.Z` 且必须与 VERSION 一致；`-dev` 不得作为 release tag。
  2. quality CI 启用 `check_version.py`；tag、release、CD、签名、SBOM、artifact 上传均需当次明确授权。
  3. 本仓库明确属于 `installed_runtime_asset`；runtime 安装内容默认应来自稳定来源（release/tag、冻结 commit 副本或稳定 worktree），live 开发 junction 只是显式记录的开发例外。（该泛化框架后由 D-0012 修正为 copy/link 一等选择；本项目实施口径再由 D-0017 澄清。）
  4. 安装源政策写入 `docs/DEVELOPMENT.md`；任何改变本机 runtime 链接目标的操作需当次单独确认。
  5. 项目版本与 contract version 相互独立，不混用。
- 背景/问题：本项目已提供 VERSIONING 模板和 check_version.py，但自身缺少 VERSION/VERSIONING/CHANGELOG 和 version CI 检查；本机 skill 安装依赖指向开发工作区的 junction，未合并改动实时改变 runtime 可见内容。
- 替代方案：不建版本治理（削弱作为治理依赖的可信度）；立即重连 junction 到稳定来源（尚无 release 可指向，且重连需用户逐次确认）。
- 批准证据：用户要求“完善本身治理治理缺口”并回复“批准三个cr”。
- 影响：本仓库自身成为可审计的 versioning 示例；继续把 runtime 指向开发工作区必须作为已知例外（Q-0011）记录。
- 回滚/变更条件：删除 VERSION/VERSIONING/CHANGELOG/CI 步骤即可回滚；许可证与自动安装器仍按 Q-0004/Q-0003 单独决策。

### D-0011：外部化 CI/远端运行状态并重构 PROJECT_STATUS 时间语义

- 日期：2026-12-03
- 状态：approved
- 后续修正：D-0025/CR-0020 部分取代第 1 项中的“历史观察/验证快照”层和第 5 项 checker 语义；外部事实不写回仓库、现场查询和 CI 不自动写回的原则继续有效。
- 决定：
  1. `PROJECT_STATUS`（模板与本仓库实例）重构为三层：仓库/人工控制状态（可写当前值）、外部可变事实索引（只写权威来源/查询方式/核对时机）、历史观察/验证快照（带时间戳的历史事实）。
  2. 禁止在当前快照写：当前 HEAD SHA、远端当前 SHA、CI 当前 pass/fail、分支保护当前配置、open PR 当前数量、runtime 当前安装状态。
  3. 会话开始或涉及 push/merge/release/安装时，agent 必须现场派生或查询外部状态；查询结果用于当次判断，不写回仓库充当实时状态。
  4. CI 失败影响后续工作时，以未决问题/incident 形式记录处置状态并附 run 链接，而非复制 CI 实时状态。
  5. 新增 `check_project_status.py`（当前快照禁用实时表述 + 可选三层结构要求）与 `check_external_status.py`（只读现场查询；token 只从环境读取且绝不打印）；两者纳入测试与 quality CI。
  6. README 增加动态 Actions badge 作为便捷入口；它不是审计证据。
  7. 不让 CI 自动写回状态文件，不使用 `[skip ci]`/paths-ignore 解决循环。
- 背景/问题：CI 只有在 push/merge 后才知道结果；一个提交不可能记录该提交自身的 CI 结果，仓库内静态文本描述外部可变状态必然永久滞后。成熟项目（GitHub Checks、Kubernetes Prow/Testgrid、Chromium LUCI）均把实时状态留在产生它的系统中。
- 替代方案：更勤快地把 CI 结果写回仓库（结构性无解）；CI 自动 commit 状态文件（递归、required check 阻塞、权限与审计噪音）。
- 批准证据：用户指出 PROJECT_STATUS/CI 滞后问题要求参考成熟项目方案，并回复“批准三个cr”。
- 影响：push 后不再需要为“更新 CI 结果”追加状态提交；agent 不能只读 PROJECT_STATUS 就声称远端/CI 当前状态。
- 回滚/变更条件：恢复旧模板并删除检查脚本即可回滚，但会重新引入静态状态滞后问题。

### D-0012：开放问题处置——仓库名、安装器、许可证与 runtime 安装决策

- 日期：2026-12-03
- 状态：approved
- 决定：
  1. 接受仓库名 `agents-md-authoring`（Q-0001 关闭）：改名零收益且成本分布于 remote URL、本地目录、junction、consumer 引用、badge 多处。
  2. 实现 `install.ps1`/`install.sh` 安装器（Q-0003 关闭）：copy 为默认；link 需用户显式指定；参数命名不用 `--dev-link`（dev 有开发环境/Devin 歧义）。中文/Unicode/空格路径为一等输入；已存在非空目标默认拒绝、force 先备份；摘除 junction/symlink 用非递归方式，绝不顺链删除源内容；dry-run 不写盘。
  3. copy 与 link 是**语义平等的一等选择**，两个维度：时间上 copy=冻结快照/更新需重装、link=即时生效（含未提交中间状态）；空间上 copy=多份独立副本互不影响（多项目可各有独立版本）、link=共享同源一改全改（多 runtime 同步）。治理要求是显式决策并理解语义，**不是强制稳定来源**；链接源指向哪里是用户决策，安装器不得把来源政策编码进去（责任耦合）。这修正了 CR-0005/0006 的"稳定来源默认、live 为例外"框架。
  4. 许可证选择 **LGPL-2.1 only**（Q-0004 关闭）：only 表示不自动升级到更新版本；复制脚本/模板须保留许可声明。
  5. 本项目自身 runtime 链接到只跟随 main 的稳定 worktree（Q-0011 关闭）：这是**项目级决策**，理由是本项目处于活跃开发期、半成品不应直达 runtime；不推广为对其他项目的普遍要求。（该表述的实施口径由 D-0017 澄清并取代：不是 frozen/detached main worktree，而是唯一主 `main` 工作树随远端 main 同步。）
- 背景/问题：四个开放问题长期悬置；初版安装源治理把"稳定"当普遍强制，混淆了工具职责与用户决策，且漏掉 copy/link 的空间维度（独立副本 vs 共享同源）。
- 替代方案：维持"稳定默认+live 例外"（错误建模用户需求）；安装器内置 main worktree 检查（责任耦合）；GPL/MIT（用户已明确选择 LGPL-2.1 only）。
- 批准证据：用户逐项决策回复（仓库名/copy+link 默认 copy 不用 --dev-link/LGPL-2.1 only/link 用户指定），随后两次纠正语义框架并补充中文路径硬约束。
- 影响：contract `runtime.install-source` 语义更新并升至 1.1.0；required-files/DEVELOPMENT/CR-0008 同步；安装器行为测试覆盖中文路径与 junction 安全。
- 回滚/变更条件：删除安装器与 LICENSE 即可回滚实现层；语义框架回滚需新决策。

### D-0013：本地 pre-push 门禁镜像 CI（根治 commit 不合规 CI 失败复发）

- 日期：2026-12-03
- 状态：approved
- 决定：
  1. 新增 `scripts/check_prepush.py`：push 前一键镜像 CI——outgoing range commit messages、diff whitespace、secrets、compile、links、templates、authority、git policy、version、contract、status、mutation guard、行为测试；任一失败非零退出，不得 push。
  2. outgoing 基准自动解析 upstream > origin/main > main；**0 个 outgoing 提交时 commit 检查 vacuously 通过**（dogfood 时实测发现空范围误 FAIL 并修复）。
  3. 提供 `hooks/pre-push` 样板（sh，跨平台）作为便利层；可被 --no-verify 绕过，CI 仍是最终权威。
  4. DEVELOPMENT 写入标准流程；common-pitfalls 新增第 27 条复盘"检查只在远端强制、本地无镜像"；COMMIT_MESSAGES 补 outgoing range 用法。
- 背景/问题：commit 不合规导致 CI 失败的事故多次复发；根因是检查时机错配——规范只在 CI 强制，本地验证不覆盖待 push 提交。
- 替代方案：仅靠文档提醒（已被复发证伪）；引入 pre-commit 框架（增加依赖，非必要）。
- 批准证据：用户指示"cr-0009实施，正好验证之前的变更"。
- 影响：本地全绿 == CI 全绿成为可依赖不变量；force-push 类修复事故应消失。
- 回滚/变更条件：删除脚本/hook/文档小节即可。

### D-0014：merge commit 豁免与 merge 后强制核对（CR-0010）

- 日期：2026-12-03
- 状态：approved
- 决定：
  1. `check_commit_messages.py` 在 git-range 模式默认豁免 merge commit（`--no-merges`），透明提示跳过数量，`--include-merges` 保留严格模式；豁免后 range 无人工提交时 vacuously 通过。（该豁免语义后由 D-0018 澄清为按 Git 结构识别 merge commit，不判断 message 是否机器生成。）
  2. merge 流程补强：merge 后必须现场核对 main post-merge CI，"merge API 成功 ≠ 结束"；建议 API merge 提供中文 commit_title 双保险。
  3. 为 main 配置 branch protection required status check——远端设置变更，按用户当次授权单独执行。
  4. main 上既有两个红色 check 属历史不可变事实，按 incident 记录，不重写历史。
- 背景/问题：merge commit 全英文机器文本被自家 checker 判失败，main CI 红而无感知；无 branch protection 使 merge 无门槛；merge 后核对缺失。
- 替代方案：squash merge（破坏分别 commit 结构，违背 D-0012）；checker 放过英文（削弱人工规范）。
- 批准证据：用户指出事故并指示"开一个分支，修复大问题"。
- 影响：结构性豁免使 merge 集成点不再触发误 FAIL；merge 闭环以 main CI 绿为准。
- 回滚/变更条件：revert checker 改动即可。

### D-0015：CR-0011 协作闭环实施——自我 issue/PR、post-merge 清场、编码写入侧防护与 hook 边界

- 日期：2026-12-03
- 状态：approved
- 决定：
  1. 批准 CR-0011 实施，拆分为多个小 PR：文档一致性清算、编码闭环、文档生命周期检查、协作通道。
  2. **不启用** GitHub `Automatically delete head branches`：删除分支一律需要用户当次明确授权（用户明确选择手工授权模式）。已授权并执行删除三个已合并滞留远端分支（`feat/governance-contract-and-installer`、`feat/prepush-gate`、`fix/merge-commit-ci-governance`，删除前逐一核验已 merged 进 main）。
  3. 本机安装 `.git/hooks/pre-push` 作为便利层；hook 不传播、不强制下游——下游继承的是"本地门禁镜像 CI"的模式而非文件，各项目自行决策。
  4. 跨项目协作默认直接开 issue；反馈摘要不是额外流程层，而是 issue 正文质量要求；同一信任边界内复用 GitHub actor `ai-project-hub-sg` 自我开 issue/PR，自我 PR 不是独立 review。
  5. 中文编码写入侧三层防护：预防文档指引（禁止 PowerShell/cmd 管道传中文 message）+ 严格 UTF-8 校验 + CJK 字符存在检查；中文 commit message 仍是强制要求。
  6. 执行状态归属 GitHub issue/PR 等平台系统；仓库文档只保存稳定规则与决策证据。CR-0011 实施本身用 issue #4 跟踪作为该模型的首次实测。
  7. 不配置 branch protection、不启用 merge queue（未获授权）。
- 背景/问题：CR-0010 后遗留文档语义失步、post-merge 清场无闭环、跨项目协作无通道、编码写入侧无防护；用户评审中两轮追问澄清了 feedback brief 语义、checklist 归属、hook 下游边界和编码写入侧实测证据。
- 替代方案：启用 auto-delete（用户明确拒绝）；每项目独立 GitHub 账号（无必要）；merge queue（当前规模过度工程）。
- 批准证据：用户指示"生成一个cr，来解决遗留的问题"、评审追问后"可以执行cr-0011了"、"执行吧，顺便测一测使用github平台来记录运行状态的实际运转情况"。
- 影响：建立自我协作通道与 post-merge 清场闭环；commit checker 增加编码损坏检测；新增 check_doc_lifecycle.py；issue/PR 模板落地。
- 回滚/变更条件：删除新增模板/脚本/文档小节即可；已删除分支不可恢复但内容均在 main 中。

### D-0016：CR-0012 governance contract consumer-ready 协议硬化

- 日期：2026-12-03
- 状态：approved
- 决定：
  1. 批准 CR-0012 实施：补齐 canonical hash 定义、reference evaluator/test vectors、coverage artifact schema/example/validator 与 companion 定位最低协议。
  2. canonical hash 定义为 `governance-contract.json` 原始字节的 SHA-256；consumer 必须按二进制读取。空白、key 顺序、换行和编码都属于 artifact identity；hash 用于 provenance/漂移检测，不用于 JSON 语义等价判断。
  3. reference evaluator 只实现协议原语（hash、版本兼容、`any/all/not` 三态求值、fail-closed 与逐项枚举），不扫描目标仓库、不生成目标项目治理文档；后者仍属 consumer。
  4. coverage JSON artifact 在 contract v1.x 中作为推荐而非强制格式；它必须能表达逐项 item 覆盖、证据、unknown、waived 批准证据和 project-specific extension 边界。未来若强制该格式，属于 MAJOR 变更。
  5. companion 定位不规定宿主目录布局；缺失、多命中、不可解析、unsupported MAJOR、无法解释的 version/hash 漂移均 fail closed，多命中不得静默选择，禁止 stale fallback，目标项目文档不记录本机绝对路径。
  6. `contract_version` 从 `1.1.0` 升至 `1.2.0`；根 `VERSION` 不随本 CR 改变。
  7. 本仓库不实现 `ai-project-discovery` 或其他项目的 consumer；consumer 修改由各项目自行实施。
- 背景/问题：issue #12 指出 contract consumer-ready 缺口；当前协议让 consumer 各自实现 hash、三态求值和覆盖输出，新增治理项自动覆盖的目标会在实际执行中失效。本地 `ai-project-discovery` 仍存在 hardcoded 粗粒度覆盖矩阵，证明风险已发生。
- 替代方案：JSON canonical serialization（跨语言实现成本高，且原始字节已能满足 provenance）；只补文档（无法防止实现分裂）；立即强制 coverage JSON（应属 MAJOR，不宜在 v1.x 中途强加）；规定宿主技能目录（不可移植）。
- 批准证据：用户阅读 issue #12 分析和推荐方案后回复“同意，按推荐执行”。
- 影响：contract v1.2.0 提供可执行协议参考与机器可验证 coverage artifact；consumer 可用语言无关 test vectors 验证实现一致性。push、PR、merge、issue 评论/关闭和 release/tag 仍需当次明确授权。
- 回滚/变更条件：删除新增 evaluator、vectors、coverage artifact 与定位语义文档，恢复 contract version 即可；若未来强制 coverage JSON 或改变 hash 语义，需新的 CR/MAJOR 决策。

### D-0017：CR-0013 runtime link 与 main/worktree 治理纠正

- 日期：2026-12-03
- 状态：approved
- 决定：
  1. 批准 CR-0013 实施：纠正“稳定 main worktree”被误解为 frozen/detached runtime 快照的问题。
  2. 固定版本必须使用 `copy` 安装，并由用户手动管理版本、升级和回退；不得用 link 指向 frozen/detached worktree 来模拟 copy。
  3. 本项目所有 runtime `link` 都必须锚定唯一的主 `main` 工作树中的 skill 源目录；主工作树必须 checkout `main`，并在远端 merge 后及时 fast-forward 到 `origin/main`。
  4. 本项目不再维护单独的 stable/frozen/detached main worktree；feature/fix/docs 等分支开发必须使用独立 worktree 或独立工作区，不得把主 `main` 工作树切到 feature 分支。
  5. merge 后同步本地 `main` 是 post-merge closeout 的必备步骤；同步后 runtime link 自然消费最新 main，无需重新安装。
  6. 安装器继续保持工具中立，只执行用户指定的 copy/link，不把本项目政策硬编码进工具。
  7. 批准删除 obsolete detached main worktree，并批准把本机两个 runtime link 重连到主 `main` 工作树的 skill 源目录；仓库文档仍不得记录本机私有路径或 runtime 实时状态。
- 背景/问题：D-0012 的“稳定 worktree”表述在实施中被理解为 frozen main 快照，导致 runtime 长期使用旧版本、本地 `main` 未随远端 merge 同步、feature 分支在主工作区开发，违背用户真实意图。
- 替代方案：继续 frozen stable worktree（runtime 长期落后且语义模糊）；让安装器强制 main/worktree 布局（工具责任耦合）；只做口头纠正（后续会话会复发）。
- 批准证据：用户明确指出“如果他要固定在某个版本，他就copy 安装。手动管理版本和更新。所有的link都是要锚定在最新的main上”，并指示“删除，加文档治理”。
- 影响：runtime link 语义统一为“跟随最新同步 main”；copy/link 职责清晰；merge 后本地 main 同步成为强制 closeout 步骤；feature 开发回到独立 worktree。
- 回滚/变更条件：恢复旧文档并重建 frozen main worktree 即可回滚，但这会重新引入语义混乱；任何 runtime link 目标变更仍需当次明确确认。

### D-0018：CR-0014 commit message 规范一致性修正

- 日期：2026-12-03
- 状态：approved
- 决定：
  1. 批准 CR-0014 实施：统一 commit message 权威规范、reference、下游模板与 checker 的机器执行口径。
  2. 首行长度的权威口径为：**完整首行**（含 type、可选 scope、`: ` 和摘要）不超过 72 显示列；Unicode East Asian Wide/Fullwidth 计 2 列，East Asian Ambiguous 在中文项目语境下保守计 2 列，其他字符默认计 1 列，组合符和零宽格式字符计 0 列。该计算是零依赖工程近似，不声称覆盖所有 grapheme cluster/字体排版差异。
  3. type 语义按主导变化分类并写回权威规范：`docs` 覆盖文档/治理规则语义变化，`chore` 仅覆盖无语义维护杂务，生产检查脚本行为变化按 `feat`/`fix` 而非 `test`。
  4. `merge` 不加入普通人工 commit type 枚举；`merge(pr): ...` 只是人工定制 merge commit 标题的展示约定。merge commit 默认豁免是按 Git 结构识别，不判断 message 是否机器生成；`--include-merges` 只是诊断严格模式，不是 merge message 合格标准或 CI 门禁。
  5. 既有机器规则必须写回规范：scope 字符集、摘要最低 4 个 Unicode 字符、正文默认最低 30 个非空白 Unicode 字符、摘要/正文 CJK 检查、`验证：` 行行首/全角冒号/非空格式。
  6. 修正 TEST_PLAN 重复编号，并让 `check_doc_lifecycle.py` 对已采用的 `T-xxxx` 编号做重复检查；同时只把 DECISIONS 中的 `### D-xxxx` heading 视为已定义决策，检查 D heading 重复与状态枚举，并将滞留 proposed 的 D-0003 标记为被 D-0012 superseded；不强制下游项目采用 T 编号。
  7. 修正 merge commit“机器生成 message”和 squash/merge commit 的失步表述；澄清 `check_doc_lifecycle.py` 不检查 PR/issue/CI 等外部状态，并补齐 CR-0011 已批准证据；GitHub PR merge commit 作者身份政策仍不在本 CR 中擅自决定。
- 背景/问题：文档写“摘要 72 字符”，checker 实际按完整首行 Unicode 字符数检查；中文宽字符使字符数偏离终端可读性目标。merge(pr) 展示约定、结构性豁免和严格模式诊断性质未写清，scope/正文/验证行等机器规则也未进入权威文档。审计另发现 type 语义冲突、squash 表述失步、CR-0011 批准证据滞留待批准、doc lifecycle 对 PR 外部状态的示例表述不清、D-0003 已被安装器决策取代却仍挂 proposed、LICENSE 权威来源写成“未来”文件、TEST_PLAN 编号重复，以及 checker 把 DECISIONS 正文偶然提及的 D 编号误当作已定义。
- 替代方案：继续按 Unicode 字符数（中文显示宽度失真）；只限制摘要不含前缀（长 scope 逃避限制）；引入第三方 wcwidth 依赖（不符合零依赖取向）；把 merge 加入普通 type 枚举（混淆普通提交与集成点）；只修 checker 不补文档（隐藏规则继续存在）。
- 批准证据：用户明确指示“把上面两个缺口做一个新的cr来修正。摘要使用方案B”，并要求“审计文档，是否还有类似的缺口，一并给修复了”。
- 影响：新提交按完整首行显示宽度受 72 列约束；type 边界、merge commit 例外、机器检查下限和文档编号/决策状态一致性可审计；下游模板继承一致规则。commit、push、PR、merge、release/tag 和远端设置仍需当次明确授权。
- 回滚/变更条件：恢复字符数检查、删除新增语义/机器规则说明与 TEST_PLAN 编号检查即可回滚；但会重新引入规范与实现脱节。

### D-0019：CR-0015 文档生命周期一致性纳入 governance contract

- 日期：2026-12-04
- 状态：approved
- 决定：
  1. 批准 CR-0015 实施：contract 新增 `docs.lifecycle-consistency` item（recommended，适用于 long_lived_project/multi_doc），覆盖 CR/决策编号唯一定义、状态枚举合法、测试编号不重复的机器强制。
  2. `contract_version` 从 `1.2.0` 升至 `1.3.0`（MINOR，additive 兼容演进）；根 `VERSION` 不变。
  3. 不修改 ai-project-discovery consumer；consumer 对齐在对应项目另行实施。
- 背景/问题：CR-0014 强化的文档生命周期检查只存在于本地，contract 13 个 item 未覆盖；consumer 无法枚举该治理要求，检查被删或坏掉无漂移报警（Q-0017）。
- 替代方案：不纳入（治理盲区保留）；设为 core/conditional（对无 CR/D 体系的小项目过度强制）；MAJOR 2.0.0（无破坏性变化）。
- 批准证据：用户指示“完成cr-0014后新开一个cr来做q-0017”。
- 影响：contract v1.3.0 共 14 个治理项，hash 变化，consumer 需重新对齐；commit、push、PR、merge、release/tag 仍需当次明确授权。
- 回滚/变更条件：删除 item 并降回 1.2.0 即可回滚，但重新引入治理盲区。

### D-0020：AI 署名约定纠正——本项目不添加 AI 署名

- 日期：2026-12-04
- 状态：approved
- 决定：AGENTS.md 约束区署名约定行与 GIT_GOVERNANCE 当前约定由“每次单独询问”更正为“本项目不添加 AI 署名”；GIT_GOVERNANCE 合法枚举补充该值。
- 背景/问题：git 证据显示“每次单独询问”自首版提交 053b645 起从未被修改，系首次记录时将用户真实决策误记；用户明确表示“应该很早就说过本项目不添加ai签名”。
- 批准证据：用户确认“ai署名纠正确定修改。本项目不添加AI署名”。
- 影响：本项目提交不再逐次询问署名事项，一律不添加 AI 署名；约束区变更已在 commit message 显式声明。
- 回滚/变更条件：用户重新明确选择其他署名枚举并同步修改约束区与本文件。

### D-0021：GitHub PR merge commit 身份政策——不适用例外

- 日期：2026-12-04
- 状态：approved
- 决定：平台 merge commit 列为不适用作者身份政策的例外：它是 GitHub 服务端创建的集成点而非贡献者创作；不维护豁免名单、不做 CI 强制扫描；控制"谁能 merge"依靠 repo write 权限与 branch protection。
- 背景/问题：历史 merge commit author（如 russell-helen）不在本地批准身份名单内，原文案"未来如发生时再定"与事实失步（Q-0016）。分析确认：平台 merge 不经过 push 通道，任何 write 账号在禁止 direct push 保护下天然"可 merge、不可 push"。
- 替代方案：白名单特定身份（需维护且平台层无法预防）；CI 强制扫描（只有审计价值无预防价值）。
- 批准证据：用户审阅 CR-0016 分析后指示"cr-0016按推荐执行"（推荐选项 A）。
- 影响：作者身份政策只约束本地创作提交；GIT_GOVERNANCE 身份表与说明段更新。push、PR、merge 仍需当次明确授权。
- 回滚/变更条件：改选白名单或强制扫描政策并同步 GIT_GOVERNANCE 即可变更。

### D-0022：补建 CR-0017——prepush 环境泄漏事故与修复登记

- 日期：2026-12-04
- 状态：approved
- 决定：批准补建 CR-0017，追溯登记 2026-12-04 pre-push hook GIT_* 环境变量泄漏污染真实仓库的事故、处置与根因修复（fix(prepush)，已随 PR #15 合并）。
- 背景/问题：该修复属计划外紧急根因修复，实施时未建 CR；用户认为事故教训值得正式登记。
- 批准证据：用户指示"建立cr记录，这值得被登记"。
- 影响：事故与修复获得正式追溯记录；不改动已合并代码，仅补文档。
- 回滚/变更条件：不适用（纯登记）。

### D-0023：commit message 验证行宽容化与创建前门禁

- 日期：2026-12-06
- 状态：approved
- 决定：
  1. 批准实施 CR-0018，采用其推荐语义：`验证：` 仍是必填 section 起点，但不再要求首条验证内容必须与标签同行；验证 section 延伸到可选 `Refs:` 行或 message 末尾，机器只要求其中存在非空验证内容。
  2. 同行写法允许冒号后有可选水平空白；多行写法不要求项目符号、缩进或特定排版。验证内容真实性、具体性仍是人/agent 责任，机器不做语义证明。
  3. 新增 commit-msg 创建前门禁样板和 agent checked-commit 操作指引；hook 仍是本地便利层，CI 仍是最终权威。
  4. 本 CR 不新增独立 skill hook 资产，不修改 governance contract item 资产清单或 contract version；后续如要产品化 hook 资产，另建 CR 评估。
- 背景/问题：严格同行格式把低价值排版细节放大为 amend/rebase/force-push 成本；用户明确指出“不应该把精力放在这种无意义的严苛格式对齐上，造成大量的无效返工”。
- 替代方案：保持严格同行格式（高返工）；只依赖 pre-push（仍在 commit 创建后）；取消 `验证：`（损失项目记忆）；squash-merge-only（不适合所有项目）；commitlint/pre-commit 框架（增加依赖）。
- 批准证据：用户指示“批准执行cr-0018,同意使用cr的建议”。
- 影响：既有合法同行写法继续合法，多行/冒号后空白写法新增合法；低价值格式检查按“宁可少报、不可误报”原则降低误伤。仅批准本地实施；commit、push、PR、merge、release/tag、远端设置变更仍需当次明确授权。
- 回滚/变更条件：恢复严格 `^验证：\S` 规则并删除验证 section 测试、commit-msg 样板与文档同步即可回滚；但这会重新引入无效返工模式。

### D-0024：GitHub 使用操作规范文档与项目身份凭据边界

- 日期：2026-12-07
- 状态：approved
- 决定：
  1. 批准实施 CR-0019，新增 `docs/GITHUB_OPERATIONS.md` 作为本仓库 GitHub 操作 runbook，覆盖 issue、PR、merge、push、pull/fetch、Checks/Actions 查询、merge 后清场和失败停止点。
  2. 项目只绑定唯一默认 GitHub 身份：GitHub actor `ai-project-hub-sg`、SSH alias `github-ai`、Windows credential `github-ai`、本地 commit author `notebook <ai-project-hub@outlook.com>`。项目不枚举、不管理设备上的其他 GitHub 账号；若确需其他账号协助，必须由用户当次显式指定账号、凭据和通道，否则其他身份与本项目无关。
  3. 采用用户已接受的通道语义：Git transport（clone/fetch/pull/push）继续 SSH-first，使用 `git@github-ai`；GitHub API/PR/issue/merge/checks 等非 Git transport 使用 HTTPS + 显式 token，token 只从 Windows Credential Manager 的 `github-ai` 内存读取。
  4. 本项目不使用 `gh` 执行 GitHub 操作；浏览器登录态、credential helper 默认结果和全局 git 身份均不作为项目身份权威。
  5. `GIT_GOVERNANCE.md`、`COLLABORATION.md`、`CI_CD.md` 仍分别是政策、协作和 CI 语义权威；新文件只作为操作顺序、通道选择、项目凭据使用边界和失败停止点的操作权威。AGENTS 文档地图、ARCHITECTURE、INFORMATION_AUTHORITY、authority registry 和相关交叉引用同步。
- 背景/问题：现有规则分散在 GIT_GOVERNANCE/COLLABORATION/CI_CD/DEVELOPMENT，缺少执行者面向 issue/PR/merge/push/pull 的统一 GitHub 操作入口；CR-0018 PR 创建时 browser 未登录暴露了账号/凭据选择缺口。用户进一步明确项目不应关心多账号身份矩阵，只需知道本项目使用哪个账号身份。
- 替代方案：继续使用分散文档（入口缺失）；使用 `gh`（默认账号上下文不透明且用户明确禁止）；Git push/pull 也改 HTTPS+token（用户未采用）；只依赖浏览器（不能可靠区分 API 权限）；立即产品化 helper（规范未稳定前过度设计）。
- 批准证据：用户指示“执行cr-0019，本地验证通过后直接commit，push,ci，pr,ci绿后合并”；此前用户明确“项目不应该关心多账号身份矩阵……其他身份都不关心。与本项目无关”并接受推荐通道语义。
- 影响：新增项目级 GitHub 操作 runbook；本批准覆盖本地实施以及本地验证通过后的 commit、push、创建 PR、等待 CI 绿后 merge。不覆盖 release/tag、远端设置、branch protection/secrets 修改、分支删除或 helper 产品化。
- 回滚/变更条件：删除 `docs/GITHUB_OPERATIONS.md` 及 AGENTS/ARCHITECTURE/INFORMATION_AUTHORITY/authority registry 入口即可回滚；既有 GIT_GOVERNANCE 等政策文件不受影响。修改通道语义、项目身份绑定或 `gh` 禁用边界需新决策。


### D-0025：PROJECT_STATUS 活状态模型与 execution tracking 协议

- 日期：2026-12-07
- 状态：approved
- 决定：
  1. 批准实施 CR-0020：重构 `PROJECT_STATUS` 为状态索引、未决问题登记、事故记录和外部事实索引；取消例行“验证快照（历史观察）”机制，验证证据按 commit message、PR body、CI Checks、incident/未决问题和 release/审计材料分层归属。
  2. 批准建立 execution tracking 协议：CR proposal 进入正式批准流程前创建 `[tracking] CR-xxxx:` issue；CR 文件记录稳定 `执行追踪` 字段；批准实施后写 implementation start comment；T1 后实施 commit 使用组合 `Refs: CR-xxxx, #N`（有决策时并列 `D-xxxx`）；issue closeout 记录未批准/放弃/替代/暂缓等结局；非 CR 大型/跨会话/多阶段/高手工操作工作按同一风险原则创建 tracking issue。
  3. execution tracking 的仓库内协议权威为 `docs/COLLABORATION.md`；`docs/GITHUB_OPERATIONS.md` 只承载操作顺序、通道、凭据和授权边界；`docs/GIT_GOVERNANCE.md` 只引用 merge/closeout 相关政策。
  4. `report_project_status.py` 是本 CR 必需交付物，但分两阶段：v1 覆盖本地事实、CR `执行追踪` 字段扫描、仓库内可证明 missing-tracking 子集、查询入口和可选 `--check-github`；v2 再评估完整线上聚合/PR warning workflow。
  5. v1 不做自动 tracking context 硬推断，不把缺失 commit `Refs:` 变为泛化 pre-push/CI 硬失败；缺失发现依靠 CR 稳定字段、PR 声明、report reconciliation 和 merge 前停止点。
  6. 本 CR 不新增 governance contract item；待 issue tracker、change-control、CR 字段三者在下游项目中的谓词/证据模型清楚后，另建小 CR 评估。
  7. CR-0020 按 PR-1/2/3 分阶段实施；作为首个自应用实例，已创建 tracking issue #22 并写 implementation start comment，CR-0020 向前补齐 `执行追踪：#22`。
- 背景/问题：PROJECT_STATUS 当前快照和例行验证快照结构性滞后并制造状态簿记循环；批准实施后到首次 PR 前缺少可恢复的执行锚点；简单硬门禁又会误伤条件式 tracking 规则。用户经多轮审计讨论后确认采用时点制度、稳定字段、组合引用和分层缺失检测。
- 替代方案：继续勤更新当前模型（结构性滞后仍存在）；保留例行验证快照（继续制造验证簿记循环）；merge 后自动状态提交（自指和审计噪音）；完全删除 PROJECT_STATUS（丢失索引价值）；只靠 PR（pre-PR 中断无锚点）；所有 PR 强制 linked issue hard check（条件式规则误伤成本高）；用唯一含字段 CR 自动推断 tracking context 并硬 fail（长期不可靠）。
- 批准证据：用户指示“1.删除之前的合并分支 2.批准cr-0020实施”。
- 影响：批准本地实施 CR-0020，并覆盖 CR 明确列出的首个自应用远端写操作（创建 tracking issue、写 implementation start comment、补齐 CR `执行追踪` 字段）。本地 commit、`git push`、创建/合并 PR、release/tag、仓库设置和其他分支删除仍需当次明确授权；已合并的 `fix/prepush-unicode-output` worktree/本地/远端分支删除由同一用户指示单独授权并已执行。
- 回滚/变更条件：恢复旧 PROJECT_STATUS 模板/checker/references、删除 execution tracking 协议和 report 脚本即可回滚；但这会重新引入状态滞后、验证簿记循环和 pre-PR 中断恢复缺口。


### D-0026：execution tracking closeout 与 merge 历史可读性修正

- 状态：approved
- 日期：2026-12-07
- 批准证据：用户审阅 CR-0020 执行偏差后指示“按建议执行”。
- 决策：批准 CR-0021，修正 closeout/Closes 顺序、阶段 comment 时点、stacked/update-branch 边界和 merge commit 内容要求；登记 CR-0020 实施事故，不改写 main 历史。

### D-0027：PROJECT_STATUS 问题登记与事故记录语义修正

- 状态：approved
- 日期：2026-12-07
- 批准证据：用户指示“开cr按推荐执行吧”。
- 决策：批准 CR-0022；未决问题只保留 open，事故记录倒序并使用 open/mitigated/resolved。

### D-0028：execution tracking 支持多 CR umbrella issue

- 日期：2026-12-07
- 状态：approved
- 决定：
  1. 批准实施 CR-0023：单 CR 默认仍使用 `[tracking] CR-xxxx:` issue；同源、同批复审且初始执行边界一致的一组 CR 可共享 `[tracking] <kebab-case-slug>:` umbrella issue。
  2. 每个 CR 的 `执行追踪` 字段记录当前 primary tracking issue；多个 CR 可引用同一个 `#N`。机器关联以该字段为准，不强制 issue 唯一，也不从标题反推完整范围。
  3. umbrella issue 只作为范围与交接锚点，不用 checkbox 手工镜像批准、PR 或 CI 实时状态；所有 in-scope CR 达到终局后才能 closeout/close，closeout 逐个说明结局或迁移去向。
  4. 若部分 CR 的批准节奏、实施时间、风险或 PR 生命周期分叉，按 T6 迁移到单 CR issue；不得为了少建 issue 把生命周期不同的实施强行绑定。
  5. 批准创建 #31 作为 CR-0023 tracking issue 并写 implementation start comment；批准创建 #32 作为 external-solutions-review 后续 CR 批组的 umbrella tracking issue。#32 的使用不表示 CR-0024/0025/0026 的内容已获实施批准。
- 背景/问题：外部方案评审后续需要拆分多个同源 CR；现行文字暗示一个 CR 必须对应一个 tracking issue，导致重复背景和分散恢复入口。机器检查实际只要求每个 CR 有可解析 `执行追踪` 字段，未禁止多 CR 共享 issue。
- 替代方案：继续严格一对一（噪音和迁移成本高）；拆分 proposal/implementation 两类 issue（流程过重）；只靠分支/PR（无法覆盖 pre-PR 中断恢复）；复合 CR 编号标题（机器与人工扫描复杂）。
- 批准证据：用户指出“一个issue可能可以对应多个cr。但是现在文档似乎强制一个issue对应一个cr这是不合理的”，审阅推荐方案后指示“按推荐执行”。
- 影响：更新 COLLABORATION、GITHUB_OPERATIONS、GIT_GOVERNANCE、required-files、common-pitfalls 和回归测试；CR-0023 由 #31 跟踪，external-solutions-review 批组可使用 #32 作为 umbrella。push、PR、merge 和后续 CR 内容实施仍需分别授权。
- 回滚/变更条件：恢复 CR-0023 修改的协议文字与测试即可回滚；但会重新引入同源 CR 批组无法共享恢复入口的问题。

### D-0029：外部方案评审第一批处置与暂缓/不采纳边界

- 日期：2026-12-07
- 状态：approved
- 决定：
  1. 不合并 `research/external-solutions-2026-12` 分支；外部方案评审研报只作为输入和证据来源，不直接成为基线。
  2. 第一批只起草三个 CR proposal：CR-0024（R1 quality gate 单一事实源）、CR-0025（R2 SKILL metadata）、CR-0026（R3+R7 文档增强）。这些 CR 的创建不等于其实施内容已获批准。
  3. R4、R9、R10、R11、R12、R13 不混入第一批；后续如需推进，逐项单独 CR、单独 review。
  4. R5 SARIF 当前不建 CR。原因：现有检查主要是 blocking gate，CI 失败本身已是呈现通道；持久 code scanning 告警会引入权限、噪音和维护成本。重新评估条件：出现多工具/多项目告警聚合、非阻塞诊断需要长期跟踪，或行内呈现收益明确超过维护成本；在此之前优先轻量 `file:line` 诊断或 GitHub Actions annotations。
  5. R6 发布上游 `.pre-commit-hooks.yaml` 当前不建 CR。原因：它会绕过“脚本复制后必须项目化”的边界，且 pre-commit 的打包、Windows 可执行性、repo-wide 检查参数和 commit-msg/pre-push 差异都不是低成本问题。重新评估条件：脚本演化为 config-driven、版本化的独立 CLI/包；在此之前如需 pre-commit，只考虑下游 `repo: local` 调用已项目化脚本的模板。
  6. R8 `.governance-template.json` 模板漂移检测当前不建 CR。原因：assets 是一次性脚手架/问题清单，项目化后的文档不应与上游模板做文本级三方合并；治理漂移更适合通过 governance contract version/hash 与 coverage artifact 做语义审计。重新评估条件：出现真实下游同步痛点，或模板/脚本被重新定位为稳定分发 artifact。
  7. 批准创建 #32 作为 external-solutions-review CR 批组 umbrella tracking issue，并按 D-0028 的边界使用；若后续批准或实施节奏分叉，按 T6 迁移。
- 背景/问题：外部成熟开源方案评审提出 R1-R13。用户审阅后明确了第一批范围、逐项 review 边界和 R5/R6/R8 暂不采纳的处理方式；需要把“为什么不采纳、何时重新评估”记录下来，避免后续重复争论或误把暂缓当作遗忘。
- 替代方案：把 R1-R13 全部合并为一个大 CR（审核面过大）；不记录不采纳原因（后续容易重复评估）；直接采纳 pre-commit/SARIF/模板同步（成本或语义不匹配）。
- 批准证据：用户逐项指示“1.同意开一个新分支来做cr 不合并research分支 2.做r1 r2的cr 3.docs CR 只合并 R3 R7 … 4.R5 R6 R8 不做cr,记录为什么不采纳或什么条件下重新评估”。
- 影响：创建 CR-0024/0025/0026 proposal 与 umbrella issue #32；R4/R9/R10/R11/R12/R13 留待后续逐项决策；R5/R6/R8 当前不进入实施 backlog。push、PR、merge 和各 CR 内容实施均需另行授权。
- 回滚/变更条件：删除三个 CR proposal 与本决策即可回滚；若用户后续改变范围，按新决策更新或 supersede。

### D-0030：quality gate 单一事实源与 CI/prepush 漂移修正

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0024。`check_prepush.py` 作为本地与 CI 共享 quality gate 单一事实源；CI 只负责 checkout、Python 环境和 diff base 解析，并以 `--mode ci` 显式传入平台参数；统一测试枚举、compile 输入和三点 diff whitespace 语义；不得再维护第二份手工同步的检查清单。
- 背景/问题：quality.yml 漏跑 `test_prepush_env.py`，且 compile、测试枚举、git policy 参数和 diff 语义与 prepush 手工复制，漂移已实际发生。
- 替代方案：文本 parity（只能发现浅层漂移）；直接套用 pre-commit/tox/nox/just（引入额外框架依赖）；继续人工同步（已失败）。
- 批准证据：用户指示“同意，逐个cr实施，逐个cr完整走完合并入main流程后进入下一个cr。”
- 影响：更新 check_prepush.py、quality.yml、CI_CD、DEVELOPMENT 与测试。CR-0024 由 umbrella issue #32 跟踪；本批准覆盖该 CR 的 commit/push/PR/CI 绿后 merge 流程，不覆盖分支删除。
- 回滚/变更条件：恢复 quality.yml 分步清单与旧 prepush 实现即可回滚，但会重新引入漏跑和语义漂移。

### D-0031：SKILL.md 规范 metadata 与版本一致性

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0025。SKILL frontmatter 增加 `license: LGPL-2.1-only`、`compatibility` 与 `metadata.version`；根 `VERSION` 仍是唯一项目版本权威，`metadata.version` 只是分发型派生副本，必须由测试断言一致；contract version 与项目版本保持独立。
- 背景/问题：skill 目录独立复制/链接时许可证、版本和运行环境要求不可机器发现；但新增版本副本必须有机器一致性检查，避免第二事实源漂移。
- 替代方案：只保留根 VERSION（独立分发不可见）；构建生成 frontmatter（成本过高）；引入 YAML 依赖（不符合零依赖取向）。
- 批准证据：用户指示“同意，逐个cr实施，逐个cr完整走完合并入main流程后进入下一个cr。”
- 影响：更新 SKILL.md、reference tests、DEVELOPMENT、CR-0025 与本决策。CR-0025 由 umbrella issue #32 跟踪；本批准覆盖该 CR 的 commit/push/PR/CI 绿后 merge 流程，不覆盖分支删除。
- 回滚/变更条件：移除新增 frontmatter 字段和测试即可回滚，但会失去独立分发时的机器可读许可证/版本信息。

### D-0032：AGENTS 长度预算与检查工具边界文档增强

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0026。把根 AGENTS 长度预算、上下文成本证据、Codex 32KiB 可配置 project-chain budget 的准确边界，以及 gitleaks/detect-secrets、lychee、actionlint 与本仓库零依赖参考脚本的关系写入 references 和 PROJECT_DISCOVERY；不新增强制外部工具依赖或硬长度门禁。
- 背景/问题：原则已要求根文件克制，但缺少可操作预算和外部证据；自研 secrets/links 检查也可能被误信为专业扫描器替代品。
- 替代方案：硬行数门禁（项目差异过大）；直接替换为外部工具（破坏零依赖教学价值）；混入 R9/R11/R12（用户要求后续逐项 review）。
- 批准证据：用户指示“同意，逐个cr实施，逐个cr完整走完合并入main流程后进入下一个cr。”
- 影响：更新 principles、required-files、common-pitfalls、PROJECT_DISCOVERY、CR-0026 与本决策。CR-0026 由 umbrella issue #32 跟踪；本批准覆盖该 CR 的 commit/push/PR/CI 绿后 merge 流程，不覆盖分支删除。
- 回滚/变更条件：删除新增文档段落即可回滚，但会失去外部证据和工具边界说明。

### D-0033：agent-rules 可选适用范围 frontmatter 与嵌套 AGENTS 判定树

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0027。保留 `docs/agent-rules/` 默认机制；允许可选 `applies-to` frontmatter 作为机器可判定适用范围元数据；嵌套 AGENTS 仍仅限子树自包含且目标工具已验证加载的双条件回退，不确定时选择 `docs/agent-rules/`。
- 背景/问题：外部生态支持嵌套 AGENTS 自动加载，但逻辑领域常跨目录；需要在不改变 D-0005 默认分层的前提下补充机器可判定 scope 入口和明确选择判定树。
- 替代方案：全面改用嵌套 AGENTS；维持现状；强制所有领域规则 frontmatter。均不采纳，理由见 CR-0027。
- 批准证据：用户 review PR #38 后指示“cr-0027review通过，更新记录”。
- 纠正记录：先前曾错误把“开始下一批的逐个cr”记为批准证据；用户指出 CR-0027 当时尚未创建，不可能构成预先批准。原证据记录无效，真实批准以本行事后 review 为准；本更正不改写 main 历史。
- 影响：更新 agents-mutation-guard、required-files、agent-rules 模板、CR-0027 与本决策；不修改根 AGENTS 约束区。覆盖 commit/push/PR/CI 绿后 merge，不覆盖分支删除。
- 回滚/变更条件：删除新增 frontmatter 模式和判定树即可回滚。

### D-0034：CODEOWNERS 与 branch ownership 关系说明

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0028。明确 CODEOWNERS 表达 review ownership，`docs/branch-ownership.json` 表达 active feature 分支的 write/change ownership；二者可互补但不能互相推导，不默认自动映射或双向生成。
- 背景/问题：两者都使用路径规则，表面相似，后续项目容易误把 CODEOWNERS 当写入授权，或把 branch ownership 当 review 责任。
- 替代方案：不做说明；用 CODEOWNERS 替代 branch ownership；自动双向同步。均不采纳，理由见 CR-0028。
- 批准证据：用户指示“批准实施到下一个cr草案”。
- 影响：更新 branching-and-pr-gates、required-files、CR-0028 与本决策；不修改根 AGENTS、不新增 CODEOWNERS、不修改脚本。覆盖该 CR 的 commit/push/PR/CI 绿后 merge，不覆盖分支删除或后续 CR 实施。
- 回滚/变更条件：删除新增关系说明即可回滚，但会重新产生概念混淆风险。

### D-0035：PR 侧 tracking reconciliation 窄范围 v2

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0029。新增窄范围 `check_pr_tracking.py`：仅在 PR 显式引用 CR 时 reconciliation；hard fail 限于无 tracking 声明、声明与 CR 字段不一致、tracking issue 不存在/实际是 PR、实施 PR open 而 issue closed 四类客观硬矛盾；其余仅对显式元数据歧义报 needs-review；unavailable 采用保守方案，本身不 hard fail，但显式 CR 实施 PR merge 前持续 unavailable 是 agent 停止点。
- 背景/问题：v1 只能扫描仓库内 CR 字段，无法自动核对 PR body、CR 字段与 GitHub issue 三者关系；纯 warning 又不能防止高置信错误。
- 替代方案：继续人工核对；纯 warning-only；引入 Danger；完整 timeline 聚合。均不采纳，理由见 CR-0029。
- 批准证据：用户指示“批准草案成为正式cr”“unavailable 实施保守方案”，并在确认完整实施边界后回复“同意”。
- 影响：新增 checker、合成测试和 PR CI 步骤；更新 COLLABORATION、GITHUB_OPERATIONS、CI_CD、required-files。该 checker 不检查 commit message 格式，不加入通用 pre-push/commit-msg 默认链，不要求未采用协议的下游使用。覆盖该 CR 的 commit/push/PR/CI 绿后 merge，不覆盖分支删除或后续 CR 实施。
- 回滚/变更条件：删除 checker、CI 步骤和文档小节即可回滚，但会重新依赖人工 merge 前记忆核对。

### D-0036：contract 与 JSONLogic/CEL/Allstar 关系说明

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0030。明确 governance contract 治理文档/批准证据/项目治理覆盖和 consumer 编排，不是运行时授权、服务配置、基础设施政策或仓库设置持续执行器；当前不引入 JSONLogic、CEL、OPA/Rego 或 Allstar，仅在文档中说明关系与重新评估条件。
- 背景/问题：自研三态求值容易被误读为重复造通用 policy engine，也可能反向误读为 contract 可承担运行时政策执行。
- 替代方案：不补说明；直接迁移 JSONLogic/CEL；引入 OPA/Allstar。均不采纳，理由见 CR-0030。
- 批准证据：用户指示“批准实施，开发到下一个cr的review”。
- 影响：只更新 governance-contract reference、CR-0030 与本决策；不修改 contract schema、版本、hash、evaluator、测试向量、coverage artifact、SKILL.md 或脚本行为。覆盖该 CR 的 commit/push/PR/CI 绿后 merge，不覆盖分支删除或后续 CR 实施。
- 回滚/变更条件：删除新增关系说明即可回滚，但会重新产生架构误读和重复评估成本。

### D-0037：CR 模板、类型边界与实施计划格式

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0031。建立 CR template、类型枚举、必备 metadata/section（含下游传播）、条件必备 section 规范、无 checkbox 的实施计划和项目化启用的机器格式检查；未来 CR 批准证据唯一权威为 DECISIONS，CR 通过关联决策链接。
- 背景/问题：CR-0001 至 CR-0031 存在 metadata/section 多代漂移，feature/process/docs/incident 边界不清，tasks/checkbox 易变成第二执行状态源。
- 替代方案：只加可选 tasks 段、只写建议、照搬 OpenSpec checkbox、改名 RFC、批量回填历史 CR、继续双写批准证据。均不采纳，理由见 CR-0031。
- 批准证据：用户指示“review cr-0031和cr-0032通过。执行到这两个合并入main.然后下一个cr需要review”。
- 影响：新增 CR template，更新 required-files/DECISIONS template/COLLABORATION，扩展 check_doc_lifecycle 与测试，并按既有双向防漂移要求将 template 登记入 contract 1.4.0；`--cr-format-start` 未配置时不启用新格式硬检查，上游 prepush 显式从 CR-0031 起启用。覆盖该 CR 的 commit/push/PR/CI 绿后 merge，不覆盖分支删除或后续 CR 实施。
- 回滚/变更条件：删除 template、格式检查和文档规则即可回滚，但会重新出现格式漂移。

### D-0038：PR/issue 执行记录与引用格式单一化修正

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0032。post-merge 清场唯一当次执行记录为 merged PR 的 `post-merge closeout：` comment；PR template 不再预置 post-merge checkbox；tracking issue 手工 checkpoint 同一对象只引用一次并避免 issue 自引用。
- 背景/问题：post-merge checkbox 永久未勾与 comment 实际记录并存；issue comment 中 `#N` 与完整 URL 并列被 GitHub 渲染为重复 PR 链接。
- 替代方案：保留 checkbox 事后补勾、双轨维护、只用 tracking issue、删除手工 checkpoint、批量编辑历史对象、立即机器强制 comment。均不采纳，理由见 CR-0032。
- 批准证据：用户指示“review cr-0031和cr-0032通过。执行到这两个合并入main.然后下一个cr需要review”。
- 影响：只修改上游 `.github/` 模板和 docs 协作规则；无下游传播影响，CI 不读取 issue comment 自引用。覆盖该 CR 的 commit/push/PR/CI 绿后 merge，不覆盖分支删除或后续 CR 实施。
- 回滚/变更条件：恢复 checkbox 与原文即可，但会重新引入双轨记录和重复链接。

### D-0039：临时产物 inbox 与保留输入边界

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0033。根 `inbox/` 是纯本地、永不进入 git 追踪的临时输入区；根 `retained-inputs/` 只用于少数经用户明确授权、需要进入 git 历史或跨工作区依赖的重要输入材料；inbox 状态为 `待吸收/吸收中/待归档/待删除`，并强制执行 48 小时复核；删除和归档均需用户明确授权。
- 背景/问题：临时研报、审计意见和评审输入缺少归属；若 inbox 被 git 追踪并 merge，即使 tip 删除也会进入 main 可达历史；纯本地材料又无法满足重要输入跨工作区依赖。
- 替代方案：允许 inbox 授权进 main、只依赖 `.gitignore`、使用 `archive/` 命名、所有材料都归档、超过 48 小时自动删除/归档、不做机器检查。均不采纳，理由见 CR-0033。
- 批准证据：用户逐项指示“inbox永远不进git追踪，不允许进main”、重要文件进入归档文件夹、状态增加待归档，并确认“那就使用retained-inputs”；随后指示“review通过，执行到合并进main，并完成下一个cr的草拟待review”。
- 影响：`.gitignore` 默认忽略 inbox；`check_doc_lifecycle.py` 增加项目化 inbox/retained-inputs 检查，`check_prepush.py` 上游启用；相关脚本变化会文件可见传播但不默认激活下游语义。编码输出治理明确不属本 CR。
- 回滚/变更条件：删除政策文档、`.gitignore` 项、checker 选项和 reference 说明即可回滚；已授权保留的 retained-inputs artifact 是否移除需另行用户授权。

### D-0040：checker 控制台中文输出编码边界

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0034。`skills/agents-md-authoring/scripts/` 全部 CLI 入口脚本自身 stdout/stderr 统一为 UTF-8 + replacement；新增同目录内部 `_console_output.py` helper，并在 `main()` 内尽早调用；不执行 `chcp`、不修改用户环境、不引入第三方依赖。
- 背景/问题：Windows/CP936 capture 环境中多个 checker 退出码正确但中文输出乱码；只有个别脚本有局部 UTF-8 修正，`check_prepush.py` 只避免崩溃而不保证 UTF-8 bytes，脚本间行为漂移。
- 替代方案：保持现状、只做 errors replacement、要求用户设置 PYTHONUTF8/PYTHONIOENCODING、执行 chcp、全部改英文/ASCII、每脚本复制同一函数、引入 rich/colorama。均不采纳，理由见 CR-0034。
- 批准证据：用户确认“1.接受 2覆盖全部”，随后指示“执行到合并入main”。
- 影响：新增 `_console_output.py` 作为 scripts 必要同目录内部依赖；更新全部 CLI 入口、SKILL/references/ARCHITECTURE/DEVELOPMENT 和 bytes 级 CP936 回归测试。下游复制更新后的 scripts 时必须复制所需 helper 或显式项目化等效实现；检查语义和退出码不变。覆盖该 CR 的 commit/push/PR/CI 绿后 merge，不覆盖分支删除、release/tag 或远端设置。
- 回滚/变更条件：删除 helper 调用与 helper 文件即可回滚，但会重新引入 CP936 capture 中文乱码和脚本间漂移；若 helper 依赖造成下游复制问题，可在新批准后改为每脚本内联等效实现。

### D-0041：skill 源仓库目录更名 skills/ 并沉淀布局治理规范

- 日期：2026-12-07
- 状态：approved
- 决定：批准实施 CR-0035。（1）本仓库技能目录 `skill/` 更名为 `skills/` 并原子更新全部引用；（2）governance contract 新增谓词 `ships_agent_skills` 与条件治理项 `skill.repo-layout`，contract_version MINOR 升级 1.4.0→1.5.0；（3）`references/required-files.md` 承载规范人类解释权威，`references/common-pitfalls.md` 新增复盘条目；（4）新增机器检查臂 `scripts/check_skill_repo_layout.py` 并接入本仓库 prepush/CI 做 dogfooding。历史 CR 文本不回改。root-is-skill 布局按不合规 fail、刻意偏离走 scripts 项目化豁免。
- 背景/问题：本仓库单数 `skill/` 布局偏离生态事实标准（runtime 发现路径、bare skills 仓库、plugin 规范、跨 agent 安装器全部复数 `skills/`），标准消费路径无法发现本技能；review 三连问确认仅文本+contract 枚举不构成可执行约束（coverage validator 强制诚实而非强制完整，参考求值器不扫描文件系统），必须有真实扫描的机器检查臂。
- 替代方案：保持单数、只沉淀不改名、只改名不沉淀、双目录并存/软链、复用谓词 `library_cli_or_skill`、写入本仓库 AGENTS 约束区、不做机器检查脚本。均不采纳，理由见 CR-0035。
- 批准证据：用户审阅 CR-0035 草案后以三连问追问执行链有效性，确认机器检查缺口；草案修订后用户指示"cr-0035review通过，执行到合并入main"。修订过程中的身份漂移处置（repo-local identity 设置）经用户单独确认，其系统性强化另行 CR 处理，不属于本决策。
- 影响：35 个源文件路径引用原子更新；hooks/CI/install/tests/docs 同步；本机 link 模式 junction 需重装；contract MINOR 升级使下游 consumer 覆盖矩阵自动纳入新治理项；companion（ai-project-discovery）事实采集与其自身单数布局整改登记为后续跟进项。覆盖该 CR 的 commit/push/PR/CI 绿后 merge，不覆盖分支删除、release/tag、远端设置或 companion 仓库整改。
- 回滚/变更条件：`git revert` 更名与沉淀提交、junction/hooks 指回旧路径即可回滚；两者可独立 revert。回滚重新引入生态互操作缺失但不破坏功能。

### D-0042：协议分层重构方向——四层架构、单一工具包、contract v2 立项

- 日期：2026-12-08
- 状态：approved
- 决定：批准协议边界审计（retained-inputs/2026-12-08-protocol-layer-audit.md 及其配套解读）提出的重构方向，三个拍板问题全部按报告推荐执行：（1）目标架构采用**四层模型**——核心协议（底线语义）+ 命名 Profiles（可勾选高标准套餐）+ 实现工具 companions + 项目实例；（2）业务检查脚本拆分时**先合成 1 个**统一 `agents-md-governance-tools` 工具包，`ai-signature-guard`/`author-drift-guard` 保持独立，后续按需再细分；（3）正式立项 **contract v2.0.0**（MAJOR）重设计——核心证据从 `target_path` 固定路径升级为「能力义务 + 项目映射（capability/mapping)」，v1.5.x 保留兼容过渡窗口。落地按 Phase 1（仓内无损整顿）→ Phase 2（v2+Profile 设计）→ Phase 3（拆工具仓）→ Phase 4（v1 退役）推进，禁止大爆炸式迁移。
- 背景/问题：审计实证本仓库存在层泄漏（F1 小项目合并文档被 9 个固定路径误判、F2 参考实现脚本路径写成必填证据、F3 反向防漂移逼举例入契约、F5 局部谓词膨胀卡死下游、F7 文档过期撒谎、F8 渐进披露名存实亡）；脚本+测试 6770 行超过全部原则文档与模板总和，仓库定位从「AGENTS.md 编写指南」漂移为小型软件系统。同时 CR-0036（git 身份协议）五轮评审揭示：身份约定枚举块+行为表本质是 Profile 层产物，在无分层架构时无正确安置位置。
- 替代方案：两层模型（核心协议+实现 skills）——高标准无合法安置位置，报告死胡同 B/C 已论证否决；只做 v1.x 修补——target_path 死绑根因不治，否决；Big-bang 一次性迁移——工程风险过高，否决。
- 批准证据：用户指示「决策为 四层 一个工具 v2立项」「开始进入重构阶段」（2026-12-08）。
- 影响：CR-0036 标记 superseded——其枚举约定块+行为表设计作为 Phase 2 身份治理 Profile 的设计素材保留，其 GIT_GOVERNANCE 过期文本修正部分被 Phase 1（CR-0037）吸收；author-drift-guard 收到协议规范移交 issue（ai-project-hub-sg/author-drift-guard#1），实现归该仓库自主；重构批组执行追踪为 umbrella issue #57。各 Phase 的具体 CR 仍须逐个 review 批准，本决策不构成预先批准。
- 回滚/变更条件：Phase 1 为零破坏仓内整顿可逐项 revert；Phase 2/3 启动后如需调整方向，按新 CR/决策处理。

### D-0043：v2 activation 与外部 consumer 验证解绑——决策延迟代价高于错误决策

- 日期：2026-12-23
- 状态：approved
- 决定：解除 migration 设计「consumer 验证先于 activation」的顺序约束——consumer validation 降级为与 activation 平行推进的验证轨道，不再构成 activation 或任何 active 切换的阻塞性前置；「activation 先于 v1 任何削弱」顺序保留，不可颠倒。activation 后发现的协议缺陷按外部 issue 报告 → fix 分支 → spec PATCH 版本演进向前修正（PR #61 为首次实例）。本原则同时落地为本仓 `AGENTS.md` 约束区第 9 条（逐字措辞经用户确认），作为约束区变更的决策依据。
- 背景/问题：activation 以「2c consumer 验证证据」为硬前置，而 consumer 验证依赖外部仓库 ai-project-discovery 的工作节奏——其 consumer 实现虽已基本完成但相对 main 零提交、两线混杂，activation 因此被外部验证节奏劫持 9 天（2026-12-14 → 12-23）。期间无协议本身阻断缺陷的证据，停滞纯由等待外部配合产生；不决策造成的停滞代价比可修正的错误决策更高，且等待期间不产生任何新信息。
- 替代方案：继续等待外部 consumer 验证完成再 activation——停滞无截止时间、不产生信息，否决；推翻 v2 设计重来——无证据表明设计存在阻断缺陷，否决。
- 批准证据：用户 2026-12-23 指示「本项目不再依赖 ai-project-discovery 的外部反馈。假设 consumer 成功。继续演进」，并论述错误决策可经外部 issue 报告和 fix 分支修正、不决策的停滞代价更高；约束区第 9 条逐字措辞经用户确认。
- 影响：`references/governance-v1-v2-migration.md` §1 第 2 条/§3 第 1 条/§4 第 5 步修订为平行轨道口径；CR-0038 追加前提修订说明（原文保留、明确被取代）；`docs/ARCHITECTURE.md` 同步；`AGENTS.md` 约束区新增第 9 条；`references/common-pitfalls.md` 新增复盘条目；issue #62/#63 在决策登记 PR merge 后按本决策写 resolution 并关闭。风险边界：v1 原地 active 不受影响；v2 core 仅 8 条底线义务，误伤面小；activation 是纯位置移动可 `git mv` 回滚；最大 spec 缺陷类别已经 PR #61 shook out。
- 回滚/变更条件：activation 后若发现阻断级协议缺陷，consumer 回退 v1 消费路径、artifact 位置移回 `contract-draft/v2/`；缺陷经 fix 分支与 PATCH 版本向前修正而非撤销决策本身。若外部验证证据日后证明「假设 consumer 成功」不成立，按同一 fix-forward 路径处理，不逆转 activation 时序决策。

### D-0044：高标准临时自我实现桥与 opt-in 切换测试

- 日期：2026-12-23
- 状态：approved
- 决定：本仓在 v2 activation 前 opt-in pilot profile `git-identity-governance`（照 profile §9 D3 冻结原文执行，零 spec 修订，最快路径）；自定义 mechanism 采用如实 partial mapping——以本仓现有脚本加 agent 人工核对为机制本体，不写新实现代码，coverage 对 `identity-drift-enforcement` 维度诚实标注 partial/unknown；不重复建设 author-drift-guard 在途实现。mapping 切换回 opt-in 依赖的触发器为事件驱动：v2 重构完成后、author-drift-guard 等 conforming implementation 证据到达时执行切换 PR。本过程刻意 dogfooding project_custom mapping 与 mapping 切换两条 v2 核心路径。
- 背景/问题：pilot profile 的高标准要求（identity drift enforcement）完整实现尚在 author-drift-guard 在途，若以完整实现为 opt-in 前置，activation 将继续被外部节奏绑定（与 D-0043 解除的劫持同源）；但 D3 绑定要求本仓 opt-in 不晚于 v2 activation，且约束区身份块改造与 opt-in 同步。高标准层因此需要一座有时限、有退出条件的临时桥。
- 替代方案：等 author-drift-guard conformance 证据到达再 opt-in——继续外部依赖，与 D-0043 原则直接冲突，否决；本仓自行完整实现 drift enforcement——重复建设外部在途工作，且实现归 author-drift-guard 仓库自主，否决。
- 批准证据：用户 2026-12-23 指示先完成 v2 重构、高标准暂时用临时方案（将原有方案 wrapper 成本项目自己实现）、v2 重构完成后改换回 opt-in 依赖、顺便检测自定义 mapping 与切换 opt-in 是否有问题；三项确认（决策点 A activation 前 opt-in 照 D3 冻结原文、决策点 B/A1 如实 partial mapping、约束区第 9 条措辞）；切换触发器口径经用户确认为事件驱动（外部实现证据到达）。
- 影响：本仓 dogfooding 与高标准临时自我实现桥单独立 CR 送审（编号经用户确认为下一序号，文件创建前本文不引用），方向以本条先行登记；CR 文档本身仍须 review 批准后才实施；约束区身份块改造未预授权，实施前须展示最小 diff 并获当次确认（核心不变量 8）；mapping 切换 PR 属事件驱动后续，届时逐项授权。
- 回滚/变更条件：若 partial mapping 暴露协议表达缺陷，按 D-0043 的 fix-forward 路径修正 spec；若 conforming implementation 长期不成熟，重新评估高标准安置，不无限期维持临时桥而不决策。

### D-0045：核心不变量第 9 条上升为模板通用约束——传播裁决与传播分析缺口登记

- 日期：2026-12-23
- 状态：approved
- 决定：D-0043 落地的本仓约束区第 9 条定性为**应上升的通用治理原则**，其泛化形式写入 `skills/agents-md-authoring/assets/AGENTS.template.md` 核心不变量通用清单（模板原第 9 条占位符顺延为第 10 条）；失败模式的深度案例与根因仍由 `references/common-pitfalls.md` 第 37 条承载，模板行保持克制不复制案例细节；`references/principles.md` 不改动——其定位为 AGENTS.md 编写原则而非治理行为原则，且重复承载同一原则违反单一权威来源。
- 背景/问题：第 9 条登记批把不变量插入本仓约束区时，执行方案与实施均未提出传播评估问题；用户在 review 中指出本仓 AGENTS.md 核心内容与 skill 传播面存在通道，「该变更与 skill 无关」的定性错误。核查确认：`assets/AGENTS.template.md` 核心不变量节确实承载泛化传播面（模板清单与本仓清单为筛选式泛化关系，既非镜像复制也非彼此无关，模板末条为项目特有占位符）；传播评估缺口真实存在。
- 替代方案：定为项目特有约束、仅以 pitfall 37 承载泛化教训——用户裁决否决（该原则对 agent 运营的项目普适，缺失代价高于纳入代价）。
- 批准证据：用户 2026-12-23 裁决「应该上升」；模板传播面事实核查（模板核心不变量节、CR 模板下游传播机制）于当次对话展示。
- 影响：`assets/AGENTS.template.md` 核心不变量新增第 9 条泛化表述、占位符顺延；本仓 `AGENTS.md` 第 9 条原文不变（其逐字措辞已经用户确认，模板化是下游起点变化、不影响本仓约束区权威）。传播缺口暴露的机制性问题——skill 生产仓缺少区分项目自身治理文档与 skill 承载文档的角色机制、转换规则与对应关系登记——经用户指示登记为 issue #67 后续梳理，不属本决策实施范围；本决策不预授权 #67 的任何机制设计结论。
- 回滚/变更条件：若下游采用反馈表明该条普适性不足或措辞引发误用，按变更控制修订模板。

### D-0046：opt-in git-identity-governance 与配套实例声明

- 日期：2026-12-24
- 状态：approved
- 决定：本仓 opt-in profile `git-identity-governance`，`opt_in_source` 为 decision_log（v2 §6.3 opt-in 证据首优先级）。version/sha256 **不复制进本决策**——以 `skills/agents-md-authoring/profiles/git-identity-governance/profile.json` 现场值为准：manifest 是版本与 hash 的唯一权威载体，coverage 生成时机器化 pin 当时值；profile 演进经 PATCH+ 版本纪律表达，本 opt-in 持续有效直至显式 opt-out 或重新评估。两项配套实例声明：
  1. **roster 单一机器可解析权威位置**（`allowed-roster-governance` obligation 的 decision 要求）为 `governance/identity-roster.jsonl`（`identity-roster-jsonl-v1` 冻结接口），位置权威登记于 `docs/authority-registry.json` 的 `identity-roster` 条；mutation policy：roster 增删须用户当次明确批准并记录于本文件，agent 不得自行增删。
  2. **漂移确认事件（如发生）的记录位置**（`drift-confirmation-recording` obligation 的事先声明要求）为本文件人工批准记录表/决策条目，去身份化表达（只记计数、处置、理由，不记身份细节）；语义参照 author-drift-guard 的 confirmation event 模型，本仓暂以人工记录承载。
- 背景/问题：D-0044 已批准 activation 前 opt-in 方向；CR-0039 阶段 1 第 1/4/5 条要求三项声明入档。`git-identity-governance:multi_contributor` 谓词判定为 true（运营者平台侧 merge authoring 计入，profile §5 判定细则第 3 条），`allowed-roster-governance` obligation 适用。
- 替代方案：version/sha256 字面值 pin 进决策文本——否决：字节级 pin 复制进决策即制造第二权威，profile PATCH 递增立即使决策文本失步；时点 pin 的合法载体是 coverage artifact（生成时机器化记录 id/version/hash/spec_sha256）。
- 批准证据：CR-0039 经用户 2026-12-24 当次明确授权 merge（PR #68）构成批准；roster 形态、位置权威与 mutation policy 文案经用户 2026-12-23 逐项裁决确认。
- 影响：本仓自本决策起处于该 profile opt-in 状态，profile obligations 在 coverage 中按自身 scope 求值并与 core completion 分别报告。roster 数据文件、GIT_GOVERNANCE 政策节、registry 登记随 CR-0039 阶段 1 实施同步建立。
- 回滚/变更条件：opt-out 或 pin 方式变更属新决策；profile 语义演进（MINOR/MAJOR）到达时重新评估 opt-in 延续性。

### D-0047：identity-drift-enforcement 机制选举——project_custom 人工桥 mapping

- 日期：2026-12-24
- 状态：approved
- 决定：`git-identity-governance:identity_drift_enforcement` capability 映射为 project_custom mapping（v2 §4.2 来源优先级最高级）：「agent-mediated push 前人工核对 + 本仓 prepush 既有门禁」为机制本体，零新增执法实现代码。人工核对判定语义与约束区两重期望一致：outgoing 作者逐 commit 与本机当前 git config 一致性比对、与上次 push 引入作者的人工比对（baseline 人工近似）、roster 合法集合对照（人工读取 roster，位置经 authority-registry 解析）；发现偏离即暂停并询问，**不以名单成员资格单独放行**（设备绑定语义——白名单成员资格不构成设备上下文的使用许可）。**如实能力边界**：(1) 无机器强制层——drift 检查 hook 未安装，机制靠 agent 行为层人工执行；(2) baseline 为人工近似而非 reflog 自动化还原，精度与可靠性如实降级；(3) 无结构硬报错扫描器；(4) roster 格式无本地机器校验（schema 校验属 conforming implementation 职责）；(5) 确认闭集以对话形式人工执行。本 mapping 是 D-0044 批准的**临时桥**，退出条件为 conforming implementation 证据到达（事件驱动切换回 opt-in 依赖）。**叠加声明（CR-0039 切换层 A 项）**：`author-drift-guard.json` 机制 config 提前落位于仓库根，**inert 状态**——机器层未安装、声明先行，config 存在不构成机器强制已在位的证据；其 `roster.path` 与 authority-registry 登记指向同一文件，创建时点一致性已经 author-drift-guard 实现端到端机器验证（2026-12-23：config 解析、roster 加载、email hygiene 扫描全绿），切换时点将再次人工核对。
- 背景/问题：高标准层完整实现归 author-drift-guard 在途建设；以其成熟为 opt-in 前置则重陷外部节奏绑定（与 D-0043 解除的劫持同源），D3 绑定时序又要求 opt-in 不晚于 activation。本 mapping 同时是 project_custom 路径与「producer 充当 consumer」两条协议路径的首次端到端实例。补充现场事实（2026-12-23）：author-drift-guard 仓自述 v2 改造完成（self-assessed，以该仓现场为准）——切换触发器可能比预期更近，但不改变桥设计：两条 dogfooding 路径的协议测试价值独立于外部就绪度。
- 替代方案：本仓完整自实现 drift enforcement——重复建设外部在途工作，否决（D-0044）；不做桥直接以 missing 标注入 opt-in——不满足高标准层立项意图且放弃协议路径测试价值，否决。
- 批准证据：D-0044 桥方向批准；CR-0039 merge 批准；用户 2026-12-23 裁决切换层「C 为体、A 可选叠加」、设备绑定两重期望语义入约束区、不以名单成员资格单独放行。
- 影响：coverage 中 `identity-drift-enforcement` 维度如实标 partial 并引用本条边界清单；约束区「暂停并询问」软门语义不变。机制自动化缺位期间，push 前人工核对责任在 agent 行为层，无机器兜底。
- 回滚/变更条件：桥暴露协议表达缺陷按 D-0043 fix-forward 路径处理；conforming implementation 长期不成熟则重新评估高标准安置（D-0044 回滚条款），不无限期维持临时桥而不决策；mapping 切换 PR 届时逐项授权，本决策不预授权。

### D-0048：身份约束模板不预置贡献者 policy 默认值

- 日期：2026-12-25
- 状态：approved
- 决定：`assets/AGENTS.template.md` 贡献者身份约定中的 legacy 三枚举必须以未选择占位形式存在，实例化时由用户显式选择并写成精确独立行；模板不得把 `每次单独询问` 或任一枚举静默固化为默认政策。AGENTS 约束块只保留最小行为红线与治理文档指针；枚举实例化规则、mechanism/roster/decision_log checklist 与 legacy fallback/config mode 权威边界由 `assets/GIT_GOVERNANCE.template.md` 承载。consumer onboarding / roster mapping 的完整设计由 issue #76 后续处理，不在本决策中展开。
- 背景/问题：CR-0038 2d activation PR review 发现初版模板虽然消除 email hygiene hard error，但直接写入 `约定：每次单独询问`，会把 agent 保守默认以既定政策姿态复制到下游；同块还压缩了 roster/baseline/机制语义，削弱 AGENTS 入口与 GIT_GOVERNANCE 权威分层。
- 替代方案：保留固定 `每次单独询问` 行——机器兼容简单但重复“agent 默认值静默固化为用户政策”失败模式，否决；完全移除 legacy 三枚举——降低 legacy fallback 可发现性且不利于迁移兼容，否决；activation 后另行处理——会让已审查问题随 PR 合入，否决。
- 批准证据：用户 2026-12-25 指出「我认为AGENTS.template.md的措辞过于啰嗦，将很多具体实现细节写在了agents.md里。这是不必要的,探索这里是否有问题，是否需要优化」，并在审阅分析后明确指示「立即做pr#75的修正」。
- 影响：本决策覆盖 `assets/AGENTS.template.md` 约束区模板身份块与 `assets/GIT_GOVERNANCE.template.md` 身份机制/roster 指引修正；不修改本仓根 `AGENTS.md` 约束区、contract v2 artifact 字节、profile spec 或 `validate_core.py`。issue #76 只登记后续专项工作，不预授权实施时间或方案。
- 回滚/变更条件：若 #72/#73 或 consumer onboarding 专项定案要求不同权威层级/多源头撰写协议，按新决策修订模板；任何恢复默认值或身份取值写入的行为都需新的显式批准。

## 人工批准记录

| 批准对象 | 批准范围 | 批准人/来源 | 日期 | 证据 | 备注 |
|---|---|---|---|---|---|
| 项目创建方向 | 在 `E:\github` 创建仓库并使用 github-ai 身份 | 用户 | 2026-11-27 | 本轮初始请求 | 未包含远端创建/push 授权 |
| commit 中文约束 | 后续提交使用中文并添加规范 | 用户 | 2026-11-27 | 本轮追加要求 | 已落实为 D-0002 |
| CR-0001 缺口补齐 | open-main-PR、license、review guide、分支脚本纳入 skill | 用户 | 2026-11-27 | 用户回复“确认” | 已落实为 D-0004 |
| CR-0002 窄范围 mutation guard | 约束区 mutation 授权、沉淀上升、agent-rules 分层纳入 skill | 用户 | 2026-11-27 | 用户提出三方向并回复"确认" | 已落实为 D-0005；否决泛化 control-plane 审核 |
| CR-0003 显式身份与 SSH-first 远端传输 | 本地仓库初始化身份、SSH-first Git 传输、SSH alias 检查、HTTPS API/PR 边界纳入 skill | 用户 | 2026-11-28 | 本轮明确需求描述 | 已落实为 D-0006 |
| CR-0003 HTTP(S) 例外严格程度 | HTTP(S) Git remote 默认不允许；仅用户明确批准的逐仓库例外可用 | 用户 | 2026-11-28 | 用户回复“1.确认” | D-0006 实施口径确认 |
| CR-0002 mutation guard 实施审核 | 约束区 mutation、沉淀上升、agent-rules 分层及参考实现 | 用户 | 2026-11-29 | 用户回复“接受，没有需要修改的” | D-0005 落地实施接受 |
| 本轮变更本地提交 | 当前工作区 CR-0003 及配套治理记录 | 用户 | 2026-11-29 | 用户回复“commit吧” | 仅授权本地 commit；不包含 push、远端创建或其他远端操作 |
| commit checker 编码修复本地提交 | 当前工作区 stdin/stdout 编码健壮性修复及测试文档 | 用户 | 2026-11-29 | 用户回复“commit” | 仅授权本地 commit，不含 AI 署名 |
| 远端 SSH 连接与首次 push | 为 `ai-project-hub-sg/agents-md-authoring` 配置 SSH remote 并 push `main` 以核实 CI 信号 | 用户 | 2026-11-29 | 用户说明远端已创建，并要求查询本机 git/SSH 别名、使用 SSH 连接远端、“可以push来验证ci了” | 仅当次授权；不包含强推、删除分支、PR/merge/release 或修改仓库设置 |
| CR-0004 AGENTS 约束修正与 CI 建立 | 约束区远端状态句修正、quality workflow、CI-only checkout HTTP(S) 例外 | 用户 | 2026-11-29 | 用户回复“1.批准修改 2.建立ci”，并选择“批准 CI-only 例外” | 不包含 branch protection、secrets、PR/merge/release、仓库设置或后续 push 授权 |
| CR-0004 commit 与 SSH push | 当前工作区 CR-0004 本地提交、push `main` 并检查 Actions 实际结果 | 用户 | 2026-11-29 | 用户对本轮两项明确授权问题回复“同意” | 仅当次授权；若 CI 失败需修复后再 push、或需仓库设置/PR/release，仍需另行授权 |
| CI 环境隔离修复 commit 与 SSH push | `tests/test_reference_scripts.py`、TEST_PLAN、PROJECT_STATUS 的修复提交、push `main` 并检查第二次 Actions 结果 | 用户 | 2026-11-29 | 用户在 CI 修复授权问题中选择“commit 并 push” | 仅当次授权；不包含额外修复、强推、PR/release 或仓库设置 |
| CR-0005/CR-0006/CR-0007 实施 | governance contract、本仓库版本/安装源治理、PROJECT_STATUS 时间语义重构 | 用户 | 2026-12-03 | 用户回复“批准三个cr” | 仅批准实施范围；commit、push、tag/release、runtime 链接变更、许可证与安装器均需另行授权 |
| CR-0008 开放问题处置 | 仓库名确认、copy/link 安装器、LGPL-2.1 only、runtime 安装决策框架修正 | 用户 | 2026-12-03 | 用户逐项决策并两次纠正语义框架、补充中文路径约束 | 含分别 commit、CI 全绿后 PR 进 main、去除 AI 署名的流程授权；merge 后切换本机 runtime 链接到稳定 main worktree（该实施口径后由 D-0017 澄清并取代） |
| CR-0009 本地 pre-push 门禁 | check_prepush.py + hook 样板 + 文档流程，根治 commit 不合规 CI 失败复发 | 用户 | 2026-12-03 | 用户指示"cr-0009实施，正好验证之前的变更" | 实施范围授权；commit/push/PR 按当次授权另行确认 |
| CR-0010 merge commit CI 治理事故修复 | checker 豁免 merge commit、merge 后强制核对流程、branch protection | 用户 | 2026-12-03 | 用户指出事故并指示"开一个分支，修复大问题" | 实施范围授权；branch protection 远端设置单独确认 |
| CR-0011 协作闭环实施 | 文档一致性清算、编码闭环、文档生命周期检查、协作通道模板；含删除三个已合并滞留远端分支与安装本机 pre-push hook 授权 | 用户 | 2026-12-03 | 用户指示"可以执行cr-0011了"、"执行吧，顺便测一测使用github平台来记录运行状态的实际运转情况" | 用户明确不启用 auto-delete head branches；不含 branch protection、merge queue、runtime 变更 |
| CR-0012 contract consumer-ready 协议硬化 | canonical hash、reference evaluator/test vectors、coverage artifact、companion 定位语义；contract 1.2.0 | 用户 | 2026-12-03 | 用户阅读 issue #12 分析后回复“同意，按推荐执行” | 仅批准本地实施；push、PR、merge、issue 操作、release/tag、远端设置均需另行授权 |
| CR-0013 runtime link/main worktree 治理纠正 | copy 固定版本、link 锚定唯一主 main 工作树、feature 独立 worktree、merge 后同步本地 main；含删除 obsolete detached main worktree 与重连 runtime link | 用户 | 2026-12-03 | 用户指出 copy/link 正确语义并指示“删除，加文档治理” | 仅批准本地实施与当次 runtime 纠正；commit、push、PR、merge、release/tag、远端设置均需另行授权 |
| CR-0014 commit message 规范一致性修正 | 完整首行 72 显示列、type/merge 语义边界、机器规则写回规范、TEST_PLAN 编号唯一性；含本地审计与本地实施 | 用户 | 2026-12-03 | 用户指示“把上面两个缺口做一个新的cr来修正。摘要使用方案B”，并要求审计类似缺口一并修复 | 仅批准本地实施；commit、push、PR、merge、release/tag、远端设置与 AGENTS 约束区变更均需另行授权 |
| CR-0015 文档生命周期纳入 contract | contract 新增 docs.lifecycle-consistency item 并升至 1.3.0；含本地实施 | 用户 | 2026-12-04 | 用户指示“完成cr-0014后新开一个cr来做q-0017” | 仅批准本地实施；commit、push、PR、merge、release/tag、远端设置均需另行授权 |
| CR-0016 平台 merge 身份政策 | 选项 A 不适用例外及 GIT_GOVERNANCE 文档实施 | 用户 | 2026-12-04 | 用户指示“cr-0016按推荐执行” | 含 commit/push/PR/merge 流程授权（按本批指令） |
| CR-0017 prepush 事故登记 | 追溯登记文档，不改代码 | 用户 | 2026-12-04 | 用户指示“建立cr记录，这值得被登记” | 同上流程授权 |
| CR-0018 验证行宽容化与创建前门禁 | checker 验证 section 宽容化、commit-msg 样板、诊断/测试与文档同步；含本地实施 | 用户 | 2026-12-06 | 用户指示“批准执行cr-0018,同意使用cr的建议” | 仅批准本地实施；commit、push、PR、merge、release/tag、远端设置与 hook 安装均需另行授权 |
| CR-0019 GitHub 使用操作规范 | 新增 GitHub 操作 runbook、项目身份绑定、通道语义与凭据边界；含本地实施及验证通过后的 commit/push/PR/CI 绿后 merge | 用户 | 2026-12-07 | 用户指示“执行cr-0019，本地验证通过后直接commit，push,ci，pr,ci绿后合并” | 不含 release/tag、远端设置、branch protection/secrets 修改、分支删除或 helper 产品化 |
| CR-0020 PROJECT_STATUS 活状态与 execution tracking | CR-0020 本地实施及 CR 明确的 tracking issue #22 首个自应用写操作；按 PR-1/2/3 分阶段实施 | 用户 | 2026-12-07 | 用户指示“1.删除之前的合并分支 2.批准cr-0020实施” | 不覆盖本地 commit、push、创建/合并 PR、release/tag、仓库设置或其他分支删除 |
| AGENTS 约束区状态查询语义修正 | 将“远端当前状态见 PROJECT_STATUS”修正为现场查询 git/GitHub、PROJECT_STATUS 只作查询入口 | 用户 | 2026-12-07 | 用户指示“授权完整流程，另外授权改动约束区，修正到与项目真实情况符合” | 仅限该约束句的最小语义修正；不放宽 push/merge/分支清理授权边界 |
| CR-0022 PROJECT_STATUS 问题/事故语义修正 | 本地实施 CR-0022 与 tracking issue #29 自应用 | 用户 | 2026-12-07 | 用户指示“开cr按推荐执行吧” | 不覆盖 commit、push、创建/合并 PR |
| CR-0021 execution tracking closeout 与 merge 可读性修正 | 本地实施 CR-0021、tracking issue #27 自应用及 issue #22 correction comment | 用户 | 2026-12-07 | 用户指示“按建议执行” | 不覆盖 commit、push、创建/合并 PR、分支删除或 main 历史改写 |
| fix/prepush-unicode-output 已合并分支清理 | 删除对应 worktree、本地分支和远端分支 | 用户 | 2026-12-07 | 用户指示“1.删除之前的合并分支 2.批准cr-0020实施” | 删除前已核验 head 已合并进 origin/main 且 worktree clean |
| CR-0023 execution tracking umbrella 协议 | 本地实施 CR-0023、创建 issue #31 并写 implementation start comment、创建 umbrella issue #32 供 external-solutions-review CR 批组使用 | 用户 | 2026-12-07 | 用户指出一个 issue 可对应多个 CR 并指示“按推荐执行” | 不覆盖 commit、push、创建/合并 PR，也不表示 CR-0024/0025/0026 内容已获实施批准 |
| 外部方案评审第一批 CR 草案 | 起草 CR-0024/0025/0026、记录 R5/R6/R8 暂不采纳原因与重新评估条件；不合并 research 分支 | 用户 | 2026-12-07 | 用户逐项指示第一批 CR 范围和 R5/R6/R8 处理边界 | 仅授权本地草案与决策记录；各 CR 内容实施、commit、push、PR、merge 均需另行授权 |
| CR-0024 quality gate 单一事实源 | 本地实施、commit、push、创建 PR、CI 绿后 merge；tracking 使用 umbrella issue #32 | 用户 | 2026-12-07 | 用户指示“同意，逐个cr实施，逐个cr完整走完合并入main流程后进入下一个cr。” | 不覆盖分支删除、release/tag、远端设置或后续 CR 实施 |
| CR-0025 SKILL metadata | 本地实施、commit、push、创建 PR、CI 绿后 merge；tracking 使用 umbrella issue #32 | 用户 | 2026-12-07 | 用户指示“同意，逐个cr实施，逐个cr完整走完合并入main流程后进入下一个cr。” | 不覆盖分支删除、release/tag、远端设置或后续 CR 实施 |
| CR-0026 长度预算与工具边界文档增强 | 本地实施、commit、push、创建 PR、CI 绿后 merge；tracking 使用 umbrella issue #32 | 用户 | 2026-12-07 | 用户指示“同意，逐个cr实施，逐个cr完整走完合并入main流程后进入下一个cr。” | 不覆盖分支删除、release/tag、远端设置或后续 R4/R9/R10/R11/R12/R13 实施 |
| CR-0027 agent-rules scope 元数据 | 事后 review 接受已合并内容，并更正原无效批准证据；tracking issue #37 | 用户 | 2026-12-07 | 用户指示“cr-0027review通过，更新记录” | 原“开始下一批的逐个cr”不是有效批准；本行不构成对后续 CR 的预先批准 |
| CR-0028 CODEOWNERS 关系说明 | 本地实施、commit、push、创建 PR、CI 绿后 merge；tracking issue #40 | 用户 | 2026-12-07 | 用户指示“批准实施到下一个cr草案” | 不覆盖分支删除或后续 CR 实施 |
| CR-0029 PR tracking reconciliation | 本地实施、commit、push、创建 PR、CI 绿后 merge；tracking issue #42 | 用户 | 2026-12-07 | 用户指示“批准草案成为正式cr”“unavailable 实施保守方案”，并在确认完整实施边界后回复“同意” | 不覆盖分支删除或后续 CR 实施 |
| CR-0030 contract 政策生态关系说明 | 本地实施、commit、push、创建 PR、CI 绿后 merge；tracking issue #44 | 用户 | 2026-12-07 | 用户指示“批准实施，开发到下一个cr的review” | 不覆盖分支删除或后续 CR 实施 |
| CR-0031 CR 模板、类型边界与实施计划格式 | 本地实施、commit、push、创建 PR、CI 绿后 merge；tracking issue #46 | 用户 | 2026-12-07 | 用户指示“review cr-0031和cr-0032通过。执行到这两个合并入main.然后下一个cr需要review” | 不覆盖分支删除或后续 CR 实施 |
| CR-0032 PR/issue 执行记录与引用格式单一化 | 本地实施、commit、push、创建 PR、CI 绿后 merge；tracking issue #47 | 用户 | 2026-12-07 | 用户指示“review cr-0031和cr-0032通过。执行到这两个合并入main.然后下一个cr需要review” | 不覆盖分支删除或后续 CR 实施 |
| CR-0033 临时产物 inbox 与保留输入边界 | 本地实施、commit、push、创建 PR、CI 绿后 merge；tracking issue #50 | 用户 | 2026-12-07 | 用户指示“review通过，执行到合并进main，并完成下一个cr的草拟待review” | 不覆盖分支删除、release/tag、远端设置或后续 CR 实施 |
| CR-0034 checker 控制台中文输出编码边界 | 本地实施、commit、push、创建 PR、CI 绿后 merge；tracking issue #52 | 用户 | 2026-12-07 | 用户确认“1.接受 2覆盖全部”，随后指示“执行到合并入main” | 不覆盖分支删除、release/tag、远端设置或后续 CR 实施 |
| CR-0035 skill 源仓库目录更名 skills/ 并沉淀布局治理规范 | 本地实施、commit、push、创建 PR、CI 绿后 merge；本机 junction 迁移；tracking issue #54 | 用户 | 2026-12-07 | 用户指示“cr-0035review通过，执行到合并入main” | 不覆盖分支删除、release/tag、远端设置、companion 仓库整改或后续 CR 实施 |
| 协议分层重构方向（四层/单一工具包/contract v2） | D-0042 三项拍板与重构启动；CR-0036 superseded 拆解；调研文件归档 retained-inputs/ | 用户 | 2026-12-08 | 用户指示「决策为 四层 一个工具 v2立项」「将调研分支三个文件放入永久保存的保存文件夹进行保存」「开始进入重构阶段」 | 各 Phase CR 逐个 review；不构成预先批准 |
| CR-0037 Phase 1 仓内无损边界整顿实施 | 本地实施、commit、push、创建 PR、CI 绿后 merge；契约 MINOR 1.5.0→1.6.0；tracking 归 umbrella #57 | 用户 | 2026-12-08 | 用户指示「批准cr-0037」 | 不覆盖分支删除、release/tag、Phase 2/3 立项、contract v2 设计或约束区变更 |
| activation 与外部验证解绑及决策延迟原则（D-0043） | migration 三处修订为平行轨道、AGENTS 约束区新增第 9 条、CR-0038 前提修订、ARCHITECTURE/common-pitfalls/CHANGELOG 同步；决策登记 PR 的本地实施、commit、push、创建 PR；#62/#63 resolution 与关闭（merge 后） | 用户 | 2026-12-23 | 用户指示「本项目不再依赖 ai-project-discovery 的外部反馈。假设 consumer 成功。继续演进」及决策延迟论述；第 9 条逐字措辞确认；migration §1 第 2 条修订文本确认 | merge 未授权，CI 绿后须再问；不含 activation 实施、Phase C/D 或分支删除 |
| 高标准临时自我实现桥与 opt-in 切换方向（D-0044） | activation 前 opt-in pilot profile 照 D3 冻结原文、如实 partial mapping、事件驱动切换回 opt-in 依赖 | 用户 | 2026-12-23 | 用户指示临时方案 wrapper 自我实现、v2 后改回 opt-in 依赖、检测自定义 mapping 与切换；决策点 A/B 与触发器口径确认 | 方向级批准；对应 CR 文档本身仍须 review；约束区身份块改造未预授权 |
| 第 9 条上升模板通用约束（D-0045） | `assets/AGENTS.template.md` 核心不变量新增泛化条目与占位符顺延、DECISIONS 登记、并入决策登记 PR 的 commit 与 push；issue #67 登记 | 用户 | 2026-12-23 | 用户裁决「应该上升」及「开一个 issue 记录文档角色二分机制需求」 | principles.md 与本仓 AGENTS.md 第 9 条不改动；merge 仍未授权；#67 机制设计结论不预授权 |
| CR-0039 v2 dogfooding 与临时自我实现桥提案 | 提案 review 与 merge——merge 构成 CR 批准（变更控制）；实施按 CR 阶段拆分另行提交 | 用户 | 2026-12-24 | 用户当次明确指示「授权merge」 | 阶段 1 必须先于 activation PR 合入（D3 绑定时序）；约束区改造 diff 按核心不变量 8 当次确认、未预授权；coverage 裁决不入库 |
| CR-0039 阶段 1 实施与约束区身份块改造 | 阶段 1 实施范围：opt-in 决策入档、roster 建立、文档群登记、GITHUB_OPERATIONS 指针化、机制选举入档、inert config 叠加落位；约束区身份块单行改造 diff 经展示并当次确认 | 用户 | 2026-12-24 | 用户指示「授权，启动吧」；约束区 diff 经展示后回复「1.约束区确认diff」 | commit/push/PR 按当次授权另行确认；AI 署名块与远端传输块不动；inert config 以接口现场核对为前提，两个如实声明义务适用 |
| CR-0038 2d activation 实施 | artifact 纯位置移动入 `contract/v2/`、v2 路由与仓库文档 wiring、`assets/AGENTS.template.md` 约束区模板身份块机制+指针改造、activation PR 创建与 push；tracking issue #57 | 用户 | 2026-12-25 | 用户指示「activation PR（CR-0038 2d）启动」并回复「继续」 | merge 未授权；不修改冻结 spec/artifact 字节、本仓根 `AGENTS.md` 约束区、外部仓库、release/tag 或远端设置；模板约束面变更的设计依据为 CR-0038/profile D2，方向决策见 D-0042 |
| CR-0038 2d activation review 修正与 #76 登记 | 创建 consumer onboarding / roster mapping 专项 issue #76；修正 PR #75 身份模板显式选择、GIT_GOVERNANCE 接入指引、migration 说明与回归测试；commit/push 更新 PR | 用户 | 2026-12-25 | 用户指示「开一个issue 将现在的思考提交上去……先做，做到这里再说」「立即做pr#75的修正」「activation 后单独做小修 validate_core.py --help 的 draft 路径示例」 | merge 未授权；`validate_core.py` 小修须待 activation 后单独处理；#76 具体实施时机和方案不预授权；模板约束面裁决见 D-0048 |
