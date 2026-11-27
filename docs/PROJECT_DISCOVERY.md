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

## 待确认/限制

- 历史对话提取基于本机 Devin 会话数据库和摘要，不是全部原始逐字上下文；结论以仓库文件与 Git 历史交叉验证为准。
- 本项目尚未获得用户对仓库名称、远端创建、push 策略的逐项批准；当前只按用户已明确要求的“在 E:\github 起 git 仓库，使用 github-ai 身份”执行本地初始化。
