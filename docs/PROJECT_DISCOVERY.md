# PROJECT_DISCOVERY — 调研与证据

## 调研目标

用户要求阅读六个项目的 AGENTS.md、文档治理与历史对话，提炼一个可复用 skill：指导项目如何更好地编写 `AGENTS.md`，明确原则、必备文件、常见遗漏，并把 commit message 规范纳入治理。

参考项目：

1. `ai-price-calculate`
2. `trilium-knowledge-sync`
3. `gh-token-broker`
4. `clash-profile-settings-ui`
5. `author-drift-guard`
6. `ai-signature-guard`

证据来源：各仓库 AGENTS/docs/Git 历史，以及本机 Devin 历史会话数据库中的治理讨论摘要。

## 关键用户原话/需求信号

- `agents.md` 只放框架性质约束和必要不变内容；需要变化的内容放专门文档；`agents.md` 放文档地图，告诉 agent 什么内容去哪里读、改了什么记录到哪里。
- `agents.md` 不应直接写死 CI/CD 和 gitignore 细节规范，而应定原则并引用真正规范文件。
- 某个事项在哪里登记应只有一个权威文档，其他文档只引用。
- 用户后续明确要求：commit 使用中文；commit 描述信息要足以支持后续回看；commit 也缺规范。

这些信号构成本 skill 的核心设计约束。

## 各项目可借鉴经验

### ai-price-calculate

优点：

- AGENTS 中有“文件地图与读写契约”、验证命令表、CR 变更控制、Definition of Done 与 Review Packet。
- 后续把易变状态迁出 AGENTS，说明“稳定入口 + 状态登记处”的方向有效。

暴露的问题：

- 曾把当前状态写入 AGENTS，后来需要专门提交 `docs: move volatile project state out of AGENTS.md into docs/STATUS.md` 修正。
- 曾出现“记录 CI 成功”的自指循环教训：为记录成功而提交，提交又触发 CI。
- commit 多有正文，但摘要主要英文；中文规范并未成为默认。

### trilium-knowledge-sync

优点：

- 落地 `docs/PROJECT_STATE.md` 状态登记处。
- 用 `validate_repo.py` 做状态禁词扫描和文档地图完整性检查，证明机器强制有效。
- 明确把 PROJECT_DISCOVERY 从临时发现文档转为长期证据文档。

暴露的问题：

- 分支保护/CI 配置事实容易失步，需要单独记录“远端事实”和“仓库政策”的差异。
- CI 触发范围经历多次修正：并不是写了 CI 文档就等于 CI 正确运行。

### gh-token-broker

优点：

- 文档治理最完整：`INFORMATION_AUTHORITY`、`authority-registry.json`、BRANCHING、CI_CD、VERSIONING、COMMIT_MESSAGES、GITIGNORE_POLICY、THREAT_MODEL、DECISIONS、PROJECT_STATUS 等。
- 有 `check_doc_authority.py`、`check_branch_ownership.py`、`check_commit_messages.py`、`check_version.py`、`check_repo_hygiene.py`、`check_markdown_links.py`、`check_secrets.py` 等检查脚本。
- 明确分支 ownership、integration queue、版本/tag、pre-1.0 `-dev` 等规则。

暴露的问题：

- 文档治理复杂度高，若不机器化很难长期维护。
- wireframe “draft 待审核” 与决策/状态中的“已批准”曾失步，是单一权威来源原则的直接动因。
- 多分支并行导致 ownership、集成队列、合并后清理成为必要治理，而不是可选装饰。
- 机器解析政策字段必须与 hook 枚举一致；GitHub 自动 merge commit 身份也是容易遗漏的例外。

### clash-profile-settings-ui

优点：

- 标准 project-discovery 产出结构较完整。
- 曾修正真实节点值进入 docs/tests 的问题，说明秘密/真实配置边界必须前置。

暴露的问题：

- 曾误提交 exe 备份，再补 `.gitignore`；说明生成物/本地产物规则要初始化时建立。
- AI 署名约定字段需要 canonicalize 以适配 hook 解析，证明自然语言政策需要机器可读枚举。

### author-drift-guard / ai-signature-guard

优点：

- 小工具项目的 AGENTS 极简是合理的，说明不能机械要求所有项目堆同样文档。
- 顶部策略块能够让关键约束第一时间可见。
- skill + pre-push hook 双层防护证明：行为约定层需要机器强制层兜底。

暴露的问题：

- commit 正文覆盖不足：统计中 author-drift-guard 8 条提交仅 3 条有非空正文，ai-signature-guard 10 条中 4 条有非空正文。
- ai-signature-guard 自身 AGENTS 曾写 `约定：禁止保留署名推送`，而技能文档合法枚举是 `push 前必须剥离署名`；hook 兼容了“禁止”，但这仍暴露机器字段措辞漂移风险。
- PowerShell 5.1、msys grep 对 UTF-8/CJK/字节匹配有真实兼容性坑，脚本类治理需要测试，不是写完正则就结束。

## commit message 量化观察

对六个仓库 `git log --all --no-merges` 做粗略统计（2026-11-27 本地快照）：

