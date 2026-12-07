# 项目状态登记处

本文件是当前状态、验证结果、批准快照和未决事项的唯一权威来源。`AGENTS.md` 不复制本文件内容。

本文件区分三类信息，不得混写：

1. **仓库/人工控制状态**（当前快照）：阶段、审核门、批准范围、未决事项。可以写当前值。
2. **外部可变事实索引**：CI 结果、远端 SHA、分支保护、open PR、runtime 安装状态。权威在仓库之外，禁止写“当前值”；需要时现场查询。
3. **历史观察/验证快照**：带时间和对象范围的事实记录；是历史事实，不代表当前 HEAD。

## 当前快照（仓库/人工控制状态）

| 字段 | 当前值 | 证据/链接 | 更新时间 |
|---|---|---|---|
| 当前阶段 | CR-0019 本地实施完成：`GITHUB_OPERATIONS`、AGENTS 文档地图、authority registry 与既有政策文档交叉引用已落地，待按当次授权 commit/push/PR/merge | [CR-0019](changes/CR-0019.md)、[D-0024](DECISIONS.md) | 2026-12-07 |
| 当前目标 | 按用户授权完成最终本地验证、commit/push/PR，平台检查绿后 merge；不做 release/tag、远端设置、分支删除或额外实现 | 本轮用户指示 | 2026-12-07 |
| 最近明确批准 | 用户批准执行 CR-0019，并授权本地验证通过后的 commit/push/PR/平台检查绿后 merge（D-0024） | 本轮用户指示、D-0024 | 2026-12-07 |
| 本地验证状态 | CR-0019 实施后完整本地验证通过；结果见本文件验证快照（历史观察） | 本文件验证快照 | 2026-12-07 |
| 下一审核门 | 用户已授权验证通过后的 commit/push/PR/平台检查绿后 merge；merge 后清场按 GIT_GOVERNANCE 执行，release/tag、远端设置、分支删除等仍需另行授权 | 本文件 | 2026-12-07 |

## 外部可变事实索引

以下事实只在产生它们的系统中取当前值。会话开始或涉及 push/merge/release/安装时，必须现场查询（可用 `python skill/agents-md-authoring/scripts/check_external_status.py`），不得引用本文件静态文本充当实时状态。

