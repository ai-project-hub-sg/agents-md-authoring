# 本地 Git 身份与远端传输规则

本参考用于项目初始化、重构或补齐 Git 治理时，约束两个高风险时刻：**创建本地仓库后的首次提交身份**，以及**配置远端后的 Git 传输方式**。持续身份机制选举、roster/baseline、漂移扫描与检查门的高标准语义属于 `git-identity-governance` Profile（`references/profiles/git-identity-governance.md` + `profiles/git-identity-governance/profile.json`），仅在项目 opt-in 后成为义务；本文不复制 Profile 细则。

## 1. 规则摘要

1. agent 创建本地 git 仓库时，必须在首次提交前让用户显式指定本仓库使用的具体 `user.name` 和 `user.email`。
2. 不得静默继承全局/系统 git 身份；全局值最多只能作为候选，仍需用户当次确认。
3. 首次提交身份可以写入仓库本地 config，或在每次提交命令中显式传入；不得修改全局 git config。若运行环境禁止修改 git config，必须采用逐提交显式传入。持续身份机制选举与漂移执法不属本文 core 规则，项目 opt-in Profile 后以 Profile 为权威。
4. Git `clone/fetch/pull/push` 默认优先使用 SSH；设置远端前先检查 OpenSSH config 中已有 `Host` alias。
5. 找不到可用 SSH 配置时，不得静默 fallback 到 HTTP(S) Git remote；必须暂停询问用户配置 SSH，或明确批准该仓库的 HTTP(S) 例外。
6. GitHub PR、API、release 等非 Git transport 操作在操作本身已获授权时可以使用 token + HTTPS；这不违反 SSH-first 规则，也不构成操作授权。
7. HTTP(S) remote URL 不得嵌入 token、密码或敏感 userinfo；token 不得写入仓库、remote URL、日志或文档。
8. 检查 SSH config 时不得读取、复制或提交私钥内容；只记录 alias 是否存在、名称和高层用途，不记录本机密钥路径等隐私细节。

## 2. 创建本地仓库时的身份确认

触发场景：

- 用户要求 agent `git init` 创建新仓库。
- 用户要求 agent 在尚无 Git 治理约定的仓库中做首次提交。
- 审计发现历史提交身份不明或作者身份漂移。

首次提交前必须询问并等待用户给出两个具体值：

```text
user.name = <用户显式指定的名称>
user.email = <用户显式指定的邮箱>
```

“使用 GitHub 账号 X”“用 github-ai”“按以前一样”只是别名或线索，不是完整答案。agent 可以据此提出候选，但必须让用户确认最终的 `user.name` 和 `user.email`。

在运行环境允许且用户同意持久化时，可以写入仓库本地 config：

```bash
git config user.name '<name>'
git config user.email '<email>'
```

如果用户不希望持久写入本地 config，或运行环境禁止修改 git config，则必须在每次提交时显式传入：

```bash
git -c user.name='<name>' -c user.email='<email>' commit ...
```

边界：

- 不得修改 `git config --global`；运行环境禁止修改任何 git config 时，以该更严格规则为准。
- 不得因为全局配置“看起来正确”就跳过询问。
- 机制选择结果写入 `docs/GIT_GOVERNANCE.md`；初始化决策需要写入 `docs/DECISIONS.md`；身份取值不复制进文档。
- 对既有仓库，先用 `git log --format='%an <%ae>' | sort -u` 审计历史身份；发现来源不明或前后不一致的身份，暂停并询问，不得静默改写历史。

### 2.1 core/Profile 分层边界

本节的 repo-local config 与逐提交显式传入是首次提交的实施方式，不是持续身份机制选举的完整语义。持续机制选举、roster 权威、新引入扫描、结构矛盾硬报错与漂移人为确认门以 `git-identity-governance` Profile 为权威，且仅在项目 opt-in 后成为义务。未 opt-in 时，项目仍必须遵守首次提交显式确认与本文 SSH-first core 规则，但不得把 Profile 高标准描述为已激活机制。

## 3. 远端 Git 传输：SSH-first

本规则只约束 Git transport：`clone/fetch/pull/push`。它不禁止浏览器、GitHub API、`gh` CLI、PR 创建/审查/合并等 HTTPS + token 操作。

设置远端前的检查顺序：

1. 明确目标平台和仓库路径，例如 GitHub `owner/repo`。
2. 检查 OpenSSH config 中的 `Host` alias。常见位置是 `~/.ssh/config`，还要考虑 `Include` 引入的文件。
3. 只提取 alias 名称和 `HostName` 这类高层事实；不要复制 `IdentityFile` 路径、私钥内容或任何秘密材料。
4. 如果用户已指定 alias，优先使用该 alias。
5. 如果未指定，列出候选 alias 并让用户确认；不要因为 alias 名称包含 `github` 就自动断定用途。
6. 如果没有合适 alias，但用户确认标准 `github.com` 的 SSH key/agent 可用，可使用 `git@github.com:owner/repo.git`。
7. 如果没有可用 SSH 配置，暂停询问：先配置 SSH，或由用户明确批准该仓库使用 HTTP(S) Git remote 作为例外。

