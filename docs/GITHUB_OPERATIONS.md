# GitHub 操作规范

本文件是本仓库执行 GitHub 操作的操作 runbook：实际操作时使用哪个项目身份、通道、凭据，按什么顺序执行，以及何时必须停止并询问。

权威边界：

- [GIT_GOVERNANCE](GIT_GOVERNANCE.md)：作者身份、AI 署名、push/merge 授权、SSH-first/HTTP 例外、merge 后清场的政策权威。
- [COLLABORATION](COLLABORATION.md)：issue 正文质量、跨项目协作、自我 issue/PR 身份模型的权威。
- [CI_CD](CI_CD.md)：CI 触发、检查含义、外部状态权威原则的权威。
- 本文件：GitHub 操作顺序、通道选择、项目凭据使用边界和失败停止点的操作权威。

本文不复制替代上述政策；若内容冲突，以上政策文件优先，并应先修正本文或按变更控制调整政策。

## 项目默认身份绑定

本项目只绑定以下默认身份：

| 项 | 本项目值 | 用途 |
|---|---|---|
| GitHub actor/account | `ai-project-hub-sg` | issue、PR、merge、Checks/API 操作主体 |
| SSH alias | `github-ai` | Git clone/fetch/pull/push 的 SSH 通道 |
| Windows credential | `github-ai` | GitHub HTTPS API token 的本机凭据名称 |
| 本地 commit author | 以 repo-local git config 生效取值为准（本文不复制取值，`git config user.name`/`user.email` 现场查询） | 本地创作提交身份 |
| 远端仓库 | `git@github-ai:ai-project-hub-sg/agents-md-authoring.git` | 本项目 Git remote |

项目不枚举、不管理设备上的其他 GitHub 账号或身份。其他身份与本项目无关；若确需其他账号协助，必须由用户当次显式指定账号、凭据和通道。agent 不得自行发现、推断、扫描或复用其他身份。

浏览器登录态不是项目身份权威。若使用浏览器，必须先确认当前会话属于 `ai-project-hub-sg`；页面可访问不等于 API 权限正确，也不等于操作已获得授权。

## 通道矩阵

| 操作 | 通道 | 凭据/身份 | 授权与边界 |
|---|---|---|---|
| Git clone/fetch/pull/push | SSH | `git@github-ai` | 遵循 SSH-first；push 必须当次明确授权；HTTP(S) Git remote 无默认允许 |
| issue 创建/评论/关闭 | GitHub HTTPS API | Windows credential `github-ai` 中的 token | 按任务授权与 [COLLABORATION](COLLABORATION.md) 执行 |
| PR 创建、查询、评论 | GitHub HTTPS API | 同上 | 创建 PR 必须当次明确授权 |
| PR merge | GitHub HTTPS API | 同上 | merge 必须当次明确授权；使用 merge commit，不用 squash/rebase 替代既定政策 |
| Checks/Actions 查询 | GitHub HTTPS API 或页面 | API 优先使用同一 token | 只读查询也必须使用正确项目身份；匿名 403/浏览器状态不能冒充实时证据 |
| release/tag、仓库设置、branch protection、secrets | GitHub API 或页面 | 视当次授权 | 默认禁止；必须当次明确授权并单独记录 |
| `gh` CLI | 不使用 | 不适用 | 本项目不用 `gh` 执行 GitHub 操作 |

## 凭据使用规则

