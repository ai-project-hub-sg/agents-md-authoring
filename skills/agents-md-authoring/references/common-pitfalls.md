# 共性问题清单（来自六个项目的复盘）

这些问题在多个项目中反复出现。编写或审计 `AGENTS.md` 时，应逐项检查，而不是等问题再次出现。

## 1. 根文件变成项目日记

症状：

- `AGENTS.md` 里写“当前阶段/待审核/验证通过/最近批准”。
- 每完成一步都要改根文件，或根文件长期不更新而误导后续会话。
- 状态信息在根文件、状态文档、决策文档中多份复制。

处理：

- 根文件只保留“先读状态文档”的规则。
- 当前状态统一写 `docs/PROJECT_STATUS.md`。
- 批准证据写 `docs/DECISIONS.md`。

## 2. 同一事实多处维护导致失步

典型例子：线框文件头部写“draft 待审核”，但 PROJECT_STATUS/DECISIONS 已记录批准；或者某文档说远端未配置，另一个文档说已配置。

处理：指定权威来源；其他文件删除副本或只引用。多文档项目用 `INFORMATION_AUTHORITY` + registry + CI 扫描 stale phrase。

## 3. 把政策当作已配置事实

典型例子：文档写了“禁止直接 push main”，但 GitHub 分支保护实际未配置；写了 CI/CD 规范，但 workflow 不存在或未触发。

处理：文档严格区分：

- 政策：应该怎样。
- 配置：实际已经怎样，证据是什么。
- 结果：本次验证/CI 是什么。

## 4. 远端配置不可入库而被遗忘

GitHub 分支保护、secrets、token、远端仓库是否存在等状态不在 git 内容里。提交文档不会自动配置远端。

处理：在 GIT_GOVERNANCE/CI_CD 写明远端配置清单和验证方式；当前配置状态写 PROJECT_STATUS 或外部平台证据。

## 5. 机器解析字段措辞漂移

症状：hook/脚本期待 `约定：push 前必须剥离署名`，文档却写成近义词 `禁止保留署名推送`。人看差不多，机器解析失败或行为不一致。

处理：

- 机器解析字段必须原样使用枚举值。
- 在专门文档中列出合法枚举。
- 用脚本/测试验证模板和实际文档中的字段。

## 6. commit message 只有一行且信息量为零

典型问题：

- `update`、`fix`、`docs`、`misc`、`refactor`。
- 只有 type 和泛化摘要，如 `docs: update documentation`。
- 没有说明为什么、影响范围、验证方式。
- 后续看 `git log` 无法判断某次提交是否引入风险。

处理：采用 `references/commit-messages.md` 的中文正文规范。commit message 不是形式主义的 type；它是项目记忆和回滚线索。

## 7. 只在 push 前才考虑 AI 署名和作者身份

症状：已经提交多次，push 时才发现 Co-Authored-By、Generated with、作者身份不一致，只能重写历史或纠结是否推送。

处理：项目初始化时就写入 GIT_GOVERNANCE 和 AGENTS 顶部摘要；提交前检查，不要等到 push。

## 8. 主分支保护和分支生命周期缺失

症状：

- 直接向 main push，导致主分支红或未经审查变更进入主线。
- feature 分支合并后本地/远端长期残留。
- 多个长期分支同时改同一文件，合并时冲突严重。
- main 长期落后于长期 feature 分支，成为影子分支。

处理：BRANCHING/GIT_GOVERNANCE 明确：main 保护、PR/CI 门禁、短分支、合并后清理、文件 ownership、集成队列和定期 sync。

## 9. CI 触发重复或缺失

典型问题：

- push 和 PR 同时触发同一检查，浪费且状态混乱。
- `chore/*`、`fix/*` 分支推上去不跑 CI，误以为有检查。
- 只在 PR 触发，直接 push main 绕过检查。

处理：CI_CD 明确触发矩阵。常见做法：push 仅 `main` 和 `feat/**`；PR 覆盖所有目标 main 的短分支；main 受保护禁止直推。具体以项目实际情况调整。

## 10. `.gitignore` 和秘密边界事后补