常见远端形式：

```text
git@<host-alias>:<owner>/<repo>.git
ssh://git@<host-alias>/<owner>/<repo>.git
git@github.com:<owner>/<repo>.git
```

示例：若 SSH config 中存在 `Host github-ai` 且 `HostName github.com`，候选 remote 是：

```text
git@github-ai:<owner>/<repo>.git
```

SSH-first 规则不构成任何远端操作授权；是否可以创建远端仓库、执行 `git remote add`、`fetch/pull/push`，仍按项目既有授权边界和用户当次指令判断。

## 4. HTTP(S) 例外和 token 边界

HTTP(S) Git remote 不是绝对禁止，但必须是**显式、按仓库记录**的例外，而不是静默默认值。

例外记录至少包含：

- 哪个 remote 使用 HTTP(S)。
- 为什么 SSH 当前不可用或不适合。
- 例外范围是临时还是长期。
- 谁批准、何时批准。

禁止形式：

```text
https://<token>@github.com/<owner>/<repo>.git
https://<username>:<token>@github.com/<owner>/<repo>.git
```

如果用户批准 HTTP(S) 例外，凭据应由 credential helper、平台 CLI 或环境变量提供，不得写进 remote URL。

注意：GitHub Actions `actions/checkout` 本质上也是 Git fetch，不是 GitHub API。若 CI 使用它且采用平台 token + HTTPS，必须显式记录“仅限 CI runner 内只读 checkout”的例外，或改用 deploy key/SSH；不能因为它发生在 CI 中就静默豁免。

允许且常与 SSH Git transport 并存的形式：

- `gh` CLI 使用 HTTPS API 创建/审查/合并 PR。
- CI 或脚本使用 `GITHUB_TOKEN`/`GH_TOKEN` 调用 GitHub API。
- release、issue、checks、PR review 等非 Git transport 操作通过 HTTPS API 完成。

这些 API 操作仍必须遵守项目既有的 push/PR/release/远端设置授权边界；此处只允许 HTTPS + token 作为技术传输方式。token 应使用最小权限，并避免在日志中输出。注意某些 `gh` 子命令（例如 checkout/create/push 类流程）可能在内部调用 git fetch/push；只要进入 Git transport，就仍适用 SSH-first，而不能以“这是 PR 操作”为由改用 HTTPS Git remote。

## 5. 机器检查

复制 `scripts/check_git_policy.py` 后可执行：

```bash
python scripts/check_git_policy.py --repo-root .
python scripts/check_git_policy.py --repo-root . --require-local-identity
python scripts/check_git_policy.py --repo-root . --list-ssh-aliases
```

默认检查：

- HTTP(S) remote 默认失败，除非通过 `--allow-https-remote <name>` 或 `--allow-https-url <exact-url>` 显式声明例外。
- HTTP(S) remote URL 含 userinfo 一律失败，因为存在 token/凭据泄露风险；错误输出会脱敏，不回显 userinfo。
- alias-like SSH host（例如 `github-ai`）必须能在 OpenSSH config 中解析到 `HostName`；否则失败。
- `url.<base>.insteadOf` / `url.<base>.pushInsteadOf` 把 SSH rewrite 成 HTTP(S) 时失败。
- 无 remote 的本地仓库通过远端传输检查。

可选检查：

- `--require-local-identity`：要求仓库本地 config 中存在 `user.name` 和 `user.email`。仅当项目选择 repo-local config 作为身份持久化方式时启用；若项目允许 `git -c user.name=...` 逐提交传入，则需要用提交前流程或 author drift 检查补充，不能用这一项代替。

机器不能证明“用户已显式选择身份”或“SSH key 真实可用”；这些仍需用户确认和证据记录。脚本能证明的是：本地 config 是否存在、remote 当前是什么、是否有明显不安全或不符合策略的配置。SSH config 解析是高价值轻量实现，支持常见 `Host`/`HostName`/相对 `Include`，不等同于完整 OpenSSH 语义（例如复杂 `Match`、tokens）；需要更准确结果时可再用 `ssh -G <host>` 或经授权的连接测试核验，但不得把密钥路径/内容写入仓库。

## 6. 常见错误

- 只做 `git init` 后立刻 commit，从未问用户 username/email。
- 把“使用 github-ai”当成完整身份，但没有具体 `user.name`/`user.email`。
- 为了图方便直接使用 `https://github.com/...` remote。
- SSH 未配置时静默 fallback 到 HTTP(S)，没有询问和记录例外。
- 把 token 拼进 remote URL，导致 `.git/config`、shell 历史、日志或截图泄露。
- 把“PR API 可用 HTTPS + token”误读为“Git push/pull 也可以用 HTTPS + token”。
- 读取 SSH config 时把私钥路径、私钥内容或本机隐私路径写进仓库文档。