1. GitHub API token 只从 Windows Credential Manager 的 generic credential `github-ai` 读取；推荐使用 Windows Credential Manager API（如 `CredReadW`）在进程内存中读取。
2. token 是秘密：不得打印、复制到对话、写入文件、写入 remote URL、写入环境变量持久配置、提交到仓库或出现在命令行参数/日志中。
3. 使用 token 前或首次 API 操作时，应通过 `/user` 或等价响应确认 API 身份是 `ai-project-hub-sg`；不匹配即停止。
4. token 只能用于用户当次授权的 GitHub 操作；不能因为它存在就推定 push、PR、merge、release/tag、设置修改或分支删除已获授权。
5. credential 缺失、不可读、认证失败、权限不足或 API 返回身份不符时，停止并询问用户；不得 fallback 到其他账号、浏览器状态、`gh` 或 HTTP(S) Git remote。
6. 不使用 `gh`。即使机器安装了 `gh`，其默认账号上下文也不作为本项目身份依据。
7. `report_project_status.py --check-github` 是只读诊断辅助，不按上一条隐式读取 Windows Credential Manager；如需 API 查询，调用方必须当次把 token 以 `GITHUB_TOKEN`/`GH_TOKEN` 环境变量瞬时注入。脚本不得打印、落盘或持久化 token；无 token/API 不可用时只报告 unavailable。

## 标准操作流程

### fetch/pull 与本地 main 同步

1. 先检查当前 worktree、分支和未提交改动，避免覆盖本地工作。
2. 使用 SSH remote fetch：`git fetch origin`。
3. 本地 `main` 同步优先使用 `git merge --ff-only origin/main`；无法 fast-forward 时停止并报告，不得静默 merge/rebase 或改写历史。
4. feature worktree 不因 fetch 自动变基；是否需要 rebase/merge 更新基线按任务和授权另行判断。

### push

1. push 必须有当次明确授权。
2. push 前运行 `python skills/agents-md-authoring/scripts/check_prepush.py --repo .`，任一失败不得 push。
3. 按 [GIT_GOVERNANCE](GIT_GOVERNANCE.md) 核对作者身份和 AI 署名政策；本项目不添加 AI 署名。作者身份以 repo-local git config 生效取值为准（本文不复制取值）；push 前两重期望核对流程见 GIT_GOVERNANCE 作者身份政策节。
4. 使用 SSH remote push，例如 `git push -u origin <branch>`；SSH 不可用时停止询问，不静默改 HTTP(S)。
5. push 后如需创建 PR，继续进行 PR 流程；push 本身不隐含 PR/merge 授权。

### issue

1. issue 正文要求以 [COLLABORATION](COLLABORATION.md) 为准：自包含、脱敏、不看原始会话也能理解；execution tracking 的时点、字段、comment 和 closeout 协议权威也在该文件。
2. CR proposal 进入正式批准流程前必须创建或选择 tracking issue：单 CR 默认创建 `[tracking] CR-xxxx:` issue；符合条件的多 CR 批组可按 [COLLABORATION](COLLABORATION.md) 共享 `[tracking] <slug>:` umbrella issue；符合条件的非 CR 大型/跨会话/多阶段工作在开始实质修改前创建 `[tracking] <slug>:` issue。创建/评论/关闭仍是远端写操作，必须已被当次任务或获批 CR 明确覆盖；授权不足或 API 不可用时停在 proposal/实施前并报告 blocked，不绕过授权。
3. 不写 token、私密路径、真实凭据或未脱敏的内部细节。
4. 使用 GitHub HTTPS API 创建/评论/关闭 issue；不要在 issue 里手工镜像 PR 进度 checkbox，平台能自动追踪的关联交给平台。
5. 需要关联 PR 时，关联 PR 在正文使用 `Refs: #N`；issue 更换时在旧/新 issue 中写明迁移关系，后续引用新 issue。

### PR 创建

1. 创建 PR 必须有当次明确授权；分支应先 push 且本地 pre-push 门禁通过。
2. 使用 GitHub HTTPS API，不用 `gh`：
   - 创建：`POST /repos/{owner}/{repo}/pulls`
   - 查询：`GET /repos/{owner}/{repo}/pulls/{number}`
3. 标题使用具体、可扫描的中文摘要；正文遵循 `.github/PULL_REQUEST_TEMPLATE.md`。
4. 正文必须说明内容、验证、执行追踪和 merge 后清场责任；创建时必须有 `## 执行追踪` section，显式写 `Tracking issue: #N`，或说明用户豁免/小改动不建 issue 的理由和批准证据。实施 PR 默认使用 `Refs: #N`；`Closes` 只允许 COLLABORATION 明示的窄例外。
5. 创建后记录 PR number/url 供本轮操作使用；不要把 PR 状态写回仓库文档冒充实时状态。

