# Git 治理

本文件是作者身份、AI 署名、push/merge 权限、远端传输和远端操作边界的权威文档。执行层面的 GitHub 操作顺序、通道选择和凭据使用见 [GITHUB_OPERATIONS](GITHUB_OPERATIONS.md)；本文仍是政策权威。

## 作者身份政策

| 场景 | 允许身份 | 处理方式 |
|---|---|---|
| 本地普通提交 | repo-local git config 生效取值（机制 2026-12-08 用户确认；取值不复制于本文，以 `git config` 现场查询为准） | 提交前检查 author 与生效身份一致 |
| GitHub PR merge commit | 不适用（平台集成点，非贡献者创作） | 不适用作者身份政策；见下方说明 |
| 其他身份 | 无默认允许 | 暂停并询问用户 |

说明：用户指定使用 “github-ai” 身份。结合既有项目，本仓库将其解释为：GitHub 侧账号/组织 `ai-project-hub-sg`，SSH host 别名 `git@github-ai`，本地提交作者身份以 repo-local git config 生效取值为准（取值权威为 git config 本身，本文不复制）。

平台 merge commit 不适用作者身份政策（D-0021）：点击 merge 按钮是 GitHub 服务端创建集成 commit，不经过任何本地 push 通道，其 author 仅是"谁点击了按钮"的记录，不构成贡献者创作行为。控制"谁能 merge"的正确旋钮是 repo write 权限与 branch protection，而非 commit author 字符串；任何 write 账号在禁止 direct push 的保护下天然处于"可 merge、不可 push"状态。因此作者身份政策只约束本地创作提交；平台 merge commit 的身份字段不需要豁免名单，也不做 CI 强制扫描。

本仓库身份机制：repo-local config（仓库级 `.git/config` 写入 `user.name`/`user.email`），2026-12-08 用户明确指示并确认生效。身份取值唯一权威是 git config 本身；本文不复制取值，当前值用 `git config user.name`/`git config user.email` 现场查询，历史取值见 git 历史本身。不得修改全局 git config。

`git -c user.name=... -c user.email=...` 逐提交显式传入仅作为 repo-local 尚未写入环境的过渡操作，不是本仓库默认形态。「不修改 git config」是 agent 运行环境通用约束（防止未经批准擅改机器状态），不是本仓库治理依据；本仓库写入 repo-local config 已经用户明确授权，与该约束不冲突。

push 前作者身份核对执行两重期望（对应约束区行为红线）：outgoing 提交作者逐 commit 与本机当前 repo-local git config 生效取值比对；与本机推送历史身份比对（上次 push 引入作者为人工近似基准）；roster 合法集合对照（数据位置经 `docs/authority-registry.json` 解析），名单成员资格不单独构成放行理由；任一不一致即暂停并询问。机制自动化缺位期间本流程由 agent 行为层人工执行，无机器兜底（如实边界见 D-0047）。

## 身份名单（roster）

roster 是项目级合法性认可：列入其中的身份字符串是本仓库认可的合法作者身份。**roster 不构成设备上下文的使用许可**——同一开发者在多台设备上的身份均合法时，某台设备出现另一台设备的身份仍属漂移。设备与身份的绑定关系不落入任何持久 artifact，由每台设备的 repo-local git config 现场表达。

- 数据权威：roster 身份条目实体只有一个权威位置，其路径登记于 `docs/authority-registry.json` 的 `identity-roster` 条（机器验证存在性）；本文不复制身份取值，也不复制文件路径。
- mutation policy：roster 增删须用户当次明确批准并记录于 [DECISIONS](DECISIONS.md)；agent 不得自行增删。
- 格式：`identity-roster-jsonl-v1`（author-drift-guard 冻结闭集接口），选用理由为 conforming implementation 原生消费同一文件、mapping 切换零格式迁移（D-0046/D-0047）。
- 本仓库 `multi_contributor` 谓词值为 true：运营者平台侧 authoring（GitHub 平台 merge commit 作者串）按 profile `git-identity-governance` §5 判定细则第 3 条计入，roster 治理义务适用；判定证据见 D-0046。