症状：生成物、node_modules、构建产物、本地配置、token 或真实节点值已进入历史后才补 `.gitignore`。

处理：初始化时建立 `.gitignore`/GITIGNORE_POLICY；秘密材料扫描进入本地检查/CI；文档禁止记录真实凭据和敏感原始内容。

## 11. 角色/模型/能力被写成永久事实

症状：AGENTS 写“某角色可用”或“使用某模型”，但下一个会话运行时并不存在；磁盘文件存在也不代表可调用。

处理：这类信息是运行时状态，不应作为稳定事实写入 AGENTS。最多在 PROJECT_STATUS 记录快照，并标明时间。

## 12. 验证命令未核实或验证结果被写死

症状：

- 文档写 `npm start`，实际脚本已改。
- 文档写“测试通过”，但没有命令、时间、范围和环境限制。
- CI 成功被写回仓库，形成自指循环：为了记录成功又要提交，提交又触发 CI。

处理：DEVELOPMENT 记录命令来源；commit 前验证写 commit message，PR 级验证写 PR body；CI 结果以 CI 系统为准，不在仓库里登记“已成功”。

## 13. 阶段审核流于形式

症状：文件存在或 agent 自评通过就算批准；用户沉默或超时被视为批准；CR 创建后被当成已批准。

处理：明确“只有用户明确批准才算批准”；批准对象、范围、日期写 DECISIONS；CR 有 proposed/approved/rejected 状态。

## 14. 通用模板机械套用

症状：小工具项目被塞入完整 UI 三阶段流程；或无 UI 项目没有说明为什么 WIREFRAMES 不适用；或大项目却只有三行 AGENTS，缺状态/决策/Git 治理。

处理：按项目类型和规模显式裁剪。裁剪表必须写“不适用 + 理由 + 何时重新启用”。

## 15. 文档地图缺失

症状：新增一个 Markdown 文件后没有任何入口知道它存在；agent 不知道修改某内容后应更新哪里。

处理：AGENTS 中维护简洁文档地图；多文档项目用脚本检查所有 `.md` 是否登记。

## 16. 文档过长但操作不可执行

症状：AGENTS 很长，包含大量原则性文字，却找不到启动命令、测试入口、提交规则或下一步读写位置。

处理：长文档拆分到 references/专门 docs；AGENTS 只保留入口和硬约束。每条规则都应能回答“执行时怎么做”。

## 17. 审计和实现混在一起

症状：用户只要审查，agent 顺手重构；或用户只要文档治理，agent 开始实现产品功能。

处理：先判定任务类型。审计只诊断；重构只治理入口和文档；实现是另一个授权范围。

## 18. 悬空 main PR 击穿 feature 分支基线

症状：

- 一个目标是 `main` 的 PR 尚未合并，feature 分支仍继续开发。
- 该 PR 合并后改变需求、治理规则、CI 或共享文件，feature 分支已经在旧基线上写了大量内容。
- agent 试图靠“判断 PR 是否重要/是否治理性”决定是否暂停，结果分类遗漏。

处理：对 `feat/**` 建立 open-main-PR gate。任何其他 base 为 `main` 的 open PR 都默认阻塞 feature 新工作；当前 feature 自己的 integration PR 例外，base 不是 main 的 PR 忽略。再配合 `origin/main` ancestor freshness 检查。详细规则见 `branching-and-pr-gates.md`。

## 19. 许可证缺失或多处声明不一致

症状：

- 仓库准备公开或分发，但没有 `LICENSE`。
- README 写一种许可证，package metadata 写另一种，源码头又是第三种。
- `only` / `or-later` 等关键差异没有经过用户明确决策。

处理：公开、分发或第三方复用项目必须把许可证列为条件必备。许可证选择写入 DECISIONS，`LICENSE`、README、package metadata 保持一致；私有/不分发项目可显式标记不适用。

## 20. 审核材料只有产物，没有可理解性说明

症状：

- agent 给出低保真/高保真/后端 POC，但用户不理解每个元素、术语、边界情况和批准后果。
- 用户被要求批准，却无法判断接受或拒绝的实际差异。
- 审核变成“看图感觉可以”或依赖对 agent 的信任。

