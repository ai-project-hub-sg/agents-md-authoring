# Git 治理

本文件是作者身份、AI 署名、分支、push/merge 权限和远端操作边界的权威文档。`AGENTS.md` 顶部只保留必须立即看到的摘要。

## 作者身份政策

| 场景 | 允许身份 | 处理方式 |
|---|---|---|
| 本地普通提交 | 所选身份机制在本机的生效取值；repo-local git config 时以 git config 现场查询为准（本文不复制取值） | 提交前检查 author/committer；author 与生效身份一致 |
| GitHub PR merge commit | 平台集成点身份（如项目明确允许） | 是否纳入 roster/治理范围按项目决策并记录 |
| 其他身份 | 无默认允许 | 暂停并询问用户 |

发现名单外作者、与本机上次 push 作者基线不一致，或历史/待推送提交身份不符时，不得静默改写历史；先说明影响并等待用户决定。

### 身份机制、roster 与漂移确认

实例化 `AGENTS.md` 贡献者身份约定时，必须让用户从以下三个 legacy 兼容枚举中显式选择其一，并把所选值原样写入独立行（最终形态为 `约定：` 后紧跟且仅跟随所选枚举值，不得保留尖括号或备选分隔符）；不得把任一枚举作为模板默认值或由 agent 未问自选：

- `允许任意贡献者推送`
- `push 前必须统一作者`
- `每次单独询问`

实例化时至少显式确认：是否实际安装/启用机器强制层（不是仅有 config 文件）；项目是否 multi_contributor；roster 权威位置/格式与 mutation_policy；decision_log（漂移确认记录）位置；当前是否处于某机制的 legacy fallback / config mode（如适用）。未确认项不得由 agent 补默认值。

- 所选身份机制：`<repo-local git config/逐提交显式传入/其他批准机制>`；机制选举理由与变更记录写入 DECISIONS 或本节变更日志。repo-local git config 是一等默认；逐提交显式传入适用于运行环境禁止修改 git config 或用户明确拒绝持久化的情形，其他等价机制须记录机制内容、理由与批准证据。
- 允许身份名单（roster，如有）是项目级合法性认可，不构成设备绑定、作者认证或在本机使用的许可；单一权威位置：`<项目声明位置>`；格式：`<项目声明格式/机制接口>`；增删流程：`<mutation_policy>`。本文只登记政策与权威指针，不复制 roster 身份条目。
- 漂移确认事件只记录去身份化事实，记录位置与格式：`<项目声明位置>`；机制 config 的 decision_log 指针（如有）必须与此处人类治理记录保持一致。
- 若项目接入具体漂移执法机制，应按该机制的 consumer 接入文档声明 policy、roster 与 decision_log 指针；机器权威以该机制声明的 config/接口为准。若尚未接入机制 config，精确 `约定：<枚举值>` 行可能被 legacy fallback 机器解析。本模板不预置机器配置文件，也不把模板文本冒充机制 opt-in。
- 若 AGENTS 约束区要求本机创作提交等于当前 git config 身份，该要求属于项目行为红线，主要由 agent/流程层执行；除非另行部署机制，不得声称已被 hook 完整强制。

## 本地仓库初始化身份确认

如果仓库由 agent 应用户要求创建，首次提交前必须让用户显式指定本仓库的具体 `user.name` 和 `user.email`。“使用某账号/某 alias”不是完整答案；全局 git config 只能作为候选，不得静默继承。

在运行环境允许且用户同意持久化时，可以写入仓库本地 config：

```bash
git config user.name '<name>'
git config user.email '<email>'
```

如用户不希望写入本地 config，或运行环境禁止修改 git config，则必须在每次提交命令中显式传入 `git -c user.name=... -c user.email=...`。不得修改全局 git config；运行环境禁止修改任何 git config 时，以该更严格规则为准。

## AI 署名政策

合法枚举必须原样使用，供 hook/脚本解析：

- `允许保留署名推送`
- `push 前必须剥离署名`
- `每次单独询问`

当前约定：`<枚举值>`

如选择 `push 前必须剥离署名`，检出署名时不得 push；改写历史前必须确认远端是否已包含相关提交。

## 分支与合并

- 默认分支：`<main/实际默认分支>`
- 是否允许直接 push 默认分支：`<是/否；默认建议否>`
- 功能分支命名：`feat/<short-kebab>`；修复：`fix/<short-kebab>`；维护：`chore/<short-kebab>`。
- 合并方式：`<squash/merge commit/rebase；按项目实际>`
- 合并后是否删除本地/远端分支：`<策略>`
- 多分支并行时是否需要 ownership/integration queue：`<是/否；链接>`
- 多分支并行时必须明确 feature freshness 与 open-main-PR gate；细节应链接 `docs/BRANCHING.md`，不要复制到本文件。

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
| Git clone/fetch/pull/push | SSH | SSH key/agent | 优先使用 `git@<host-alias>:<owner>/<repo>.git` 或 `git@github.com:<owner>/<repo>.git` |
| HTTP(S) Git remote | 仅显式例外 | credential helper/平台凭据 | SSH 不可用时必须暂停询问并记录例外范围/原因；不得静默 fallback |
| GitHub Actions checkout fetch | 无默认允许 | 平台 token | 若使用 `actions/checkout` 的 token + HTTPS，必须逐仓库记录 CI-only 例外；或配置 deploy key/SSH |
| GitHub PR/API/release 等操作 | HTTPS API | token | 非 Git transport；如操作本身已获授权，可使用 token + HTTPS，并使用最小权限 token，不输出到日志 |

设置 remote 前必须检查 OpenSSH config（含 `Include`）里的 `Host` alias。存在用户确认的 alias 时优先使用；没有可用 SSH 配置时，先询问用户配置 SSH 或明确批准 HTTP(S) 例外。

禁止把 token、密码或敏感 userinfo 写入 remote URL，例如 `https://<token>@github.com/<owner>/<repo>.git`。检查 SSH config 时不得读取、复制或提交私钥内容；只记录 alias 名称、是否存在和高层用途，不记录本机密钥路径。

## 远端配置核对

远端配置不是仓库内容，必须在需要时单独核验：

| 项目 | 政策 | 当前状态/证据 | 更新时间 |
|---|---|---|---|
| Git transport / SSH alias | SSH-first；<首选 alias 或 github.com> | <未核验/证据> | <日期> |
| HTTP(S) Git remote 例外 | 无默认允许；例外需逐仓库记录 | <无/证据> | <日期> |
| 默认分支保护 | <政策> | <未核验/证据> | <日期> |
| required checks | <政策> | <未核验/证据> | <日期> |
| secrets/deploy keys | <政策> | <未核验/证据> | <日期> |

## 变更日志

| 日期 | 变化 | 原因/证据 |
|---|---|---|
| <YYYY-MM-DD> | 初始记录 | <来源> |