## 漂移确认记录事先声明

漂移确认事件（如发生）的去身份化记录位置：[DECISIONS](DECISIONS.md) 人工批准记录表/决策条目——只记计数、处置与理由，不写身份细节（防回泄原则同样适用于历史登记）。机制自动化缺位期间，确认以对话形式人工执行，记录义务不变；机器层事件语义以 author-drift-guard confirmation-event 接口为准，本仓库当前以人工记录承载，不冒充该接口的机器实现。

## 本地仓库初始化身份确认

如果 agent 应用户要求创建本地 git 仓库，首次提交前必须让用户显式指定具体 `user.name` 和 `user.email`。“使用 github-ai”这类 alias 不是完整答案，必须落实为具体名称和邮箱。全局 git config 只能作为候选，不得静默继承。

本仓库的用户确认身份以 repo-local git config 生效取值为准（2026-12-08 用户确认机制与配置身份）。任何其他身份或改写历史都必须先询问用户。

## AI 署名政策

合法枚举必须原样使用，供 hook/脚本解析：

- `允许保留署名推送`
- `push 前必须剥离署名`
- `每次单独询问`
- `本项目不添加 AI 署名`

当前约定：`本项目不添加 AI 署名`

未获用户当次明确同意，不在 commit message 中加入 `Co-Authored-By`、`Generated with`、AI 工具链接、bot 邮箱或表情署名。

## 分支与合并

- 默认分支：`main`。
- 当前状态：`origin` 已配置为 SSH remote；首次 push 已于 2026-11-29 完成。后续 push 仍需当次明确授权。
- push、PR、merge 或 release 均需当次明确授权；2026-11-29 首次 push 已按当次授权执行。
- 分支合并政策：禁止直接 push `main`；短期分支 `feat/<short-kebab>`、`fix/<short-kebab>`、`chore/<short-kebab>`；独立 PR 使用 merge commit 合并以保留分步提交历史；合并后清理本地/远端分支。

## merge 后清场（post-merge closeout）

merge API 返回成功不等于工作完成。每次 merge 后必须当场完成以下核对，执行记录唯一形式是**当次 merged PR 的一条 `post-merge closeout：` comment**（模板见 `.github/PULL_REQUEST_TEMPLATE.md`）；不要求、也不应 merge 后编辑 PR body 补勾 checkbox，不写回本文件：

1. 核对 main 最新 CI 是否通过；失败立即按 incident 处理，不当作完成。
2. 立即 fetch 并将本地 `main` fast-forward 到 `origin/main`；本地 `main` 不得与远端 main 长期分离。若主 `main` 工作树是 runtime link 来源，这一步同时使 runtime 消费最新 main；无法 fast-forward 时必须停止并报告，不得静默忽略。
3. 处理 head branch：删除需用户明确授权（本仓库不启用 auto-delete，D-0015）；保留须写明原因。
4. 处理对应 tracking issue：自动关闭后核对剩余手工事项；手工关闭必须写 closeout comment，说明结局类别、原因和后续 artifact；无 issue 时说明豁免或小改动理由及批准证据位置。
5. 不为了“修正当前状态”追加 PROJECT_STATUS 状态提交；执行状态以 git、GitHub PR/Checks 和 tracking issue 现场查询为准。只有长期人工控制基线、未决问题、事故记录或外部事实索引本身变化时，才按变更控制更新 PROJECT_STATUS；任何外部实时状态（CI/分支/issue 状态）不写回仓库文档冒充当前值。

**完成态定义与时序硬规则**：一次 merge 的"完成"= main CI 绿 + 清场记录**当场**写完。在开始下一件实现工作（新分支/新代码）之前必须完成当次清场记录；**禁止批量补记**——批量补记必然滞后，会话中断重启后状态即失真（2026-12-03 CR-0011 实施实测教训：PR 合并很久后 issue 才更新）。

