# DEVELOPMENT

## 环境

- Windows 本机开发；shell 示例使用 bash 风格路径，Windows Python 可正常运行脚本。
- Python：使用系统 `python`；脚本仅依赖标准库。
- 无前端、后端、数据库或包依赖。

## 常用命令

在仓库根目录执行：

```bash
python -m py_compile skills/agents-md-authoring/scripts/*.py
python skills/agents-md-authoring/scripts/check_markdown_links.py . --exclude 'skills/agents-md-authoring/assets/**'
python skills/agents-md-authoring/scripts/check_secrets.py .
python skills/agents-md-authoring/scripts/check_doc_authority.py --root . --registry docs/authority-registry.json
python skills/agents-md-authoring/scripts/check_git_policy.py --repo-root .
python skills/agents-md-authoring/scripts/validate_templates.py
python skills/agents-md-authoring/scripts/check_version.py --repo-root .
python skills/agents-md-authoring/scripts/check_skill_repo_layout.py --repo .
python skills/agents-md-authoring/scripts/validate_governance_contract.py
python skills/agents-md-authoring/scripts/evaluate_governance_contract.py --supported-major 1
python skills/agents-md-authoring/scripts/validate_governance_coverage.py skills/agents-md-authoring/references/governance-coverage.example.json
python skills/agents-md-authoring/scripts/check_project_status.py --file docs/PROJECT_STATUS.md --require-sections
python skills/agents-md-authoring/scripts/report_project_status.py --repo-root .
python tests/test_reference_scripts.py
python tests/test_installer.py
```

### 现场状态报告（CR-0020）

`report_project_status.py` 是只读、按需执行的现场状态聚合入口，不写回仓库，也不替代 git/GitHub/Checks 的权威：

```bash
python skills/agents-md-authoring/scripts/report_project_status.py --repo-root .
```

默认只使用本地 git 和仓库内 artifact；加 `--check-github` 时才尝试 GitHub API。脚本只从运行环境变量 `GITHUB_TOKEN`/`GH_TOKEN` 读取 token，不读取 Windows Credential Manager、不打印或落盘 token；无 token、网络或权限时报告 unavailable，不作为门禁失败。

### push 前门禁（CR-0009）

**push 前必须运行**，一键镜像 CI 全部检查（含 outgoing 提交的 commit message、diff whitespace、secrets、mutation guard、version/contract/status、行为测试）：

```
python skills/agents-md-authoring/scripts/check_prepush.py --repo .
```

任一失败即不得 push——门禁的设计目标是让"本地全绿 == CI 全绿"成为可依赖不变量，
避免"commit 不合规 push 后 CI 失败、被迫改写历史"的复发事故。`check_prepush.py` 同时是本地入口和 CI 共享 quality gate；CI 使用 `--mode ci` 并显式传入平台参数，不维护第二份检查清单。可选便利层：
`cp hooks/pre-push .git/hooks/pre-push` 后 git push 自动触发（可用 --no-verify 绕过，CI 仍是最终权威）。
基准引用自动解析：upstream > origin/main > main；0 个 outgoing 提交时 commit 检查 vacuously 通过。GitHub issue/PR/merge/push/pull/fetch 的操作通道、项目身份与凭据边界见 [GITHUB_OPERATIONS](GITHUB_OPERATIONS.md)。

### commit 创建前检查（CR-0018）

低价值格式错误应尽量在 commit 对象创建前失败。推荐至少使用一层本地防线：

1. 可选 hook：`cp hooks/commit-msg .git/hooks/commit-msg`（Unix/macOS 再执行 `chmod +x .git/hooks/commit-msg`）后，git 在创建 commit 前自动运行 `check_commit_messages.py --file`；hook 可被 `--no-verify` 绕过，且不会随 clone 自动安装，CI 仍是最终权威。
2. agent/人工手动流程：先把拟定 message 写入 UTF-8 文件，运行 `python skills/agents-md-authoring/scripts/check_commit_messages.py --file <message-file>`，通过后再 `git commit -F <message-file>`。这能在未安装 hook 时也避免坏 commit 对象生成。

检查单条或全部 commit message：

```bash
git log --format=%B -n 1 | python skills/agents-md-authoring/scripts/check_commit_messages.py --stdin
python skills/agents-md-authoring/scripts/check_commit_messages.py --git-range HEAD --repo .
```