处理：人工审核材料必须支持非专业用户决策。复杂 UI 或技术 POC 应提供 walkthrough/REVIEW_GUIDE/场景示例，逐项解释配置什么、为什么这样设计、边界情况差异、接受/部分接受/拒绝后果，以及哪些是已验证事实、哪些是未验证声明。

## 21. 版本号、tag 与发布状态混在一起

症状：

- 项目接近发版才发现没有 `VERSION`、tag 规则或 release 流程。
- 文档写了一个版本号，二进制输出另一个，tag 又是第三个。
- `-dev` 或 prerelease 被误当作正式发布。
- 写了 VERSIONING 政策就误以为自动 release/CD 已配置。

处理：需要发布的项目建立 `VERSION`、VERSIONING 和 `check_version.py`。日常开发版本、release tag、构建注入版本和发布状态必须分清；自动发布/签名/SBOM/CD 需要单独批准，不能由版本文件隐含授权。


## 22. 模糊授权被解释为修改 AGENTS 约束的许可

症状：

- 用户说“修正”“按规范处理”“防止再发生”，agent 直接重写 AGENTS.md 里的既有约定。
- 控制面政策变更藏在 `chore:`/`docs:` 低信息量 commit 中。
- agent 修改的是约束自己行为的规则，用户只批准了方向，没批准具体文本。

处理：AGENTS.md 分区（CONSTRAINTS:BEGIN/END），约束区任何变更需要明确点名/批准提案/最小 diff 确认；部署 `check_agents_mutation.py` tripwire；约束区变更必须在 commit 摘要和 DECISIONS 中显式声明。

## 23. 审计面过宽等于没有审计

症状：

- 把十几个“控制面文件”都圈进人工审核，用户疲劳放弃，实际没人审。
- 或者反过来：因为审不过来，索性什么都不 gate。

处理：审核面收敛到最小高杠杆区域——`AGENTS*.md` 约束区。其他治理文档是 agent 工作区，走工程检查（CI、ownership、链接、测试），不走人工逐行审。唯一例外：mutation guard 脚本自身的修改视同约束区 mutation。

## 24. agent 默认值静默固化为用户政策

症状：

- agent 在初始化时把保守默认（如“每次单独询问”）写进 AGENTS.md，用户从未做过选择，后续每次都被高摩擦流程折磨。
- agent 自创的治理规则以既定政策姿态存在，无法区分“用户决定的”和“agent 擅自定的”。

处理：agent 提出的任何约束只能以提案姿态存在（写进 DECISIONS proposed 或上升提案），用户明确批准后才能落入约束区；DECISIONS 中 agent-initiated 决策须标注来源。

## 25. 隐式 git 身份与 HTTPS 远端静默 fallback

症状：

- agent `git init` 后直接 commit，默认继承全局 `user.name`/`user.email`，用户从未确认本仓库作者身份。
- 用户只说“使用 github-ai/某账号”，agent 没有追问具体 `user.name` 和 `user.email` 就写入历史。
- 配置 remote 时直接使用 `https://github.com/...`，或 SSH 未配置时静默 fallback 到 HTTP(S)。
- 为了让 HTTPS push 工作，把 token 拼进 remote URL，导致 `.git/config`、日志、截图或 shell 历史泄露凭据。
- 把“PR/API 可以用 token + HTTPS”误读成“Git push/pull 也应该用 HTTPS + token”。
- 把 CI checkout 的 token + HTTPS 当作天然例外，没有意识到 `actions/checkout` 也是 Git fetch。

处理：初始化仓库时在首次提交前明确询问具体 `user.name`/`user.email`；设置 remote 前检查 OpenSSH config 中的 `Host` alias，Git clone/fetch/pull/push 默认 SSH-first；没有可用 SSH 时暂停询问，HTTP(S) Git remote 只能是显式记录的例外。PR/API/release 等非 Git transport 操作在操作本身已获授权时可以继续使用 token + HTTPS，但 token 不得写入 remote URL。CI 使用 `actions/checkout` 时也必须显式记录 CI-only HTTP(S) 例外或改用 SSH/deploy key。细节见 `git-identity-and-remote-transport.md`。