**零同步设计优先**：凡平台能自动追踪的，禁止手工镜像——

- PR 必须在正文按 [COLLABORATION](COLLABORATION.md) 的执行追踪规则使用 GitHub 链接关键字（实施 PR 默认 `Refs: #N`；只有不会早于 closeout 的窄例外才评估 `Closes #N`），GitHub 会自动在 issue 页面渲染关联 PR 及其状态，**PR 状态的权威是 PR 对象本身**；
- 禁止在 issue 里用 checkbox 手工镜像 PR 进度——手工同步必然滞后，这正是"文档记录外部状态"反模式在 issue 内的翻版；
- checkbox 只用于平台无法自动追踪且确需当场勾选的操作项；post-merge 清场不再使用 PR body checkbox，统一写 closeout comment；
- 会话中断恢复时，以平台现场查询为准重建状态，不信任任何手工镜像。

归属约定：本节是**稳定规则**的唯一权威来源；`docs/DEVELOPMENT.md` 只放命令/操作细节并链接回本节；单次执行状态在当次 PR/issue；CI、分支存在性等外部事实权威在 GitHub 平台本身。

## push / merge / 发布授权边界

以下操作不随“完成任务”自动授权，必须按当次明确授权执行：

- `git push`
- 创建或合并 PR
- 改写历史、强推
- 删除分支
- 创建 release/tag
- 修改远端仓库设置、分支保护、secrets

## 远端传输与凭据边界

| 操作类型 | 默认方式 | 凭据边界 | 说明 |
|---|---|---|---|
| Git clone/fetch/pull/push | SSH | SSH key/agent | 优先使用 `git@github-ai:ai-project-hub-sg/agents-md-authoring.git`；如改用其他 alias 或标准 `github.com`，需先核验并记录 |
| HTTP(S) Git remote | 无默认允许 | credential helper/平台凭据 | SSH 不可用时必须暂停询问；只有用户明确批准后才能作为本仓库例外，并记录范围/原因 |
| GitHub Actions checkout fetch | CI-only HTTP(S) 例外 | GitHub 平台 token | D-0008 已批准；仅限 GitHub-hosted runner 内只读 checkout，不改变本地/agent SSH-first，不授权 HTTP(S) push/pull |
| GitHub PR/API/release 等操作 | HTTPS API | token | 非 Git transport；如操作本身已获授权，可使用 token + HTTPS，并使用最小权限 token，不输出到日志 |

设置 remote 前必须检查 OpenSSH config（含 `Include`）里的 `Host` alias。2026-11-29 本地只读核验结果：`Host github-ai` 的 `HostName` 为 `github.com`；`ssh -T git@github-ai` 返回 GitHub 已认证为 `ai-project-hub-sg`（GitHub 无 shell，退出码 1 属预期）。未复制或记录任何 `IdentityFile` 路径，未读取私钥内容。

禁止把 token、密码或敏感 userinfo 写入 remote URL，例如 `https://<token>@github.com/...`。如果未来用户使用 HTTP(S) 例外，凭据应由 credential helper、平台 CLI 或环境变量提供。

## 远端配置核对

远端平台状态是外部可变事实：本表只记录**带时间的核验历史**和政策要求，不代表当前实时状态。需要当前值时必须现场查询（`git ls-remote`、平台 API/页面，或 `check_external_status.py`）。

