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
- 状态：proposed
- 决定：首版只提供 skill 源目录与手动复制/链接说明，暂缓 install.ps1/install.sh。
- 背景/问题：自动安装器涉及目标目录规范、Windows junction、PowerShell 5.1 编码和覆盖策略，需单独设计验证。
- 替代方案：复制 author/ai-signature-guard 的安装模式；但当前授权范围主要是 AGENTS 编写指导 skill。
- 批准证据：无，待用户确认。
- 影响：安装便利性较低，但首版范围更可控。
- 回滚/变更条件：用户要求安装器或目标目录明确后立即补齐。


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