`tests/test_reference_scripts.py` 还包含 SKILL frontmatter metadata 回归检查：`license` 固定为 LGPL-2.1-only，`metadata.version` 必须等于根 `VERSION`，`compatibility` 不超过规范长度；项目版本与 governance contract version 不得混用。

`check_agents_mutation.py` 是 AGENTS 约束区 mutation tripwire 参考实现；本仓库 AGENTS.md 已启用分区标记作为示范。`check_git_policy.py` 检查 remote transport、SSH alias、token-in-URL 与 URL rewrite；本仓库 `origin` 已配置为 `git@github-ai:ai-project-hub-sg/agents-md-authoring.git`，因此可检查 SSH alias 与 rewrite，但它不证明 GitHub Actions 已配置。`check_branch_ownership.py` 与 `check_main_pr_gate.py` 是给多分支项目复制的参考实现；本仓库当前未启用多分支并行开发，因此不把它们作为仓库常规门禁。它们的行为验证方式见 [TEST_PLAN](TEST_PLAN.md)。

本仓库 CI policy 见 [CI_CD](CI_CD.md)，可执行配置为 `.github/workflows/quality.yml`。CI 中 `actions/checkout` 使用 D-0008 批准的 CI-only HTTP(S) 例外，因此共享 quality gate 显式传入 `--allow-https-remote origin`；这不改变本机/agent SSH-first 规则。


## 临时输入与保留输入

`inbox/` 是本机临时非权威输入区，永不入库；`retained-inputs/` 是少数经用户明确授权保留的非权威输入材料。创建、复核、吸收、待归档、待删除、归档和删除授权规则统一见 [INFORMATION_AUTHORITY](INFORMATION_AUTHORITY.md)；本文件不复制第二份政策。

## 编辑约定

- Markdown 使用 UTF-8，中文正文。
- 模板中的尖括号占位符是待替换内容，不代表最终文档可以保留占位符。
- 检查脚本保持零第三方依赖，除非有明确需求先建 CR。
- checker/validator/report/prepush 自身 stdout/stderr 契约是 UTF-8 + replacement；CLI 入口在 `main()` 内调用 `scripts/_console_output.py`，不得执行 `chcp` 或修改用户环境。该 helper 是 scripts 同目录内部依赖，复制 scripts 时必须一并复制或显式项目化等效实现。
- 修改 skill 行为时同步更新 `SKILL.md`、相关 reference 和测试/验证说明。

## 本仓库验证边界

- `check_doc_authority.py` 是通用参考实现；本仓库 registry 主要覆盖状态/政策归属，不排除 skill 文档中的教学示例时需按实际扫描结果调整。
- secrets 扫描只做高置信度模式，不能替代专业扫描器。
- 链接检查只验证本地文件存在，不校验 anchor 是否真实存在。

## 安装/使用 skill

本仓库是 `installed_runtime_asset`：skill 内容会被安装或链接到 agent 的技能目录并被实时消费。安装方式与来源适用 `references/required-files.md` 的「运行时安装来源」治理要求：**copy 与 link 是语义平等的一等选择，关键是显式决策并理解语义**。

仓库根目录提供安装器（目标路径由用户显式传入，安装器不猜测 runtime 位置）：

```powershell
# Windows PowerShell：copy 默认，冻结快照
.\install.ps1 -Target "<技能目录>\agents-md-authoring"
# link 需显式指定；runtime 实时消费源目录当前状态，改动即时生效
.\install.ps1 -Target "<技能目录>\agents-md-authoring" -Mode link
```

```bash
# Unix/macOS/Git Bash
./install.sh --target "<技能目录>/agents-md-authoring"
./install.sh --target "<技能目录>/agents-md-authoring" --mode link
```

语义对比（时间+空间两个维度）：

| 模式 | 时间维度：runtime 消费什么 | 空间维度：多份安装之间的关系 | 适用场景 |
|---|---|---|---|
| copy | 安装时的冻结快照；源目录后续改动不影响已安装内容，更新需重装 | 多份独立副本，互不影响——每个项目/runtime 可有自己的版本，独立演进、独立回退 | 多项目需要独立 skill 版本；消费方要求内容可确定、可回退 |
| link | 源目录当前状态（含未提交中间状态），即时生效 | 一改全改——多个 runtime/消费方共享同一源，一处修改全部同步生效 | 多个 runtime 需要 skill 同步修改；活跃开发需要改动即时反馈 |