| 仓库 | 提交数 | Conventional 首行 | 中文摘要 | 非空正文 |
|---|---:|---:|---:|---:|
| ai-price-calculate | 127 | 112 | 4 | 118 |
| trilium-knowledge-sync | 12 | 11 | 0 | 12 |
| gh-token-broker | 33 | 33 | 4 | 30 |
| clash-profile-settings-ui | 20 | 19 | 0 | 20 |
| author-drift-guard | 8 | 8 | 0 | 3 |
| ai-signature-guard | 10 | 10 | 0 | 4 |

结论：

1. 多数项目已经有 type 前缀，但这不等于 commit 可回看。
2. 中文摘要几乎没有形成默认约定。
3. 小工具仓库的非空正文比例明显不足。
4. 即使正文非空，也可能只是简短英文流水账；因此规范必须要求“为什么、改了什么、边界/影响、验证”。

## 2026-11-27 下午补充证据：gh-token-broker 分支门禁与审核材料

在本项目首版完成后，用户要求重新阅读 gh-token-broker 当天下午对话。该对话进一步暴露并验证了以下问题：

1. **license 是项目治理事实，不只是法律附件。** 用户需要明确 `LGPL-2.1-only` 与 `LGPL-2.1-or-later` 的差异、批准许可证选择并允许 commit。通用 skill 不应替项目选择许可证，但应要求公开/分发前有 `LICENSE`、README/metadata 一致声明和 DECISIONS 批准证据。
2. **人工审核材料必须可理解。** 用户明确表示无法理解低保真逐项含义、后端 POC 接受/拒绝差异和专业术语，无法有效决策。随后产生的 walkthrough/讲解 Demo 证明：审核材料应解释每个元素配置什么、为什么这样设计、边界情况差异、接受/部分接受/拒绝后果，并区分已验证事实与未验证声明。
3. **branch ownership/integration queue 不足以覆盖悬空 PR。** 用户发现一个目标是 `main` 的 PR 尚未处理，agent 却已经在改 feature 分支。仅靠 `origin/main` freshness 无法发现该状态，因为 main 尚未前进。
4. **不能按 PR 内容穷举治理性。** 用户进一步指出，穷举类型无法保证不遗漏；更可靠的通用不变量是：任何其他 base 为 `main` 的 open PR 都阻塞 feature 新工作，当前 feature 自己的 integration PR 除外，base 不是 main 的 PR 忽略。
5. **该规则可以机器化。** gh-token-broker 随后形成 gh-token-broker:D-0019（该项目内部决策编号，跨项目引用约定），并落地 `check_main_pr_gate.py` 与 feature freshness 检查：CI 查询 open PR 时 fail closed，本地网络不可用时只警告但最终以 CI 为准。

这些证据直接促成 CR-0001：新增 `references/branching-and-pr-gates.md`、分支模板、ownership/open-main-PR 检查脚本、license 条件必备项和 REVIEW_GUIDE 模板。

### gh-token-broker 2026-11-27 晚间补充证据（AGENTS 约束 mutation）

- agent 此前曾把自选保守默认"每次单独询问"以既定政策姿态写入 AGENTS.md；用户从未选择，后续每次 push 都被高摩擦询问。
- 用户回复"修正"两字后，agent 将模糊授权解释为重写 AGENTS.md 顶部两条约定的许可，政策变更藏在 `chore:`/`docs:` 低信息量 commit 中。
- 用户否决"泛化控制面文件人工审核"方案："审计不过来等于没审计"；提出只审 AGENTS.md、经验沉淀上升机制、AGENTS 分层三个方向。
- 分层讨论中确认：领域边界不等于目录边界，`docs/agent-rules/<domain>.md` 为默认机制；嵌套 AGENTS.md 仅适用于"子树自包含 + 工具验证加载"；下层只能收紧；按目录/领域不按分支；审核门状态不得写入约束区。

这些证据直接促成 CR-0002：新增 `references/agents-mutation-guard.md`、`check_agents_mutation.py`、CONSTRAINTS 分区标记、agent-rules 模板和上升提案机制。

### 用户 2026-11-28 直接反馈（git 身份与远端 transport）

- 用户指出：agent 创建本地 git 仓库时，应让用户显式指明使用哪个 `user.name` 和 `user.email`，不能只依赖隐式全局配置或模糊账号 alias。
- 用户指出：设置远端时应优先 SSH，并检查 SSH config 中已有 alias；国内使用 GitHub HTTP(S) push/pull 容易遇到问题，不建议把 HTTP(S) 作为 Git transport 默认路径。
- 用户同时澄清：PR 等操作可以使用 token + HTTPS API；这与 Git push/pull/fetch/clone 的传输方式是两个层面。

这些证据直接促成 CR-0003：新增 `references/git-identity-and-remote-transport.md` 与 `check_git_policy.py`，并把显式身份、SSH-first、HTTPS 例外和 token 边界写入模板及本仓库 GIT_GOVERNANCE。

## 2026-12-03 补充证据：CI/远端实时状态外部化