## 26. 把外部实时状态写成仓库内静态文本

症状：

- `PROJECT_STATUS` 写“CI 当前已通过”“远端 main 当前为某 SHA”“分支保护已启用”。
- CI 跑完才知道结果，写回状态文件又多一个提交；状态文件永远落后至少一个版本。
- 一个提交试图记录该提交自身的 CI 结果——结构上不可能，于是永远 inaccurate。
- 为了“追平”状态，让 CI 自动 commit 状态文件回仓库，引入递归触发、`[skip ci]` 导致 required checks pending、额外写权限和审计噪音。

处理：分层归属。长期人工控制基线可以写当前值；CI 结果、远端 SHA、分支保护、open PR、runtime 安装状态等外部可变事实只写权威来源和查询方式，需要时现场查询（`git ls-remote`、CI 系统、平台 API）；过渡执行状态不写入 PROJECT_STATUS，执行意图和中断交接写 tracking issue；例行验证证据写 commit message/PR body/CI Checks。成熟项目（GitHub Checks、Kubernetes Testgrid、Chromium LUCI）都把实时状态留在产生它的系统里；README badge 只是动态入口，不是审计证据。参考检查：`scripts/check_project_status.py`（防止人工控制基线写入实时/过渡执行表述）、`scripts/check_external_status.py`（只读现场查询）。

## 27. 检查只在远端强制、本地无镜像：commit 不合规 push 后 CI 失败

真实案例：本仓库 CR-0005~0008 流水线中，两个 commit 缺规范要求的 `验证：` 行，本地验证"全部通过"，
push 后 CI 的 commit message 检查失败，只能 amend + force-push 修复——改写历史本身又需要额外授权，事故成本被放大。
同类事故在同治理体系项目中多次复发。

根因是**检查时机错配**：规范只在 CI（push 后）机器强制；本地验证覆盖"既有提交"而非"本次待 push 的 outgoing 提交"，
写 commit 的动作之前没有任何一环会失败。规范写在文档里不等于被执行。

正确做法：push 前运行镜像 CI 的本地门禁（`check_prepush.py`），把 outgoing range 的 commit 检查、
diff whitespace、secrets、mutation guard 等一并本地化；让"本地全绿 == CI 全绿"成为不变量。
hook 只是便利层，CI 仍是最终权威；本地门禁与 CI 步骤须防漂移。

## 28. merge 成功就当结束：merge commit 的 CI 只能事后运行，不核对就永远不知道红了

真实案例：本仓库 PR #1/#2 合并后，main 上两个 merge commit 的 CI 均为 failure——GitHub 自动生成的
`Merge pull request ...` message 全英文、超当时的 72 字符规则、无验证行，被仓库自己的 commit checker 判失败。
PR 头部 commit 的 CI 是真实通过的：失败在 merge 后才产生，因为 merge commit 在 merge 前不存在、无法预检。
合并执行者只核对了 PR 头部 checks，merge 后未现场核对 main CI，事故多天无人发现，直到用户指出。

教训有三层：(1) merge API 返回成功只代表 git 合并完成，与 CI 无关——无 branch protection 时 merge 无任何
质量门槛；(2) merge commit 这类"合并时刻才诞生的产物"的验证只能在 merge 后进行，merge 流程必须包含
post-merge 核对步骤；(3) 写在文档里的原则（外部状态现场核对）不等于被执行，关键流程要把核对步骤嵌进
操作清单本身。机器可修的层面：checker 默认结构性豁免 merge commit；branch protection 给 merge 加门槛。

## 29. 用嵌套 shell heredoc 生成含转义序列的代码：反斜杠被层层吃掉，内容静默损坏

真实案例：本仓库 CR-0011 实施中，agent 用 bash heredoc 喂 Python 脚本生成 checker 代码，
`\x1e` 变成裸字节 0x1e、`\n` 变成真换行，生成的 Python 源文件语法错误；
另一处 `\u4feee` 中文转义同样被损坏，不得不 git checkout 恢复重来。同一问题连续发生两次才改方法。