安装器安全性质：中文/Unicode 路径一等支持（`install.ps1` 以 UTF-8 BOM 保存，全程 LiteralPath）；目标已存在非空目录默认拒绝、`-Force`/`--force` 先备份再覆盖；摘除已有 junction/symlink 用非递归方式，绝不顺链接删除源内容；`-WhatIf`/`--dry-run` 预览不写盘。

**本项目自身 runtime 的项目级决策**（D-0017，澄清并取代 D-0012 中“稳定 worktree”的实施口径）：

1. 固定版本使用 `copy` 安装：安装时冻结快照，版本升级/回退由用户手动管理；不得用 link 指向 frozen/detached worktree 来模拟 copy。
2. 本项目所有 runtime `link` 都必须锚定唯一的主 `main` 工作树中的 skill 源目录；主工作树必须 checkout `main`，并在远端 merge 后及时 fast-forward 到 `origin/main`。
3. 本项目不再维护单独的 stable/frozen/detached main worktree。feature/fix/docs 等分支开发必须使用独立 worktree 或独立工作区，不得把主 `main` 工作树切到 feature 分支。
4. runtime link 的语义是“实时消费最新同步后的 main”；feature 分支在独立工作区中的修改不会影响 runtime，直到分支合并进远端 main 且本地 main 完成同步。

这是本项目的选择，不是安装器或治理清单对其他项目的普遍要求。改变本机 runtime 链接目标不属于普通文档修改，需在当次任务中单独确认。本机当前安装事实属于外部可变状态，不写入仓库文档充当实时事实；需要时现场检查链接目标，但不得把本机私有路径写入仓库文档。


### PR merge 流程（CR-0010 补强）

1. merge 前核对 PR 头部 commit 的 checks 全绿（必要不充分）。
2. merge 后**必须现场核对 main post-merge CI**：merge commit 是 merge 时才创建的新 commit（message 可能是平台默认文本，也可能是人工提供的 `commit_title`/`commit_message`），它的 CI 只能在 merge 后运行；merge API 返回成功 ≠ 结束，main CI 绿才算结束。
3. merge 后必须立即 `git fetch origin` 并将本地 `main` fast-forward 到 `origin/main`；无法 fast-forward 时停止并报告。主 `main` 工作树是 runtime link 来源时，这一步也是 runtime 生效的必要步骤。
4. API merge 时建议提供中文 `commit_title`/`commit_message` 作为双保险；checker 默认结构性豁免 merge commit，但人工重写合并说明仍是更好实践。
5. merge 后清场（head branch 处理、tracking issue closeout、事实源核对）规则权威在 [GIT_GOVERNANCE](GIT_GOVERNANCE.md) "merge 后清场"一节；执行记录在当次 PR checklist。
6. branch protection 状态是外部可变事实，不得以"API 返回成功"推断 CI 或保护状态；需要时现场查询。历史观察（2026-12-03）：main 已配置 required status check `checks` 且 strict（要求分支 up-to-date）——behind 的 PR 需先合入最新 main 再 merge。

## 版本与 contract

- 项目版本政策见 [VERSIONING](VERSIONING.md)；当前开发目标版本见根 `VERSION`；用户可见变化记 `CHANGELOG.md`。
- `skills/agents-md-authoring/governance-contract.json` 的 `contract_version` 与项目版本独立演进；修改 contract 结构或治理项时，按 `references/governance-contract.md` 的兼容规则升级 contract version 并运行 `validate_governance_contract.py`。
- canonical hash 是 contract 文件原始字节 SHA-256；修改 `governance-contract.json` 后，必须同步更新 `references/governance-coverage.example.json` 中的 `companion.contract_version` 与 `companion.contract_sha256`（如版本/字节变化），并运行 coverage validator 与 reference tests。
- `evaluate_governance_contract.py` 是协议求值参考，不是完整 consumer；`validate_governance_coverage.py` 依赖同目录 evaluator，复制脚本时两者必须一起复制或显式项目化依赖。