| 项目 | 政策 | 历史核验记录（非实时状态） | 核验时间 |
|---|---|---|---|
| 远端仓库 | `git@github-ai:ai-project-hub-sg/agents-md-authoring.git` | 用户已创建 GitHub 仓库；本地 `origin` 已配置为该 SSH URL；首次 push 完成时远端 `main` 为 `074c5b4afc189a3fe5b11f3259c09d46b995e68b`（当次历史观察） | 2026-11-29 |
| HTTP(S) Git remote 例外 | 无默认允许；例外需用户明确批准并记录 | 核验时本地/项目无 HTTP(S) Git remote；D-0008 批准 GitHub-hosted CI checkout 只读 fetch 例外 | 2026-11-29 |
| 默认分支保护 | 未来建议禁止直接 push main，要求 PR 与检查 | 截至核验时尚未配置/未核验 | 2026-11-27 |
| required checks | 未来至少包含脚本编译、链接、secrets、commit 检查 | 截至核验时尚未配置/未核验 | 2026-11-27 |

## 变更日志

| 日期 | 变化 | 原因/证据 |
|---|---|---|
| 2026-11-27 | 初始记录 | 用户要求使用 github-ai 身份；未授权 push |
| 2026-11-28 | 增加显式身份确认与 SSH-first 远端传输政策 | 用户要求创建仓库必须显式指定 username/email，远端优先 SSH 并检查 SSH alias；PR/API 如获授权可用 token + HTTPS（D-0006/CR-0003） |
| 2026-11-29 | 配置 SSH origin 并完成首次 push | 用户确认远端已创建，要求查询 alias、使用 SSH 连接并允许 push 验证 CI；仅当次授权 |
| 2026-11-29 | 批准 GitHub-hosted CI checkout HTTP(S) 例外 | 用户选择“批准 CI-only 例外”；仅限 runner 内只读 fetch（D-0008/CR-0004） |
| 2026-12-03 | 删除三个已合并滞留远端分支；明确不启用 auto-delete head branches，删除分支一律需当次明确授权 | 用户逐项授权（D-0015）；删除前逐一核验已 merged 进 main |
| 2026-12-03 | 新增 merge 后清场一节：规则在本文件、执行记录在当次 PR、外部事实在平台 | CR-0011/D-0015 实施 |
| 2026-12-03 | 历史观察：main 已配置 branch protection（required check `checks`、strict、enforce_admins），PR #6 merge 被 behind 状态拒绝证实其生效 | API 现场核验；外部可变事实，不代表当前值 |
| 2026-12-03 | 修正 PR 合并方式为 merge commit；GitHub PR merge commit 作者身份改记为政策未决而非“未来如发生” | CR-0014/D-0018 文档审计；身份政策仍需用户另行决策（Q-0016） |
| 2026-12-04 | AI 署名约定纠正：首版记录“每次单独询问”与用户真实决策不符，更正为“本项目不添加 AI 署名” | 用户确认“ai署名纠正确定修改。本项目不添加AI署名” |
| 2026-12-04 | GitHub PR merge commit 身份政策确立：不适用例外（平台集成点非贡献者创作） | D-0021；用户审阅 CR-0016 分析后指示“cr-0016按推荐执行” |
| 2026-12-07 | 删除已合并的 `fix/prepush-unicode-output` worktree/本地/远端分支；merge 后清场改为 tracking issue closeout 与事实源核对，不再追加 PROJECT_STATUS 滞后状态提交 | 用户当次明确授权删除；CR-0020/D-0025 批准活状态模型与 execution tracking 协议 |
| 2026-12-08 | 身份机制事实修正：repo-local config 已经用户确认生效，删除「当前不写入仓库本地 config」过期文本与取值硬编码字面值；确立取值零硬编码原则（取值权威=git config，文档不复制）；`-c` 逐提交传入降为过渡操作 | CR-0037 实施；用户 2026-12-08 指示设置 repo-local config 并批准 CR-0037 |
| 2026-12-24 | 新增「身份名单（roster）」与「漂移确认记录事先声明」两节：roster 语义（项目级合法性认可≠设备使用许可）、mutation policy、multi_contributor 判定与 drift 事件去身份化记录位置；作者身份政策节新增 push 前两重期望核对流程段 | CR-0039 阶段 1 实施；用户 2026-12-23 逐项裁决、2026-12-24 授权实施（D-0046/D-0047） |