根因是**转义层叠乘**：agent 输出序列化 → 工具传输 → shell 解析 → Python 字符串字面量，
每层都可能消耗一层反斜杠。即使 heredoc 用 `<<'EOF'` 正确禁止了 shell 展开，
上游层已经把 `\\` 压成 `\`，Python 再把 `\x1e` 解释成字节——每层的行为各自"正确"，组合结果是损坏。
最危险的是部分损坏不产生语法错误时，静默进入生成物。

正确做法：

1. 写含反斜杠转义的内容（正则、控制字符、unicode escape）一律用专用文件写入工具（write/edit），
   它们单层保真，不经过 shell 转义层；
2. 必须用 shell 生成时，先用写入工具落地脚本文件再执行，脚本内用 raw string；
3. 设计生成代码时主动避开转义：`chr(30)`/`bytes([0x1e])` 替代 `\x` 转义；
4. 生成后先编译+查看实际字节（`cat -A`）再信任，尤其涉及 `\x1f`/`\x1e`/`\n` 这类不可见字符。

## 30. 在 issue/文档里手工镜像平台状态：必然滞后，中断即失真

真实案例：本仓库 CR-0011 实施中，跟踪 issue 用 checkbox 手工记录各 PR 进度。
执行者优先做实现吞吐，把 issue 更新当"批量收尾"——PR-A 合并很久后 checkbox 才勾，
B/C/D 已提交 CI 时 B/C 的 merge 和 issue 更新还没做。最终虽一致，但全程不准确：
若中途断网/关机重启，issue 里的进度就是错的。这发生在专门实施"执行状态归属平台"的项目里，尤为讽刺。

根因有两层：(1) **手工同步本身就是反模式**——PR 状态已经存在于 PR 对象里，
用 checkbox 镜像等于手工复制一份必然漂移的副本，与"文档记录外部实时状态"是同一类错误；
(2) 完成态定义不含记录时序——没有任何环节强制"先写记录再开下一件工作"。

正确做法：

1. 零同步设计优先：PR 正文用 GitHub 链接关键字（`Refs: #N`/`Closes #N`）关联 issue，
   平台自动渲染关联和状态，PR 状态的权威就是 PR 对象本身，不需要任何手工同步；
2. checkbox 只用于平台无法自动追踪的操作项，且必须当场勾——完成态 = 结果绿 + 记录当场写完；
3. 禁止批量补记；会话中断恢复时以平台现场查询为准重建状态，不信任手工镜像；
4. 评审问题时问一句"这个状态是平台自动追踪的，还是手工维护的？"——后者都是滞后候选。

## 31. 用 link + frozen worktree 模拟固定版本：copy/link 语义混淆，runtime 悄悄过期

真实案例：本仓库曾把“稳定 main worktree”误解为 detached/frozen runtime 快照，让 runtime link 指向旧提交；
与此同时 feature 分支在主工作区开发、远端 PR merge 后本地 `main` 没有立即 fast-forward。
结果是远端 main、本地 main、runtime link 三者指向三个不同版本，排查时无法说明 runtime 到底消费什么。

根因是混淆两种安装语义：`copy` 才是固定版本快照，升级/回退由用户手动管理；
`link` 是实时消费源目录当前状态。用 link 指向 frozen worktree 会制造出第三种模糊语义：
名义上是 link，实际上长期不更新；名义上是“稳定”，实际上只是过期。

正确做法：

1. 要固定版本就 `copy` 安装，手动管理版本和更新；不要用 link+frozen worktree 模拟 copy。
2. 若项目决定 runtime 跟随 main，link 必须指向唯一的主 `main` 工作树；
   该工作树保持 checkout `main`，merge 后立即 fetch/fast-forward 到 `origin/main`。
3. feature/fix/docs 分支在独立 worktree 或独立工作区开发，不把主 `main` 工作树切到 feature。
4. merge 后核对本地 `main` 已同步远端最新版本，再认为 closeout 完成；
   否则 runtime“跟随 main”只是口头成立，实际仍停在旧版本。

## 32. 规范写一套、checker 执行另一套：隐藏规则只在 CI 失败时暴露

