# 项目状态登记处

本文件是当前状态、验证结果、批准快照和未决事项的唯一权威来源。`AGENTS.md` 不复制本文件内容。

## 当前快照

| 字段 | 当前值 | 证据/链接 | 更新时间 |
|---|---|---|---|
| 当前阶段 | CR-0004 已提交并推送；首次 Actions 运行失败；CI 环境隔离修复已获 commit/push 授权 | [CR-0004](changes/CR-0004.md) | 2026-11-29 |
| 当前目标 | 执行已授权的 CI 环境隔离修复 commit 与 SSH push，并检查第二次真实 Actions 结果 | 本文件未决问题 | 2026-11-29 |
| 最近明确批准 | 用户在 CI 修复授权问题中选择“commit 并 push” | [DECISIONS](DECISIONS.md) 人工批准记录 | 2026-11-29 |
| 本地验证状态 | CI 环境隔离修复后，reference tests 13 项在普通环境和模拟 GitHub Actions 环境下均通过；完整复验见本文件验证快照 | 本文件验证快照 | 2026-11-29 |
| CI/远端状态 | `origin` 为 SSH URL；CR-0004 已推送，远端 `main=81cecaf5f62ac752261cae968d8718e0715329a8`；Actions run `46239978190` 触发但失败于 `Run reference tests`；修复尚未推送 | [GIT_GOVERNANCE](GIT_GOVERNANCE.md)、[CI_CD](CI_CD.md) | 2026-11-29 |
| 下一审核门 | CI 修复 commit/push 已获当次授权；若第二次 CI 仍失败或需额外修复/再次 push，需用户另行授权。强推、PR、merge、release、仓库设置仍无授权 | 本文件 | 2026-11-29 |

## 未决问题

| ID | 问题 | 阻塞什么 | 提议处理 | 状态 |
|---|---|---|---|---|
| Q-0001 | 仓库最终名称是否接受 `agents-md-authoring` | 远端命名、对外引用 | 用户审核后确认或改名 | open |
| Q-0002 | 是否创建 GitHub 远端 `ai-project-hub-sg/agents-md-authoring` 并 push | 远端发布 | 用户已创建远端；首次 SSH push 已完成 | resolved |
| Q-0003 | 是否提供自动 install.ps1/install.sh | skill 安装便利性 | 首版审核后决定 | open |
| Q-0004 | 本仓库最终选择什么许可证 | 公开发布/第三方复用 | 用户决定是否公开及许可证偏好；当前不擅自选择 | open |
| Q-0005 | 是否补建最小 GitHub Actions CI workflow | CI 验证、mutation guard 远端接入 | 用户已批准建立；实现范围见 CR-0004 | resolved |
| Q-0006 | 是否授权 CR-0004 本地 commit；commit 后是否授权 SSH push | CR-0004 同步远端、真实 Actions 验证 | 用户对本轮两项明确授权问题回复“同意” | resolved |
| Q-0007 | 是否授权 CI 环境隔离修复的本地 commit；commit 后是否授权 SSH push | 让 quality CI 达到可验证通过状态 | 用户选择“commit 并 push” | resolved |

## 验证快照