### merge 前检查

1. 查询 PR mergeable 状态和 head SHA：`GET /repos/{owner}/{repo}/pulls/{number}`。
2. 查询 head SHA 的 Checks：`GET /repos/{owner}/{repo}/commits/{sha}/check-runs`；必要时再查 Actions runs。
3. 只有 required check/quality check 成功且 PR 可合并时才进入 merge；pending 时等待，failure 时修根因，behind/dirty 时停止并报告。
4. merge 前必须核对 execution tracking：查看本次 PR 的 `check_pr_tracking` 结果，确认无 hard fail，并逐条处理 needs-review/unavailable；同时核对是否有 high-confidence missing-tracking、显式引用不存在 issue 或 recovery-required 状态矛盾。对显式引用 CR 的实施 PR，若 API/token/network 持续 unavailable，不得只看其他 CI 绿就 merge，必须停止并报告。
5. “本地验证通过”不能替代“CI 通过”；两者证据来源不同。

### merge

1. merge 必须有当次明确授权。
2. 使用 GitHub HTTPS API：`PUT /repos/{owner}/{repo}/pulls/{number}/merge`。
3. 使用 `merge_method: merge`，保留分步提交历史；不要使用 squash/rebase 改变既定历史结构。
4. merge commit title 使用中文、可扫描的 `merge(pr): ...` 形式；merge body 必须写明为什么、包含什么、验证证据、后续阶段和 tracking 引用，不得只写 `Refs` 或接受无信息量默认文本。
5. merge API 返回成功不等于完成，必须立即执行 merge 后清场。

### merge 后清场

merge 后立即按 [GIT_GOVERNANCE](GIT_GOVERNANCE.md) 的 post-merge closeout 执行，并在当次 PR 写一条首行为 `post-merge closeout：` 的 comment 作为唯一执行记录；不要编辑 PR body 补勾。comment 至少覆盖：

1. 查询 main 最新 CI；失败立即按 incident 处理。
2. fetch 并将本地 `main` fast-forward 到 `origin/main`。
3. 处理 head branch：删除必须另行获得用户明确授权；未获授权则保留并写明原因。
4. 处理 tracking issue：最终 merge 且 post-merge CI 绿、确认无计划外修复后，先写 closeout comment，再手工 close issue；closeout 说明结局类别、原因和后续 artifact。每个阶段 PR 创建/merge/post-merge CI 也要写阶段 comment。无 issue 时说明用户豁免或小改动理由及批准证据位置。
5. 不为了“修正当前状态”追加 PROJECT_STATUS 状态提交；执行状态以 git、GitHub PR/Checks 和 tracking issue 现场查询为准。只有长期人工控制基线、未决问题、事故记录或外部事实索引本身变化时，才按变更控制更新 PROJECT_STATUS。

## 必须停止并询问的情况

出现以下任一情况时不得继续自行操作：

- 用户授权范围不清，或操作会超出当次授权。
- `github-ai` credential 缺失、不可读、认证失败、权限不足，或 API 身份不是 `ai-project-hub-sg`。
- 需要使用非本项目默认账号，但用户没有显式指定该账号、凭据和通道。
- SSH 不可用并准备 fallback 到 HTTP(S) Git remote。
- PR behind/dirty、required check 失败或 merge 状态不可解释。
- 需要删除分支、改写历史、强推、release/tag、修改仓库设置/branch protection/secrets。
- 任何人要求输出、复制、持久化或提交 token/私钥/凭据内容。

## 禁止事项

- 不使用 `gh`。
- 不把 token 写入 `https://<token>@github.com/...` 或任何 remote URL。
- 不把浏览器登录态、credential helper 默认结果或全局 git 身份当作项目身份权威。
- 不扫描或枚举设备上的其他 GitHub 账号/凭据。
- 不用 API 可用性代替用户对具体操作的授权。