真实案例：本仓库 commit 规范写“摘要不超过 72 字符”，checker 实际检查完整首行且按 Unicode 字符数计算；
scope 字符集、摘要最低长度、正文最低信息密度、`验证：` 行的精确机器格式已经强制执行，却没有写回权威文档。
历史中使用的 `merge(pr): ...` 也不属于普通 type 枚举，但 merge commit 豁免和严格模式的诊断性质没有说清。

根因是把规范当成自然语言建议，而把 checker 当成实现细节。实际上只要 checker 会拒绝提交， checker 的规则就是项目契约的一部分；
文档少写一条，用户和 agent 就只能在失败后反向学习。语义近似词（“摘要/首行”“字符/显示列”“机器生成/结构性豁免”）
在人工阅读时看似差不多，机器执行时却是不同规则。

正确做法：

1. 权威规范、reference、下游模板和 checker 同步演进；每次修改 checker 行为都反问“文档是否写明了这条拒绝规则”。
2. 对机器可检查项写清精确口径：检查对象是完整首行还是摘要、宽度按字符/字节/显示列、必填行如何识别、默认值能否配置。
3. 对无法机器证明的语义（例如 type 选择是否符合主导变化）明确标注“人工判断”，不要假装 checker 能保证。
4. merge commit 这类结构性例外要说清豁免依据和严格模式用途；展示约定（如 `merge(pr)`）不得悄悄混入普通 type 枚举。
5. 文档中的编号/状态/引用也要机器检查唯一性和存在性：TEST_PLAN 编号重复会失去索引价值；DECISIONS 正文偶然提到 D 编号不等于该决策已定义，只有 `### D-xxxx` heading 才能作为定义点。

## 33. 低价值格式门禁过度严苛：排版错误被放大成改写历史

真实案例：多个项目的 commit checker 要求 `验证：` 后首条内容必须同行。人和 agent 的自然写法是另起一行列验证命令；一旦 push 后 CI 才发现，改一个排版细节也只能 amend/rebase 并 force-with-lease。格式收益很小，治理成本却被 commit 不可变性放大。

根因是把“机器容易用 regex 判断”误当成“值得机器强制”。验证内容是否真实、具体本来就不能靠同行/换行证明；过度严苛的表面格式只会制造无效返工，并促使人们把精力花在排版对齐而不是验证质量上。

正确做法：

1. 低价值格式检查按“宁可少报、不可误报”设计；语义必填，排版宽容。
2. 机器规则必须与人/agent 的自然写法对齐：例如 `验证：` 作为 section 起点，允许同行或自由多行，而不是强迫首条内容同行。
3. 能前移就前移：`commit-msg` 在 commit 创建前拦截，pre-push 作为第二层，CI 只做最终权威；不要让 CI 成为第一次反馈。
4. checker 诊断必须给出合法示例和最小修复方式；只报“不符合规范”会把学习成本推回给用户。
5. 如果项目不在乎中间 commit，可选择 squash-merge 治理；但这是历史结构政策选择，不能作为所有项目的默认答案。


## 34. 只等 PR 才声明执行追踪：pre-PR 中断没有恢复锚点

真实风险：CR 或大型非 CR 工作刚批准就开始本地修改，但尚未 push/PR；此时会话中断，新接手者只能从聊天记录和本地痕迹猜测“做到哪一步、是否获批准、是否有人仍在执行”。等到 PR 才第一次声明 tracking issue 太晚。

正确做法：

1. CR proposal 进入正式批准流程前创建或选择 tracking issue：单 CR 默认 `[tracking] CR-xxxx:` issue；同源、同批复审且初始执行边界一致的多 CR 批组可共享 `[tracking] <slug>:` umbrella issue；非 CR 大型/跨会话/多阶段工作在开始实质修改前创建 `[tracking] <slug>:` issue。
2. 批准实施后开始实质修改前写 implementation start comment；暂停/交接写 handoff；恢复者只读核查后写 recovery。
3. T1 后实施 commit 使用组合 `Refs: CR-xxxx, #N`（非 CR 为 `Refs: #N`）；实施 PR 默认用 `Refs: #N`，只有简单单 PR 且不会早于 closeout 的窄例外才评估 `Closes #N`。
4. 不把这些启发式全做硬门禁：标题、comment 质量、handoff 是否充分不能机械证明；用 CR 稳定字段、PR 声明、report reconciliation 和 merge 前停止点分层发现缺失。