| 时间 | 命令 | 结果 | 限制/失败原因 |
|---|---|---|---|
| 2026-11-27 | `python -m py_compile skill/agents-md-authoring/scripts/*.py` | pass | 无第三方依赖 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/check_markdown_links.py . --exclude 'skill/agents-md-authoring/assets/**'` | pass | assets 模板需在实例化后验证 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/validate_templates.py` | pass | 验证模板实例化后的本地链接 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/check_secrets.py .` | pass | 高置信度模式，非专业扫描器替代 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/check_doc_authority.py --root . --registry docs/authority-registry.json` | pass | registry 当前排除 skill 教学示例 |
| 2026-11-27 | commit checker 中文合格样例 / 英文样例 / 空正文样例 / AI 署名样例 | pass | 合格样例通过；英文、空正文、署名样例按预期失败 |
| 2026-11-27 | `python tests/test_reference_scripts.py` | pass | branch ownership 合成仓库、main PR gate 纯函数、version checker 样例共 3 项通过 |
| 2026-11-27 | CR-0001 后完整验证：compile、links、templates、secrets、authority | pass | 未验证真实 GitHub open PR API；纯函数与参数解析已测 |
| 2026-11-27 | `python tests/test_reference_scripts.py`（6 项） | pass | 新增 mutation guard：信息区放行、约束区无证据失败/有证据通过、无标记保守失败、guard 自改失败 |
| 2026-11-27 | CR-0002 后完整验证：compile、links、templates、secrets、authority | pass | tripwire 为痕迹保障非授权真实性证明；未在 CI 中实测 |
| 2026-11-28 | `python -m py_compile skill/agents-md-authoring/scripts/*.py` | pass | 含新增 `check_git_policy.py`；无第三方依赖 |
| 2026-11-28 | `python skill/agents-md-authoring/scripts/check_markdown_links.py . --exclude 'skill/agents-md-authoring/assets/**'` | pass | assets 模板需在实例化后验证 |
| 2026-11-28 | `python skill/agents-md-authoring/scripts/validate_templates.py` | pass | 含新增 remote transport 约束摘要的 AGENTS/GIT_GOVERNANCE 模板 |
| 2026-11-28 | `python skill/agents-md-authoring/scripts/check_secrets.py .` | pass | 高置信度模式，非专业扫描器替代 |
| 2026-11-28 | `python skill/agents-md-authoring/scripts/check_doc_authority.py --root . --registry docs/authority-registry.json` | pass | registry 描述已同步远端传输/凭据边界 |
| 2026-11-28 | `python skill/agents-md-authoring/scripts/check_git_policy.py --repo-root .` | pass | 本仓库未配置 remote；只证明无 remote 时通过，不证明 SSH 连通性 |
| 2026-11-28 | `python skill/agents-md-authoring/scripts/check_git_policy.py --list-ssh-aliases` | pass | 只读枚举 OpenSSH 精确 Host alias；`github-ai` 存在，未读取私钥/密钥路径 |
| 2026-11-28 | `python tests/test_reference_scripts.py` | pass | 11 项通过；含 git policy 5 项合成测试 |
| 2026-11-28 | `python skill/agents-md-authoring/scripts/check_commit_messages.py --git-range HEAD --repo .` | pass | 既有 7 个提交均通过；本轮尚未创建新 commit |
| 2026-11-28 | `git diff --check` | pass | 无 whitespace error；工作区文本文件按 `.gitattributes` 归一为 LF |
| 2026-11-29 | `python -m py_compile skill/agents-md-authoring/scripts/*.py` | pass | 提交前复验；含新增 `check_git_policy.py` |
| 2026-11-29 | `python skill/agents-md-authoring/scripts/check_markdown_links.py . --exclude 'skill/agents-md-authoring/assets/**'` | pass | 提交前复验 |
| 2026-11-29 | `python skill/agents-md-authoring/scripts/validate_templates.py` | pass | 提交前复验 |
| 2026-11-29 | `python skill/agents-md-authoring/scripts/check_secrets.py .` | pass | 提交前复验；高置信度模式，非专业扫描器替代 |
| 2026-11-29 | `python skill/agents-md-authoring/scripts/check_doc_authority.py --root . --registry docs/authority-registry.json` | pass | 提交前复验 |
| 2026-11-29 | `python skill/agents-md-authoring/scripts/check_git_policy.py --repo-root .` | pass | 本仓库未配置 remote；只证明无 remote 时通过，不证明 SSH 连通性 |
| 2026-11-29 | `python tests/test_reference_scripts.py` | pass | 11 项通过；含 git policy 5 项合成测试 |
| 2026-11-29 | `python skill/agents-md-authoring/scripts/check_commit_messages.py --git-range HEAD --repo .` | pass | 既有 7 个提交均通过；本轮新 commit 在提交时检查 |
| 2026-11-29 | `git diff --check` | pass | 提交前复验，无 whitespace error |
| 2026-11-29 | commit checker 编码修复后 `python tests/test_reference_scripts.py` | pass | 13 项通过；新增 UTF-8/UTF-8 BOM/GBK stdin bytes 与 UTF-8 诊断输出回归测试 |
| 2026-11-29 | 手工复现 `check_commit_messages.py --stdin` UTF-8 管道输入 | pass | Windows stdin encoding=gbk 时中文 `验证：` 行可识别，合格样例通过 |
| 2026-11-29 | 编码修复后完整验证：compile、links、templates、secrets、authority、git policy、reference tests、commit messages、手工 UTF-8 stdin 样例、`git diff --check` | pass | reference tests 13 项通过；8 个既有/commit 提交信息通过；无 remote，git policy 仅证明无 remote 场景 |
| 2026-11-29 | `ssh -T git@github-ai` | pass | GitHub 返回已认证为 `ai-project-hub-sg`；无 shell 导致退出码 1，属预期 |
| 2026-11-29 | `git ls-remote git@github-ai:ai-project-hub-sg/agents-md-authoring.git`（push 前） | pass | 远端无 refs，确认为空仓库 |
| 2026-11-29 | `git push -u origin main` | pass | SSH first push 成功；远端 `main=074c5b4afc189a3fe5b11f3259c09d46b995e68b` |
| 2026-11-29 | `python skill/agents-md-authoring/scripts/check_git_policy.py --repo-root .`（remote 配置后） | pass | `origin` 使用 SSH alias `github-ai -> github.com`；无 HTTP(S) remote/token-in-URL/SSH→HTTP(S) rewrite |
| 2026-11-29 | GitHub Actions 状态核查 | no-ci | 仓库无 `.github/workflows`；Actions 页面为 getting started；`gh` 未安装，匿名 API 查询返回 403，未能用 API 复核 |
| 2026-11-29 | Devin/Codex 本机 skill 同步方式核查 | pass | 两个用户技能目录均为 Junction，指向本仓库 `skill/agents-md-authoring`；不是复制目录；不记录用户目录绝对路径 |
| 2026-11-29 | CR-0004 完整本地验证：compile、links、templates、secrets、authority、git policy、reference tests 13 项、commit messages、workflow YAML parse、`git diff --check` | pass | workflow YAML 使用 PyYAML 解析并兼容 YAML 1.1 将未加引号 `on` 解析为 `True` 的行为；GitHub Actions 尚未真实运行 |
| 2026-11-29 | CR-0004 mutation guard 端到端合成验证 | pass | 在临时复制仓库中用拟定 commit message 提交当前 diff；commit checker 与 `check_agents_mutation.py --base-ref origin/main` 均通过，证据识别到 D-0007/D-0008；未改动真实仓库历史 |
| 2026-11-29 | GitHub Actions run `46239978190` | fail | push `81cecaf` 后 workflow 真实触发；失败步骤为 `Run reference tests`，总时长约 8s；公开页面只显示失败步骤，详细日志需登录 |
| 2026-11-29 | 本地复现：`GITHUB_REF_NAME=main GITHUB_HEAD_REF= GITHUB_BASE_REF= python tests/test_reference_scripts.py` | reproduced | 修复前 `test_ownership_and_freshness` 失败；原因是 synthetic repo 继承 GitHub Actions `GITHUB_*` 环境变量，分支判断被污染 |
| 2026-11-29 | CI 环境隔离修复后 `python tests/test_reference_scripts.py` 普通环境与模拟 GitHub 环境 | pass | 13 项均通过；`run_script`/`run_script_bytes` 会清除 `GITHUB_*`，branch ownership 测试显式模拟 GitHub env |
| 2026-11-29 | CI 修复后完整本地验证：compile、links、templates、secrets、authority、git policy、reference tests 13 项、commit messages、workflow YAML parse、`git diff --check` | pass | 普通环境与模拟 GitHub Actions 环境下 reference tests 均通过；修复尚未 push，CI 尚无第二次运行 |