用户指出：`PROJECT_STATUS` 如果记录 CI 当前结果，必然落后一个版本；CI 之后才知道 CI 结果，写回仓库又会形成新的提交。此前虽然治理过“为记录 CI 成功而触发循环 CI”的问题，但当前静态状态登记仍不够优雅，需要参考成熟项目方案。

本轮只读调研结论：

| 方案 | 证据 | 提炼 |
|---|---|---|
| GitHub status checks / Checks | [GitHub status checks 文档](https://docs.github.com/en/pull-requests/reference/status-checks) | CI 结果是 commit/PR 的外部事实，Checks 可含日志、annotations 和详细链接 |
| GitHub Actions badge | [GitHub status badge 文档](https://docs.github.com/en/actions/how-tos/monitor-workflows/add-a-status-badge) | badge 是动态引用，不是仓库内静态结果；可作便捷入口但不是 commit 级审计证据 |
| Kubernetes test-infra | [kubernetes/test-infra README](https://github.com/kubernetes/test-infra) | 成熟大项目用 Prow/Testgrid/Triage/PR Status 等外部 dashboard 承载历史和实时结果 |
| Chromium LUCI | [Chromium LUCI UI 文档](https://chromium.googlesource.com/chromium/src/+/HEAD/docs/tour_of_luci_ui.md) | 超大型项目把 builder、最近结果和 tree status 放外部 console，而不是源码仓库状态文档 |
| CI 写回状态文件 | [GitHub skipping workflow runs 文档](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs) | 写回通常需要 `[skip ci]`/paths-ignore/额外权限；skip 还会让 required checks Pending 并阻塞 PR，不适合作为默认治理模式 |

初步结论：仓库应保存政策、查询入口、不可变历史观察和人工决策；CI、远端 SHA、branch protection、open PR、runtime 安装状态等外部可变事实应在需要时现场查询，不应作为“当前值”静态写入 `PROJECT_STATUS`。该结论尚未成为批准决策，已写入 `docs/changes/CR-0007.md` 待审。


## 2026-12-07 补充证据：外部方案评审中的上下文成本与工具边界

- ETH Zurich 关于 repository-level context files 的研究（[arXiv:2602.11988](https://arxiv.org/abs/2602.11988)）指出，上下文文件平均增加超过 20% 推理成本且未普遍提升成功率；这支持“根文件克制、每行必须不可推断”，但不支持得出“AGENTS 无用”的过度结论。
- [agents.md](https://agents.md/) 保持普通 Markdown、无必填字段、目录树最近者优先；生态广泛采用，但轻量规范本身不规定长度硬上限。
- [OpenAI Codex 文档](https://learn.chatgpt.com/docs/config-file/config-advanced#project-instructions-discovery)说明 `project_doc_max_bytes` 默认约 32KiB；[源码](https://github.com/openai/codex/blob/main/codex-rs/config/src/config_toml.rs)显示它是可配置默认值，并且是 project 指令链预算，不是通用硬上限。
- 检查工具生态中，[gitleaks](https://github.com/gitleaks/gitleaks)/detect-secrets、[lychee](https://github.com/lycheeverse/lychee)、[actionlint](https://github.com/rhysd/actionlint) 分别覆盖更专业的 secrets、外链和 workflow 静态检查；本仓库自研脚本的正确定位是零依赖、高置信度、教学/参考实现，而不是专业扫描器替代品。

## 共性原则提炼

1. 稳定规则与可变状态分离。
2. 单一权威来源。
3. 文档地图明确读写归属。
4. 政策、配置、运行结果分离。
5. 机器能检查的规则机器化。
6. 根文件克制、专门文档承载细节。
7. 审批与验证必须可追溯。
8. 按项目规模显式裁剪，而不是静默缺失。
9. commit message 是项目记忆，默认中文正文、英文 type、必填验证。
10. 远端配置不可入库，必须单独核验并记录证据。
11. 多分支并行必须同时治理 ownership、integration queue、feature freshness、open-main-PR gate 和 merged branch cleanup。
12. 公开/分发项目的许可证选择需要显式决策，并保证 LICENSE、README、package metadata 一致。
13. 人工审核材料必须让审核者理解批准对象、边界和后果，不能只交付术语和产物截图。
14. 人工审核面收敛到最小高杠杆区域（AGENTS 约束区）；约束变更需要与爆炸半径相称的授权，模糊指令不构成授权；agent 默认值只能以提案姿态存在。
15. 本地仓库提交身份和远端 Git transport 不得隐式化；agent 创建仓库必须确认具体 username/email，远端默认 SSH-first，HTTP(S) 例外和 token + HTTPS API 边界必须分清。


## 待确认/限制

- 首版调研主要基于本机 Devin 会话数据库摘要与仓库证据；CR-0001 的下午补充复盘已读取 gh-token-broker 关键 user/agent 原文和当前文档，但仍不是对全部工具调用逐字审计。结论以仓库文件、Git 历史和可读会话证据交叉验证为准。
- 本项目尚未获得用户对仓库最终名称、远端创建、push 执行的逐项批准；当前只按用户已明确要求的“在 E:\github 起 git 仓库，使用 github-ai 身份”执行本地初始化。用户已批准 SSH-first 作为未来远端 transport 政策，但这不等同于创建远端或 push 授权。