## 35. 文档越厚越安全：上下文成本被忽略

真实风险：把仓库概览、显而易见的技术栈、实时状态和完整手册都塞进根 AGENTS.md，看似“信息更多”，实际会稀释关键约束、增加每次任务上下文成本，并提高过期误导概率。ETH Zurich 关于 repository-level context files 的研究显示，上下文文件平均增加超过 20% 推理成本且未普遍提升成功率。

正确做法：根文件只写 agent 不知道、不可推断且需要稳定遵守的最小事实；细节进入专门文档并由文档地图链接。约 150 行可作为启发式预算，32KiB 这类加载预算只能说明主流实现存在截断/成本边界，不能当成所有项目的硬规则。

## 36. skill 源仓库用单数 `skill/` 或自定义容器名：标准消费路径全部失效

症状：

- skill 源仓库把技能目录放在单数 `skill/<name>/`、仓库根级（root-is-skill）或自定义容器下，而不是复数 `skills/<name>/`。
- 仓库作者认为"反正安装器会把内容复制到 runtime 的 skills/ 目录"，把仓库内布局当作无关紧要的内部细节。

后果：runtime 发现路径（`.devin/skills/` 等）、bare skills 仓库消费约定（如无 manifest 的 `devin plugins install owner/repo`）、跨 agent 安装器和 plugin 规范全部只扫描复数 `skills/` 容器；布局偏离的仓库无法被任何标准路径发现，生态互操作归零，只能依赖手工复制安装。本仓库（agents-md-authoring）自身曾犯此错误，2026-12-07 经 CR-0035 整改——这是 dogfooding 的真实复盘。

处理：

- 审计 skill 源仓库时检查分发侧每个 `SKILL.md` 的祖父目录是否为复数 `skills`；机械检查可用 `scripts/check_skill_repo_layout.py`。
- 整改用 `git mv` 更名并原子更新全部引用（hooks、CI、测试字面量、安装脚本默认路径）；link 模式安装指向旧路径的会立即失效，必须重装；注意"找不到脚本就跳过"的 hook 便利设计会造成门禁静默失效。
- 规范细节、root-is-skill 取舍和机器边界见 `references/required-files.md` 的"skill 源仓库布局"小节。

## 37. 外部验证成为决策的阻塞性前置：activation 被外部节奏劫持

真实案例：本仓库（agents-md-authoring）contract v2 activation 原设计以「consumer 验证证据」为硬前置，而 consumer 验证依赖外部仓库 ai-project-discovery 的工作节奏——其 consumer 实现虽基本完成但相对 main 零提交、两线混杂，activation 因此被劫持 9 天（2026-12-14 → 12-23）。期间协议本身无阻断缺陷证据，停滞纯由等待外部配合产生，且等待期间不产生任何新信息。2026-12-23 经用户裁决解绑（D-0043）：consumer validation 降级为平行验证轨道，activation 按可回滚的纯位置移动先行。

根因是把「外部项目的验证、反馈或配合」误当作本项目决策的合法阻塞门。外部节奏不可控，等待没有截止时间；而不决策造成的停滞代价通常高于错误决策——错误决策可以经外部 issue 报告和 fix 分支向前修正，停滞什么信息也不产生。

正确做法：

1. 涉及外部依赖的决策应直接评估对外部的影响，必要时以多分支对比实测为据；评估完成即当次决策，不把外部验证节奏当作无限期等待的理由。
2. 设计验证门时区分「本项目可自证的证据」与「依赖外部配合的证据」；后者只能作为平行验证轨道持续收集，不能作为阻塞性前置。
3. 保留可回滚性作为决策安全网：可回滚的决策（如纯位置移动的 activation）错了可以 fix-forward，真正昂贵的是不决策。
4. 外部成果到达后按普通外部反馈处理（issue → fix 分支 → 版本演进），不为它预留决策门；若事后证明当初的顺利假设不成立，同样向前修正而非逆转时序决策。