## 裁剪/不适用项

| 文件/机制 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| UI 粗图/高保真/Demo 三阶段 | 不适用 | 本项目无产品 UI | 若未来提供可视化模板预览/管理界面 |
| 后端/数据库文档 | 不适用 | 无服务端与持久化 | 若未来增加服务化能力 |
| CI/CD | 本地已实现，待 commit/push 后远端验证 | CR-0004 已新增 quality workflow；尚无 Actions 实际运行结果 | push 后查看 GitHub Actions 实际结果 |
| 自动安装器 | 暂缓 | 需先确认目标 skill 目录规范 | 用户确认安装目标后 |
| 多分支并行门禁本仓库启用 | 暂不适用 | 当前本地单线初始开发，无并行 feature 分支 | 出现并行 feature/worktree 开发时 |
| `docs/agent-rules/` 本仓库启用 | 暂不适用 | 单领域 skill 项目，无多模块边界 | 出现多领域/多模块时 |
| mutation guard CI 接入 | 已在 quality workflow 中实现，待远端验证 | 可解析 diff base 时运行；尚无 Actions 实际运行结果 | 首次 CI 运行后核对真实行为 |
| LICENSE | 待用户决策 | 是否公开及许可证偏好未知 | 用户确认公开发布和许可证选择后 |