| 外部事实 | 权威来源 | 何时必须核对 | 仓库内允许记录 |
|---|---|---|---|
| main quality CI | [GitHub Actions](https://github.com/ai-project-hub-sg/agents-md-authoring/actions) 与 commit Checks | push 后、release 前、继续受 CI 影响的工作前 | 查询入口；带时间戳的历史 incident/run 链接 |
| 远端 main SHA | `git ls-remote origin refs/heads/main` / GitHub branch API | push/pull/merge 前 | 不写当前值；必要命令 |
| 分支保护/仓库设置 | GitHub 仓库设置页面/API | 修改 Git 治理、release、首次协作前 | 政策要求和带时间的历史核验记录，不写当前配置 |
| open PR | GitHub PR 列表/API | 并行开发、合并前 | 不写当前数量；入口链接 |
| runtime 安装状态 | 本机 link/worktree 现场检查 | 安装、升级、排查 skill 行为异常前 | 政策和未决事项；不写本机隐私路径 |

## 事故记录（incidents）

| 时间 | 事故 | 处置 | 状态 |
|---|---|---|---|
| 2026-12-03 发现 | main 上 PR #1/#2 两个 merge commit 的 CI 为 failure：GitHub 机器生成 merge message 被自家 commit checker 判失败；merge 后未核对 post-merge CI，无 branch protection，事故无提示 | CR-0010 已合并：checker 豁免 merge commit、merge 后强制核对流程；post-merge 清场规则与协作通道已落地（PR #8）；实施中发现 main 实际已配置 strict required check（PR #6 merge 曾被 behind 拒绝，平台强制生效实证）；三个滞留分支已删（D-0015）；历史 SHA 上红色 check 不可变，不重写历史 | 已清场（CR-0011 实施完成） |
| 2026-12-04 发现 | pre-push hook 注入的 `GIT_DIR` 等环境变量泄漏进门禁测试子进程：合成仓库的 git init/branch/commit 被重定向到真实仓库，分支 ref 被垃圾提交覆盖、共享 config 被写入 bare 与 tester 身份、HEAD 被移到合成分支 | push 被门禁中止，远端零污染；经 reflog/备份完整恢复，零数据损失；根因修复 `fix(prepush)`（子进程统一净化 GIT_*）+ 独立回归测试已随 PR #15 合并；追溯登记见 CR-0017 | 已修复并登记（CR-0017） |

## 未决问题

| ID | 问题 | 阻塞什么 | 提议处理 | 状态 |
|---|---|---|---|---|
| Q-0001 | 仓库最终名称是否接受 `agents-md-authoring` | 远端命名、对外引用 | 用户决策接受该名称（D-0012） | resolved |
| Q-0002 | 是否创建 GitHub 远端 `ai-project-hub-sg/agents-md-authoring` 并 push | 远端发布 | 用户已创建远端；首次 SSH push 已完成 | resolved |
| Q-0003 | 是否提供自动 install.ps1/install.sh | skill 安装便利性 | 用户决策实现 copy/link 安装器（D-0012）；已实现并经 T-016 测试 | resolved |
| Q-0004 | 本仓库最终选择什么许可证 | 公开发布/第三方复用 | 用户决策 LGPL-2.1 only（D-0012）；LICENSE 已写入，README 已同步 | resolved |
| Q-0005 | 是否补建最小 GitHub Actions CI workflow | CI 验证、mutation guard 远端接入 | 用户已批准建立；实现范围见 CR-0004 | resolved |
| Q-0006 | 是否授权 CR-0004 本地 commit；commit 后是否授权 SSH push | CR-0004 同步远端、真实 Actions 验证 | 用户对本轮两项明确授权问题回复“同意” | resolved |
| Q-0007 | 是否授权 CI 环境隔离修复的本地 commit；commit 后是否授权 SSH push | 让 quality CI 达到可验证通过状态 | 用户选择“commit 并 push” | resolved |
| Q-0008 | 是否批准 CR-0005：建立机器可读 governance contract | companion/consumer 架构演进 | 用户回复“批准三个cr” | resolved |
| Q-0009 | 是否批准 CR-0006：补齐本仓库自身版本与运行时安装源治理基线 | 自我治理一致性和 contract/version 可信度 | 用户回复“批准三个cr”；许可证和自动安装器仍另行决策 | resolved |
| Q-0010 | 是否批准 CR-0007：外部化 CI/远端实时状态并重构 PROJECT_STATUS 时间语义 | 解决状态文件永远滞后和自引用问题 | 用户回复“批准三个cr” | resolved |
| Q-0011 | 本机 runtime 当前使用 live 开发链接（junction 指向开发工作区）；是否以及何时切换为稳定安装来源 | runtime 消费内容可确定、可回退 | 用户澄清 link 是一等方式、目标由用户选择；D-0012 的稳定 worktree 实施口径已由 D-0017 澄清并取代：link 锚定唯一主 main 工作树，固定版本用 copy | resolved |
| Q-0012 | 是否批准 CR-0011：协作闭环与文档生命周期一致性 | 遗留语义失步、跨项目协作、post-merge 清场 | 用户批准实施（D-0015）；branch protection 未授权不配置 | resolved |
| Q-0013 | 是否授权 CR-0012 commit/push/PR，以及后续 issue #12 评论/关闭 | 远端同步、人工审核和 issue 收尾 | 用户已按顺序授权 commit/push/PR/merge/issue 评论与关闭；执行结果以 GitHub 平台现场查询为准 | resolved |
| Q-0014 | 是否授权 CR-0013 commit/push/PR/merge | 文档治理变更同步远端 | 用户指示"分别提交，按规则尝试合并入main"；PR #14 已合并，post-merge CI 绿 | resolved |
| Q-0015 | 是否授权 CR-0014 commit/push/PR/merge；CR-0013/0014 当前同处一个 feature worktree，commit/PR 如何拆分与排序 | commit message 规范修正同步远端；避免两个批准范围在提交/PR 中混淆 | 用户指示 CR-0014 拆两个 fix；PR #15 已合并（3 个独立提交，含计划外 fix(prepush)），post-merge CI 绿 | resolved |
| Q-0016 | GitHub PR merge commit 的 author/committer 身份政策如何定义 | GIT_GOVERNANCE 作者身份表完整性；未来 merge/push 前身份扫描口径 | 用户决策选项 A：平台 merge commit 不适用作者身份政策（D-0021，CR-0016） | resolved |
| Q-0017 | 是否把文档生命周期一致性（CR/D heading、状态、引用、TEST_PLAN 编号）纳入 governance contract 新 item | companion/consumer 是否能动态枚举该治理要求；contract version/hash 需要 MINOR 演进 | 用户指示新开 CR 实施；CR-0015 已本地实施（contract 1.3.0，14 项） | resolved |
| Q-0018 | 是否批准 CR-0018 实施：验证行宽容化、commit-msg 创建前门禁与诊断改善 | checker/reference/template/hook 实施范围 | 用户指示“批准执行cr-0018,同意使用cr的建议”（D-0023） | resolved |
| Q-0019 | 是否批准 CR-0019 实施：新增 GitHub 使用操作规范文档，明确项目身份绑定、其他账号显式授权边界与凭据使用规则 | 正式文档、AGENTS 文档地图、authority registry 与既有政策文件的归属同步 | 用户指示“执行cr-0019，本地验证通过后直接commit，push,ci，pr,ci绿后合并”（D-0024） | resolved |

## 验证快照（历史观察）

每行是“某时间、某工作树/提交前状态”的历史观察，不代表当前 HEAD 已通过验证，也不代表 CI 或远端当前状态。

| 时间 | 命令 | 结果 | 限制/失败原因 |
|---|---|---|---|
| 2026-11-27 | `python -m py_compile skill/agents-md-authoring/scripts/*.py` | pass | 无第三方依赖 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/check_markdown_links.py . --exclude 'skill/agents-md-authoring/assets/**'` | pass | assets 模板需在实例化后验证 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/validate_templates.py` | pass | 验证模板实例化后的本地链接 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/check_secrets.py .` | pass | 高置信度模式，非专业扫描器替代 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/check_doc_authority.py --root . --registry docs/authority-registry.json` | pass | registry 当前排除 skill 教学示例 |
| 2026-11-27 | commit checker 中文合格样例 / 英文样例 / 空正文样例 / AI 署名样例 | pass | 合格样例通过；英文、空正文、署名样例按预期失败 |
| 2026-12-03 | `python tests/test_installer.py` | 13 tests OK（2 个 bash link 用例因 Windows 无 symlink 权限按平台能力探测跳过；junction 安全/中文路径/copy 独立/link 同步均通过） | 提交前工作树；Linux CI 将完整运行 bash link 用例 |
| 2026-12-03 | `python check_prepush.py --repo .` dogfood（main 已同步、runtime 已切稳定 worktree 后） | 首次运行发现空 outgoing range 误 FAIL 并修复；修复后门禁全绿 | 验证在写入本行前执行 |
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
| 2026-12-03 | CR-0005/0006/0007 草案与调研记录后完整本地验证：compile、links、templates、secrets、authority、git policy、reference tests 13 项、commit messages、`git diff --check` | pass | 验证在写入本行前执行，覆盖除本行外的当前工作树；未重新查询 GitHub Actions 实时状态 |
| 2026-12-03 | GitHub Actions 页面只读观察 | success | 观察到 quality run `46247142442` 对 commit `2f09dee` completed successfully；此为当次历史观察，实时状态以 GitHub Actions 为准 |
| 2026-12-03 | `check_project_status.py` 对旧版 PROJECT_STATUS 负向测试 | fail-as-expected | 旧快照行内 40 位 SHA 被正确识别为违规，证明检查有效；重构后文件通过 |
| 2026-12-03 | `python tests/test_reference_scripts.py` | pass | 30 项通过（原 13 项 + 新增 contract validator 7 项、status 时间语义 5 项、external status 5 项合成测试） |
| 2026-12-03 | `check_version.py --repo-root .` 与 tag 模拟 | pass | `0.1.0-dev` 合法；`--tag v0.1.0` 正确拒绝 dev 作为 release tag 且报不一致 |
| 2026-12-03 | `check_external_status.py --offline` 本仓库实测 | pass | SSH alias `github-ai` 经 ssh config 解析为 github.com，正确推导 Actions/Checks 入口链接；只读未写回任何内容 |
| 2026-12-03 | CR-0005/0006/0007 实施后完整本地验证：compile、links、templates、secrets、authority、git policy、version、contract、status 时间语义、reference tests 30 项、commit messages、workflow YAML parse、`git diff --check` | pass | 验证在写入本行前执行，覆盖除本行外的当前工作树；CI 新增 version/contract/status 三步骤尚未经 GitHub Actions 真实运行，不得宣称 CI 通过 |
| 2026-12-03 | CR-0011 草案与 PROJECT_STATUS 登记后 `python skill/agents-md-authoring/scripts/check_prepush.py --repo .` + `git diff --check` | pass | 验证在写入本行前执行，覆盖除本行外的当前工作树；0 个 outgoing 提交，未 commit/push；GitHub API 匿名查询 403，未核实实时 CI/branch protection/open PR |
| 2026-12-03 | 用户评审反馈后 CR-0011 重写版完整本地验证：`check_prepush.py --repo .` + `git diff --check` | pass | 验证在写入本行前执行，覆盖除本行外的当前工作树；0 个 outgoing 提交，未 commit/push |
| 2026-12-03 | PR-A 提交前 `check_prepush.py --repo .` | pass | 验证在写入本行前执行，覆盖除本行外的当前工作树；0 个 outgoing 提交（尚未 commit） |
| 2026-12-03 | CR-0011 收尾 PR 提交前 `check_prepush.py --repo .`（含 doc lifecycle 检查） | pass | 验证在写入本行前执行；实施期间四次 push 均由本机 pre-push hook 自动触发并全绿，平台实测：issue #4 跟踪执行状态、branch protection strict check 拒绝 behind merge、PR 模板随 PR-D 合并生效 |
| 2026-12-03 | main/worktree/runtime 现场纠正：本地 main fast-forward 到远端 merge 后状态；两个 runtime link 重指主 main 工作树；obsolete detached main worktree 删除前 clean 并已移除 | pass | 此为当次历史观察；不记录本机私有路径，runtime 当前状态仍需现场查询 |
| 2026-12-03 | CR-0013 文档治理实施后完整本地验证：`python skill/agents-md-authoring/scripts/check_prepush.py --repo .` + `git diff --check` | pass | 写入本行前首次执行；最终文档编辑后复跑亦通过，覆盖当前 feature worktree；0 个 outgoing 提交，未 commit/push；CI 未真实运行 |
| 2026-12-03 | CR-0014 commit message/doc lifecycle 治理实施后完整本地验证：`python skill/agents-md-authoring/scripts/check_prepush.py --repo .` + `git diff --check`；`python tests/test_reference_scripts.py` 54 项通过 | pass | 写入本行前执行，覆盖当前 feature worktree；0 个 outgoing 提交，commit message 检查 vacuously 通过；未 commit/push，CI 未真实运行 |
| 2026-12-04 | CR-0015 contract 1.3.0 实施后：`validate_governance_contract.py`（14 项）、`validate_governance_coverage.py`、`check_doc_lifecycle.py` 均通过；完整 prepush 见下行补记 | pass | 验证在写入本行前执行，覆盖当前 feature worktree；未 commit/push，CI 未真实运行 |
| 2026-12-06 | CR-0018 创建与状态登记后：`check_doc_lifecycle.py --root .`、`check_markdown_links.py . --exclude 'skill/agents-md-authoring/assets/**'`、`check_project_status.py --require-sections`、`check_prepush.py --repo .`、`git diff --check`、CR-0018/PROJECT_STATUS 行尾空白检查 | pass | 验证在写入本行前执行，覆盖除本行外的当前工作树；0 个 outgoing 提交，未 commit/push，CI 未真实运行；`git diff --check` 不覆盖 untracked CR 文件，已用行尾空白检查补充 |
| 2026-12-06 | CR-0018 实施后完整本地验证：`python skill/agents-md-authoring/scripts/check_prepush.py --repo .`（含 reference/installer/prepush env tests、templates、contract、doc lifecycle 等）、`git diff --check`、14 个变更文本文件行尾空白/末尾换行检查 | pass | 写入本行前首次执行；最终编辑后复跑亦通过，覆盖当前 feature worktree；0 个 outgoing 提交，未 commit/push，CI 未真实运行；`git diff --check` 不覆盖 untracked CR/hook，已用变更文本检查补充 |
| 2026-12-07 | CR-0019 草案修正与状态更新后：`python skill/agents-md-authoring/scripts/check_prepush.py --repo .`、`git diff --check`、CR-0019/PROJECT_STATUS 行尾空白与末尾换行检查 | pass | 写入本行前首次执行；最终修正后复跑，覆盖当前 worktree；0 个 outgoing 提交，未 commit/push，CI 未真实运行；`git diff --check` 不覆盖 untracked CR 文件，已用行尾空白检查补充 |
| 2026-12-07 | CR-0019 实施后完整本地验证：`python skill/agents-md-authoring/scripts/check_prepush.py --repo .`（含 compile、links、templates、authority、contract、doc lifecycle、mutation guard、行为测试等）、`git diff --check`、全部变更文本文件行尾空白/末尾换行检查 | pass | 写入本行前首次执行；最终状态更新后复跑，覆盖当前 worktree；0 个 outgoing 提交，未 commit/push，CI 未真实运行；`git diff --check` 不覆盖 untracked 新文件，已用变更文本检查补充 |

## 裁剪/不适用项

| 文件/机制 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| UI 粗图/高保真/Demo 三阶段 | 不适用 | 本项目无产品 UI | 若未来提供可视化模板预览/管理界面 |
| 后端/数据库文档 | 不适用 | 无服务端与持久化 | 若未来增加服务化能力 |
| 多分支并行门禁本仓库启用 | 暂不适用 | 当前无多 feature 并行开发；单个短生命周期 feature worktree 属正常分支流程，已合并分支清场纳入 CR-0011 | 出现多条 feature/worktree 并行开发或跨项目并行 PR 时 |
| `docs/agent-rules/` 本仓库启用 | 暂不适用 | 单领域 skill 项目，无多模块边界 | 出现多领域/多模块时 |
