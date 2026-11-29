# 项目状态登记处

本文件是当前状态、验证结果、批准快照和未决事项的唯一权威来源。`AGENTS.md` 不复制本文件内容。

## 当前快照

| 字段 | 当前值 | 证据/链接 | 更新时间 |
|---|---|---|---|
| 当前阶段 | commit checker 编码修复已获本地提交授权；远端 SSH 连接与首次 push 已获当次授权但尚未执行 | [DECISIONS](DECISIONS.md) 人工批准记录 | 2026-11-29 |
| 当前目标 | 提交编码修复；检查 SSH alias，使用 `git@github-ai:ai-project-hub-sg/agents-md-authoring.git` 配置 remote 并 push `main`，核实是否存在 CI 信号 | [GIT_GOVERNANCE](GIT_GOVERNANCE.md) | 2026-11-29 |
| 最近明确批准 | 用户授权编码修复 commit，并明确远端已创建，要求用 SSH 连接且可以 push 验证 CI | [DECISIONS](DECISIONS.md) 人工批准记录 | 2026-11-29 |
| 本地验证状态 | 编码修复后完整验证通过：compile、links、templates、secrets、authority、git policy、reference tests 13 项、commit messages、手工 UTF-8 stdin 样例与 diff whitespace | 本文件验证快照 | 2026-11-29 |
| CI/远端状态 | 用户已创建 GitHub 远端；本地尚未配置 remote/push；本地当前无 `.github/workflows` | 本文件 | 2026-11-29 |
| 下一审核门 | 执行已授权的本地 commit、remote 配置和首次 push；push 后核实远端/CI 状态。强推、PR、merge、release、仓库设置仍无授权 | 本文件 | 2026-11-29 |

## 未决问题

| ID | 问题 | 阻塞什么 | 提议处理 | 状态 |
|---|---|---|---|---|
| Q-0001 | 仓库最终名称是否接受 `agents-md-authoring` | 远端命名、对外引用 | 用户审核后确认或改名 | open |
| Q-0002 | 是否创建 GitHub 远端 `ai-project-hub-sg/agents-md-authoring` 并 push | 远端发布 | 另行明确授权后按 SSH-first 政策核验并使用 `git@github-ai`，执行 push 前检查 | open |
| Q-0003 | 是否提供自动 install.ps1/install.sh | skill 安装便利性 | 首版审核后决定 | open |
| Q-0004 | 本仓库最终选择什么许可证 | 公开发布/第三方复用 | 用户决定是否公开及许可证偏好；当前不擅自选择 | open |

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

## 裁剪/不适用项

| 文件/机制 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| UI 粗图/高保真/Demo 三阶段 | 不适用 | 本项目无产品 UI | 若未来提供可视化模板预览/管理界面 |
| 后端/数据库文档 | 不适用 | 无服务端与持久化 | 若未来增加服务化能力 |
| CI/CD | 暂不适用 | 本地首版，未建远端 | 创建远端或多人协作时 |
| 自动安装器 | 暂缓 | 需先确认目标 skill 目录规范 | 用户确认安装目标后 |
| 多分支并行门禁本仓库启用 | 暂不适用 | 当前本地单线初始开发，无并行 feature 分支 | 出现并行 feature/worktree 开发时 |
| `docs/agent-rules/` 本仓库启用 | 暂不适用 | 单领域 skill 项目，无多模块边界 | 出现多领域/多模块时 |
| mutation guard CI 接入 | 暂不适用 | 无远端/CI；AGENTS.md 已加 CONSTRAINTS 标记作示范 | 创建远端并启用 CI 后接入 |
| LICENSE | 待用户决策 | 是否公开及许可证偏好未知 | 用户确认公开发布和许可证选择后 |
